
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
    """Load and strictly validate the evaluation dataset."""

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, dict):
        raise ValueError("Dataset must be a JSON object.")

    if not isinstance(dataset.get("dataset_name"), str) or not dataset["dataset_name"].strip():
        raise ValueError("Dataset must contain a non-empty dataset_name.")

    if not isinstance(dataset.get("version"), str) or not dataset["version"].strip():
        raise ValueError("Dataset must contain a non-empty version.")

    scenarios = dataset.get("scenarios")

    if not isinstance(scenarios, list) or not scenarios:
        raise ValueError("Dataset must contain a non-empty scenarios list.")

    scenario_ids = set()

    required_scenario_fields = {
        "id": str,
        "category": str,
        "description": str,
        "turns": list
    }

    required_turn_fields = {
        "question": str,
        "expected_workflow_status": str,
        "expected_tool_calls": list,
        "expected_statuses": list,
        "expected_answer_contains": list,
        "expected_answer_excludes": list
    }

    allowed_workflow_statuses = {
        "completed",
        "error"
    }

    allowed_tool_statuses = {
        "success",
        "failed"
    }

    for scenario_index, scenario in enumerate(scenarios):

        location = f"Scenario at index {scenario_index}"

        if not isinstance(scenario, dict):
            raise ValueError(f"{location} must be an object.")

        for field, expected_type in required_scenario_fields.items():

            if field not in scenario:
                raise ValueError(
                    f"{location} is missing required field: {field}"
                )

            if not isinstance(scenario[field], expected_type):
                raise ValueError(
                    f"{location} field '{field}' must be "
                    f"{expected_type.__name__}."
                )

        scenario_id = scenario["id"].strip()

        if not scenario_id:
            raise ValueError(f"{location} has an empty scenario ID.")

        if scenario_id in scenario_ids:
            raise ValueError(
                f"Duplicate scenario ID found: {scenario_id}"
            )

        scenario_ids.add(scenario_id)

        for field in ("category", "description"):

            if not scenario[field].strip():
                raise ValueError(
                    f"Scenario {scenario_id} has an empty '{field}'."
                )

        if not scenario["turns"]:
            raise ValueError(
                f"Scenario {scenario_id} must contain at least one turn."
            )

        for turn_index, turn in enumerate(scenario["turns"]):

            turn_location = (
                f"Scenario {scenario_id}, "
                f"turn {turn_index + 1}"
            )

            if not isinstance(turn, dict):
                raise ValueError(
                    f"{turn_location} must be an object."
                )

            for field, expected_type in required_turn_fields.items():

                if field not in turn:
                    raise ValueError(
                        f"{turn_location} is missing field: {field}"
                    )

                if not isinstance(turn[field], expected_type):
                    raise ValueError(
                        f"{turn_location} field '{field}' must be "
                        f"{expected_type.__name__}."
                    )

            if not turn["question"].strip():
                raise ValueError(
                    f"{turn_location} has an empty question."
                )

            workflow_status = turn["expected_workflow_status"]

            if workflow_status not in allowed_workflow_statuses:
                raise ValueError(
                    f"{turn_location} has invalid workflow status: "
                    f"{workflow_status}"
                )

            tool_calls = turn["expected_tool_calls"]
            statuses = turn["expected_statuses"]

            if len(tool_calls) != len(statuses):
                raise ValueError(
                    f"{turn_location} has mismatched expected tool "
                    "calls and statuses."
                )

            if not all(
                isinstance(name, str) and name.strip()
                for name in tool_calls
            ):
                raise ValueError(
                    f"{turn_location} contains an invalid tool name."
                )

            if not all(
                isinstance(status, str)
                and status in allowed_tool_statuses
                for status in statuses
            ):
                raise ValueError(
                    f"{turn_location} contains an invalid tool status."
                )

            for field in (
                "expected_answer_contains",
                "expected_answer_excludes"
            ):

                if not all(
                    isinstance(phrase, str) and phrase.strip()
                    for phrase in turn[field]
                ):
                    raise ValueError(
                        f"{turn_location} field '{field}' "
                        "must contain non-empty strings."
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
    expected_tools = expectations.get(
        "expected_tool_calls", []
    )

    checks.extend(
        check_tool_executions(
            execution_records,
            expected_tools,
            expectations.get("expected_statuses", [])
        )
    )

    # Validate overall workflow status.
    expected_workflow_status = expectations.get(
        "expected_workflow_status"
    )

    actual_workflow_status = result.get(
        "workflow_status"
    )

    checks.append({
        "check": "workflow_status",
        "expected": expected_workflow_status,
        "actual": actual_workflow_status,
        "passed": (
            expected_workflow_status is not None
            and actual_workflow_status == expected_workflow_status
        )
    })

    # Validate total tool-call count.
    expected_tool_call_count = len(expected_tools)

    actual_tool_call_count = result.get(
        "tool_calls_count"
    )

    checks.append({
        "check": "tool_calls_count",
        "expected": expected_tool_call_count,
        "actual": actual_tool_call_count,
        "passed": (
            actual_tool_call_count == expected_tool_call_count
        )
    })

    passed_checks = sum(
        1 for check in checks if check["passed"]
    )

    total_checks = len(checks)

    return {
        "question": question,
        "answer": answer,
        "workflow_status": actual_workflow_status,
        "tool_calls_count": actual_tool_call_count,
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