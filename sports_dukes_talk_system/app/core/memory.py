import json, os, time
from typing import Any, Dict

MEM_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "app_memory.json")

def _safe_load() -> Dict[str, Any]:
    if os.path.exists(MEM_PATH):
        try:
            with open(MEM_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def _safe_save(data: Dict[str, Any]):
    with open(MEM_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def get_mem() -> Dict[str, Any]:
    return _safe_load()

def update_mem(patch: Dict[str, Any]):
    data = _safe_load()
    data.update(patch)
    data.setdefault("ledger", [])
    _safe_save(data)

def log_result(kind: str, amount: float):
    data = _safe_load()
    data.setdefault("ledger", [])
    data["ledger"].append({"ts": int(time.time()), "kind": kind, "amount": amount})
    _safe_save(data)
