from typing import List, Dict

def apply_trap_filters(props: List[Dict]) -> (List[Dict], list):
    notes = []
    filtered = []
    for p in props:
        # Example trap: extremely high variance props unless edge is big
        if p.get("variance") == "high" and p.get("edge", 0) < 8.0:
            notes.append(f"Dropped {p['player']} ({p['prop_type']}) — high variance, low edge.")
            continue
        filtered.append(p)
    return filtered, notes
