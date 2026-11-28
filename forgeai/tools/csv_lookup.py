import csv
import os
from typing import Dict, Any, List, Optional

def csv_lookup(query_col: str, query_val: str, file_path: str, return_cols: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Search a CSV file for rows where query_col equals or contains query_val.
    """
    if not os.path.exists(file_path):
        return {"error": f"CSV file not found at path: {file_path}", "results": []}

    results = []
    try:
        with open(file_path, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            query_val_lower = str(query_val).strip().lower()
            for row in reader:
                val = str(row.get(query_col, "")).strip().lower()
                if query_val_lower in val or val == query_val_lower:
                    if return_cols:
                        filtered = {c: row[c] for c in return_cols if c in row}
                        results.append(filtered)
                    else:
                        results.append(row)
        return {"count": len(results), "results": results[:10]}
    except Exception as e:
        return {"error": str(e), "results": []}

CSV_LOOKUP_SPEC = {
    "name": "csv_lookup",
    "description": "Performs fast structured querying over tabular CSV datasets such as spare parts catalogs, inventory, price lists, or rosters.",
    "parameters": {
        "type": "object",
        "properties": {
            "query_col": {"type": "string", "description": "Column name to match against (e.g. 'part_number', 'description')"},
            "query_val": {"type": "string", "description": "Value or substring to search for"},
            "file_path": {"type": "string", "description": "Relative or absolute path to the CSV file"},
            "return_cols": {"type": "array", "items": {"type": "string"}, "description": "Specific columns to return"}
        },
        "required": ["query_col", "query_val", "file_path"]
    }
}
