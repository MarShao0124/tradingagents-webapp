from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Callable, Dict, Any, List


LogFn = Callable[[str], None]


@dataclass
class RunInput:
    symbol: str
    trade_date: str
    timeframe: str
    risk_level: str
    research_depth: int
    analysts: List[str]
    llm_provider: str
    deep_model: str
    quick_model: str
    mock_mode: bool = True


class TradingAgentsAdapter:
    """Adapter wrapper around TradingAgents core (read-only usage).

    - Uses mock mode by default for local/offline MVP.
    - If `mock_mode=False`, attempts to import and run real TradingAgents.
    """

    def run(self, payload: RunInput, log: LogFn) -> Dict[str, Any]:
        if payload.mock_mode:
            return self._run_mock(payload, log)
        return self._run_real(payload, log)

    def _run_mock(self, payload: RunInput, log: LogFn) -> Dict[str, Any]:
        log("[mock] Starting simulation")
        log(f"[mock] Symbol={payload.symbol}, Date={payload.trade_date}, Timeframe={payload.timeframe}")
        log(f"[mock] Risk={payload.risk_level}, Depth={payload.research_depth}, Analysts={payload.analysts}")

        steps = [
            "Analyst team collecting market/news/sentiment/fundamentals",
            "Researcher debate started (bull vs bear)",
            "Trader drafting position sizing",
            "Risk committee reviewing drawdown and volatility",
            "Portfolio manager finalizing action",
        ]
        for i, step in enumerate(steps, start=1):
            log(f"[mock] Step {i}/5: {step}")
            time.sleep(0.25)

        action = "hold"
        confidence = 0.55
        if payload.risk_level == "aggressive":
            action, confidence = "buy", 0.71
        elif payload.risk_level == "conservative":
            action, confidence = "hold", 0.64

        result = {
            "decision": action,
            "confidence": confidence,
            "position_size": "2%" if payload.risk_level == "conservative" else "5%",
            "reasoning_summary": [
                "Mixed macro signals with moderate trend strength",
                "Sentiment mildly positive in recent headlines",
                "Risk controls suggest capped position size",
            ],
            "raw_final_trade_decision": f"Action: {action.upper()} | confidence={confidence}",
            "mode": "mock",
        }
        log("[mock] Simulation complete")
        return result

    def _run_real(self, payload: RunInput, log: LogFn) -> Dict[str, Any]:
        # Lazy import to keep MVP runnable even without full TradingAgents environment.
        try:
            from tradingagents.graph.trading_graph import TradingAgentsGraph
            from tradingagents.default_config import DEFAULT_CONFIG
        except Exception as e:
            log(f"[real] Import failed, falling back to mock: {e}")
            return self._run_mock(payload, log)

        # Optional env override when tradingagents package isn't installed in venv.
        core_repo = os.getenv("TRADINGAGENTS_CORE_PATH")
        if core_repo and core_repo not in os.sys.path:
            os.sys.path.insert(0, core_repo)

        config = DEFAULT_CONFIG.copy()
        config["llm_provider"] = payload.llm_provider
        config["deep_think_llm"] = payload.deep_model
        config["quick_think_llm"] = payload.quick_model
        config["max_debate_rounds"] = payload.research_depth
        config["max_risk_discuss_rounds"] = payload.research_depth

        log("[real] Initializing TradingAgentsGraph")
        graph = TradingAgentsGraph(selected_analysts=payload.analysts, debug=False, config=config)
        log("[real] Running propagate")
        final_state, decision = graph.propagate(payload.symbol, payload.trade_date)
        log("[real] Completed propagate")

        return {
            "decision": decision,
            "confidence": None,
            "position_size": None,
            "reasoning_summary": ["See raw_final_trade_decision for full output"],
            "raw_final_trade_decision": final_state.get("final_trade_decision"),
            "mode": "real",
        }
