from datetime import datetime
from typing import Dict, Any

def get_current_date() -> Dict[str, Any]:
    """
    Returns current system date and UTC timestamp for calculating leave entitlements, deadlines, lead times, or fiscal quarters.
    """
    now = datetime.now()
    return {
        "current_date": now.strftime("%Y-%m-%d"),
        "day_of_week": now.strftime("%A"),
        "year": now.year,
        "iso_timestamp": now.isoformat()
    }

DATETIME_SPEC = {
    "name": "get_current_date",
    "description": "Returns current calendar date, day of week, and fiscal period. Useful for verifying policy validity, deadlines, remaining leave days, or delivery lead times.",
    "parameters": {
        "type": "object",
        "properties": {},
        "required": []
    }
}
