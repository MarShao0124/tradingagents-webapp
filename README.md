# tradingagents-webapp (V1 checkpoint)

New isolated web app for TradingAgents, implemented in:
`/Users/qiyue/Documents/invest/TradingAgents/tradingagents-webapp`

## V1 checkpoint delivered
- Persistence (local-first JSON/JSONL):
  - `data/runs/{run_id}.json`
  - `data/events.jsonl`
  - `data/scorecard_ledger.jsonl`
- Queue/worker lifecycle:
  - `RunManager` now enqueues runs and processes them via a dedicated worker thread.
- Live logs via SSE:
  - `GET /api/run/{run_id}/stream`
- Deterministic risk gate:
  - risk caps for confidence/position sizing by risk level.
- Scorecard ledger API:
  - `GET /api/ledger?limit=50`
- Watchboard basics API/UI:
  - `GET /api/watchboard`
  - frontend watchboard panel

## What this app does
- Configure run inputs (symbol, date, timeframe, risk, depth, analysts, models)
- Trigger simulation/run
- Show status, progress, live logs (SSE), result, and watchboard summary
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
- `GET /api/run/{run_id}/stream` - SSE live logs
- `GET /api/ledger` - scorecard ledger
- `GET /api/watchboard` - basic watchboard summary

## Testing
```bash
cd /Users/qiyue/Documents/invest/TradingAgents/tradingagents-webapp
source .venv/bin/activate
pytest -q
```

## Known gaps (next checkpoints)
- WebSocket alternative channel (only SSE now)
- Multi-worker scaling and retry policy
- Richer scorecard metrics (PnL attribution, benchmark deltas)
- Watchboard filters and historical charts

## Real TradingAgents integration (optional)
Set:
- TradingAgents dependencies installed in environment
- Provider/data API keys as needed
- optional `TRADINGAGENTS_CORE_PATH=/Users/qiyue/Documents/invest/TradingAgents`

Then set `mock_mode=false` from UI.
