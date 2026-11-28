from typing import Dict, Any, Callable, List, Optional
from forgeai.tools.csv_lookup import csv_lookup, CSV_LOOKUP_SPEC
from forgeai.tools.calculator import calculate, CALCULATOR_SPEC
from forgeai.tools.weather import get_current_weather, WEATHER_SPEC
from forgeai.tools.datetime_tool import get_current_date, DATETIME_SPEC

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Callable] = {
            "csv_lookup": csv_lookup,
            "calculator": calculate,
            "get_current_weather": get_current_weather,
            "get_current_date": get_current_date
        }
        self._specs: Dict[str, Dict[str, Any]] = {
            "csv_lookup": CSV_LOOKUP_SPEC,
            "calculator": CALCULATOR_SPEC,
            "get_current_weather": WEATHER_SPEC,
            "get_current_date": DATETIME_SPEC
        }

    def list_tools(self) -> List[Dict[str, Any]]:
        return list(self._specs.values())

    def get_tool_spec(self, name: str) -> Optional[Dict[str, Any]]:
        return self._specs.get(name)

    def execute(self, name: str, **kwargs) -> Dict[str, Any]:
        if name not in self._tools:
            return {"error": f"Tool '{name}' is not registered in the Tool Registry."}
        try:
            return self._tools[name](**kwargs)
        except Exception as e:
            return {"error": f"Execution error in tool '{name}': {str(e)}"}

    def get_descriptions_for_prompt(self) -> str:
        lines = []
        for name, spec in self._specs.items():
            lines.append(f"- **{name}**: {spec['description']}")
        return "\n".join(lines)

GLOBAL_TOOL_REGISTRY = ToolRegistry()
