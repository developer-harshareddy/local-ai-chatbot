
from tool_definitions import TOOLS
from fintech_tools import AVAILABLE_TOOLS


def test_all_tool_definitions_have_python_implementations():
    assert len(TOOLS) == 3

    for tool in TOOLS:
        function = tool["function"]
        name = function["name"]

        # Validate tool type.
        assert tool["type"] == "function"

        # Validate Python implementation exists.
        assert name in AVAILABLE_TOOLS

        # Validate parameter schema.
        parameters = function["parameters"]

        assert parameters["type"] == "object"
        assert "properties" in parameters

        # Every required field must exist in properties.
        for required_field in parameters["required"]:
            assert required_field in parameters["properties"]
