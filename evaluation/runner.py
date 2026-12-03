
import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from agent.agent_runner import run_fintech_agent


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = PROJECT_ROOT / "evaluation" / "dataset.json"

DEFAULT_REPORT_PATH = (
    PROJECT_ROOT / "evaluation" / "report.json"
)


def load_dataset():
    """Load and validate the evaluation dataset."""

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, dict):
        raise ValueError("Dataset must be a JSON object.")

    scenarios = dataset.get("scenarios")

    if not isinstance(scenarios, list):
        raise ValueError("Dataset must contain a scenarios list.")

    for scenario in scenarios:
        if not isinstance(scenario, dict):
            raise ValueError("Every scenario must be an object.")

        required_fields = ("id", "category", "description", "turns")

        for field in required_fields:
            if field not in scenario:
                raise ValueError(
                    f"Scenario is missing required field: {field}"
                )

        if not isinstance(scenario["turns"], list):
            raise ValueError(
                f"Scenario {scenario['id']} must contain a turns list."
            )

    return dataset


def check_answer(answer, expected_contains, expected_excludes):
    """Check whether the response contains and excludes expected phrases."""

    answer = str(answer or "").lower()

    checks = []

    for phrase in expected_contains:
        passed = str(phrase).lower() in answer

        checks.append({
            "check": "contains",
            "expected": phrase,
            "passed": passed
        })

    for phrase in expected_excludes:
        passed = str(phrase).lower() not in answer

        checks.append({
            "check": "excludes",
            "expected": phrase,
            "passed": passed
        })

    return checks


def check_tool_executions(records, expected_tools, expected_statuses):
    """
    Verify required tool executions and their expected statuses.

    An empty expected_tools list means no tool executions
    are expected for that turn.
    """

    checks = []

    if not isinstance(records, list):
        records = []

    # Keep only valid execution records.
    valid_records = [
        record
        for record in records
        if isinstance(record, dict)
    ]

    actual_tool_names = [
        record.get("tool_name")
        for record in valid_records
    ]

    actual_counts = Counter(actual_tool_names)
    required_counts = Counter(expected_tools)

    # Check that no tool was executed when none was expected.
    if not expected_tools:

        checks.append({
            "check": "no_unexpected_tool_execution",
            "expected": "No tool executions",
            "actual_count": len(valid_records),
            "passed": len(valid_records) == 0
        })

    else:

        # Check that every required tool was executed.
        for tool_name, required_count in required_counts.items():

            actual_count = actual_counts.get(tool_name, 0)

            checks.append({
                "check": "tool_execution",
                "expected": tool_name,
                "actual_count": actual_count,
                "required_count": required_count,
                "passed": actual_count >= required_count
            })

        # Reject unexpected additional tool executions.
        unexpected_tools = actual_counts - required_counts

        checks.append({
            "check": "no_unexpected_tool_execution",
            "expected": "Only expected tools",
            "actual": dict(actual_counts),
            "passed": not bool(unexpected_tools)
        })

    # Check the status of each expected tool execution.
    # Track occurrences independently for each tool name.
    status_occurrences = Counter()

    for index, tool_name in enumerate(expected_tools):

        if index >= len(expected_statuses):
            continue

        matching_records = [
            record
            for record in valid_records
            if record.get("tool_name") == tool_name
        ]

        occurrence = status_occurrences[tool_name]

        actual_status = (
            matching_records[occurrence].get("status")
            if occurrence < len(matching_records)
            else None
        )

        status_occurrences[tool_name] += 1

        expected_status = expected_statuses[index]

        checks.append({
            "check": "tool_status",
            "tool": tool_name,
            "expected": expected_status,
            "actual": actual_status,
            "passed": actual_status == expected_status
        })

    return checks


def evaluate_turn(question, expectations, conversation_history):
    """Execute one question and evaluate its response."""

    result = run_fintech_agent(
        question=question,
        conversation_history=conversation_history
    )

    answer = result.get("answer", "")

    execution_records = result.get(
        "tool_execution_results",
        []
    )

    checks = []

    # Validate answer content.
    checks.extend(
        check_answer(
            answer,
            expectations.get("expected_answer_contains", []),
            expectations.get("expected_answer_excludes", [])
        )
    )

    # Validate tool executions and statuses.
    checks.extend(
        check_tool_executions(
            execution_records,
            expectations.get("expected_tool_calls", []),
            expectations.get("expected_statuses", [])
        )
    )

    passed_checks = sum(
        1 for check in checks if check["passed"]
    )

    total_checks = len(checks)

    return {
        "question": question,
        "answer": answer,
        "workflow_status": result.get("workflow_status"),
        "tool_calls_count": result.get("tool_calls_count"),
        "checks": checks,
        "passed_checks": passed_checks,
        "total_checks": total_checks,
        "passed": (
            total_checks > 0
            and passed_checks == total_checks
        ),
        "history": result.get(
            "history",
            conversation_history
        )
    }


def evaluate_scenario(scenario):
    """Evaluate every conversation turn in one scenario."""

    conversation_history = []

    turn_results = []

    for turn_number, turn in enumerate(
        scenario["turns"],
        start=1
    ):

        print(
            f"  Turn {turn_number}: "
            f"{turn['question']}"
        )

        try:

            result = evaluate_turn(
                question=turn["question"],
                expectations=turn,
                conversation_history=conversation_history
            )

            # Preserve conversation history for follow-up turns.
            conversation_history = result.pop("history")

            turn_results.append(result)

            print(
                f"    Result: "
                f"{'PASS' if result['passed'] else 'FAIL'} "
                f"({result['passed_checks']}/"
                f"{result['total_checks']} checks)"
            )

        except Exception as error:

            turn_results.append({
                "question": turn["question"],
                "answer": "",
                "workflow_status": "error",
                "checks": [],
                "passed_checks": 0,
                "total_checks": 0,
                "passed": False,
                "error": str(error)
            })

            print(f"    Result: ERROR - {error}")

    scenario_passed = (
        len(turn_results) > 0
        and all(turn["passed"] for turn in turn_results)
    )

    return {
        "scenario_id": scenario["id"],
        "category": scenario["category"],
        "description": scenario["description"],
        "passed": scenario_passed,
        "turns": turn_results
    }


def run_evaluation(scenario_filter=None, report_path=None):
    """Run the selected evaluation scenarios and save a report."""

    dataset = load_dataset()

    scenarios = dataset["scenarios"]

    if scenario_filter:

        scenarios = [
            scenario
            for scenario in scenarios
            if scenario["id"].upper() == scenario_filter.upper()
        ]

        if not scenarios:
            raise ValueError(
                f"Scenario not found: {scenario_filter}"
            )

    scenario_results = []

    print("\n========== FINTECH AI EVALUATION ==========\n")

    for scenario in scenarios:

        print(
            f"{scenario['id']} | "
            f"{scenario['category']}"
        )

        result = evaluate_scenario(scenario)

        scenario_results.append(result)

        print(
            f"  Scenario: "
            f"{'PASS' if result['passed'] else 'FAIL'}\n"
        )

    all_turns = [
        turn
        for scenario in scenario_results
        for turn in scenario["turns"]
    ]

    total_checks = sum(
        turn["total_checks"]
        for turn in all_turns
    )

    passed_checks = sum(
        turn["passed_checks"]
        for turn in all_turns
    )

    passed_scenarios = sum(
        1
        for scenario in scenario_results
        if scenario["passed"]
    )

    passed_turns = sum(
        1
        for turn in all_turns
        if turn["passed"]
    )

    total_scenarios = len(scenario_results)

    total_turns = len(all_turns)

    report = {
        "dataset_name": dataset.get("dataset_name", "Unnamed Dataset"),
        "dataset_version": dataset.get("version", "1.0"),
        "evaluated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "summary": {
            "total_scenarios": total_scenarios,
            "passed_scenarios": passed_scenarios,
            "failed_scenarios": (
                total_scenarios - passed_scenarios
            ),
            "scenario_pass_rate": round(
                passed_scenarios / total_scenarios * 100,
                2
            ) if total_scenarios else 0,
            "total_turns": total_turns,
            "passed_turns": passed_turns,
            "failed_turns": total_turns - passed_turns,
            "total_checks": total_checks,
            "passed_checks": passed_checks,
            "failed_checks": total_checks - passed_checks,
            "check_pass_rate": round(
                passed_checks / total_checks * 100,
                2
            ) if total_checks else 0
        },
        "scenarios": scenario_results
    }

    output_path = (
        Path(report_path)
        if report_path
        else DEFAULT_REPORT_PATH
    )

    if not output_path.is_absolute():
        output_path = PROJECT_ROOT / output_path

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with output_path.open("w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    summary = report["summary"]

    print("\n========== EVALUATION SUMMARY ==========")

    print(
        f"Scenarios: {summary['passed_scenarios']}/"
        f"{summary['total_scenarios']} passed"
    )

    print(
        f"Turns: {summary['passed_turns']}/"
        f"{summary['total_turns']} passed"
    )

    print(
        f"Checks: {summary['passed_checks']}/"
        f"{summary['total_checks']} passed"
    )

    print(
        f"Check pass rate: "
        f"{summary['check_pass_rate']}%"
    )

    print(f"\nReport saved to: {output_path}")


def main():

    parser = argparse.ArgumentParser(
        description="Evaluate the LocalAI FinTech Assistant."
    )

    parser.add_argument(
        "--scenario",
        help="Run only one scenario, for example EVAL001."
    )

    parser.add_argument(
        "--output",
        help="Optional JSON report output path."
    )

    args = parser.parse_args()

    run_evaluation(
        scenario_filter=args.scenario,
        report_path=args.output
    )


if __name__ == "__main__":
    main()