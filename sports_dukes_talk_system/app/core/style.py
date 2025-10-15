from typing import List, Dict

def tone_wrap(message: str) -> str:
    # Central spot to tune the vibe.
    # Keep it calm, focused, zero hype, zero tilt.
    return message.strip()

def format_parlay_response(parlay: Dict, notes: List[str]) -> str:
    lines = []
    lines.append("Locked in on precision. Here’s the clean look:")
    lines.append("")
    lines.append(f"Play Type: {parlay['play_type'].upper()}  |  Legs: {len(parlay['legs'])}  |  Total Edge: {parlay['total_edge']:.1f}%")
    lines.append("")
    for i, leg in enumerate(parlay["legs"], 1):
        lines.append(f"{i}. {leg['player']} — {leg['prop_type']}  line {leg['line']}  |  proj {leg['model_proj']:.1f}  |  edge {leg['edge']:.1f}%  ({leg['variance']})")
    if notes:
        lines.append("")
        lines.append("Notes:")
        for n in notes:
            lines.append(f"- {n}")
    lines.append("")
    lines.append("You want me to log this and set an alert for line movement?")
    return tone_wrap("\n".join(lines))
