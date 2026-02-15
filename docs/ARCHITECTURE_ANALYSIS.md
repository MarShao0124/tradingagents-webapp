# TradingAgents Read-Only Architecture Analysis

> Scope: analysis only. No modification to core repo.

## Source inspected
- `README.md`
- `main.py`
- `tradingagents/default_config.py`
- `tradingagents/graph/trading_graph.py`
- `cli/main.py`
- `pyproject.toml`

## High-level architecture
TradingAgents is a multi-agent orchestration system built on LangGraph.

### Core orchestration
- **Entry class:** `TradingAgentsGraph` (`tradingagents/graph/trading_graph.py`)
- Responsibilities:
  - merges runtime config (`DEFAULT_CONFIG` + overrides)
  - creates LLM clients (deep/quick models)
  - builds tool nodes for analyst domains (market/social/news/fundamentals)
  - sets up graph with conditional logic + propagator
  - runs inference via `.propagate(symbol, trade_date)`
  - logs final state in JSON
  - supports reflection/memory updates via `.reflect_and_remember(...)`

### Agent pipeline (from docs + CLI behavior)
1. Analyst Team: market, sentiment/social, news, fundamentals reports
2. Research Team: bull vs bear debate + research manager decision
3. Trader: position/plan synthesis
4. Risk Team: aggressive/neutral/conservative discussion
5. Portfolio Manager: final approval/action

### Data/tooling layer
- Abstract tool functions are wired as LangGraph `ToolNode`s in `_create_tool_nodes()`.
- Vendor selection is config-driven:
  - category-level in `data_vendors`
  - tool-level override in `tool_vendors`
- Default vendor path: yfinance (no paid API required for baseline).

### Configuration model
`DEFAULT_CONFIG` defines:
- model/provider (`llm_provider`, `deep_think_llm`, `quick_think_llm`)
- debate depth (`max_debate_rounds`, `max_risk_discuss_rounds`)
- data vendor routing
- optional provider reasoning knobs (OpenAI/Google)

### CLI application
`cli/main.py` demonstrates real-time execution UX:
- prompts for ticker/date/analysts/provider/models/depth
- streams LangGraph chunks
- tracks agent status and report sections
- persists run artifacts (`message_tool.log`, report markdown sections)

## Integration implications for web app
- Best integration seam: call `TradingAgentsGraph(...).propagate(...)` from a backend adapter.
- For MVP robustness, add **mock mode** fallback (if API keys, provider access, or env setup missing).
- Keep run state externalized for UI polling: status, progress, logs, result/error.

## Observed constraints
- Real run depends on LLM provider credentials and data/vendor availability.
- Some outputs are long, nested markdown/text; UI should render raw + summary.
- Existing project already has a `webapp/` directory; requested work was done in new sibling folder `tradingagents-webapp`.
