# tradingagents-webapp (MVP)

New isolated web app for TradingAgents, implemented in:
`/Users/qiyue/Documents/invest/TradingAgents/tradingagents-webapp`

## What this MVP does
- Configure run inputs (symbol, date, timeframe, risk, depth, analysts, models)
- Trigger simulation/run
- Show status, progress, logs, and result panel
- Supports:
  - **mock mode** (default): local runnable without API keys
  - **real mode** (optional): calls TradingAgentsGraph if environment is ready

## Quick start
```bash
cd /Users/qiyue/Documents/invest/TradingAgents/tradingagents-webapp
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./scripts/run_local.sh
```
Then open: http://127.0.0.1:8080

## API
- `POST /api/run` - start run
- `GET /api/run/{run_id}` - poll status, logs, result

## Testing
```bash
cd /Users/qiyue/Documents/invest/TradingAgents/tradingagents-webapp
source .venv/bin/activate
pytest -q
```

## Real TradingAgents integration (optional)
Set:
- TradingAgents dependencies installed in environment
- Provider/data API keys as needed
- optional `TRADINGAGENTS_CORE_PATH=/Users/qiyue/Documents/invest/TradingAgents`

Then set `mock_mode=false` from UI.

## Docs
- `docs/ARCHITECTURE_ANALYSIS.md`
- `docs/CUSTOMIZATION_IDEAS.md`
- `docs/DEEP_RESEARCH_ALPHA_SIGNALS.md`
- `docs/DEV_CYCLE.md`
