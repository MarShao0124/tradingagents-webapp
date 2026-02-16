from __future__ import annotations

from typing import Any, Dict


RISK_CAPS = {
    "conservative": {"max_confidence": 0.70, "max_position_pct": 2, "allow_buy": True},
    "balanced": {"max_confidence": 0.80, "max_position_pct": 5, "allow_buy": True},
    "aggressive": {"max_confidence": 0.90, "max_position_pct": 10, "allow_buy": True},
}


def _parse_position_pct(value: Any) -> int:
    if isinstance(value, str) and value.endswith("%"):
        try:
            return int(value[:-1])
        except ValueError:
            return 0
    if isinstance(value, (int, float)):
        return int(value)
    return 0


def apply_risk_gate(result: Dict[str, Any], risk_level: str) -> Dict[str, Any]:
    caps = RISK_CAPS.get(risk_level, RISK_CAPS["balanced"])
    out = dict(result)

    confidence = out.get("confidence")
    if isinstance(confidence, (int, float)):
        out["confidence"] = min(float(confidence), caps["max_confidence"])

    position_pct = _parse_position_pct(out.get("position_size"))
    position_pct = min(position_pct, caps["max_position_pct"])
    out["position_size"] = f"{position_pct}%"

    decision = str(out.get("decision", "hold")).lower()
    if decision not in {"buy", "sell", "hold"}:
        decision = "hold"
    if decision == "buy" and not caps["allow_buy"]:
        decision = "hold"
    out["decision"] = decision

    out["risk_gate"] = {
        "risk_level": risk_level,
        "applied": True,
        "max_confidence": caps["max_confidence"],
        "max_position_pct": caps["max_position_pct"],
    }
    return out
