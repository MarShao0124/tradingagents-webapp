# Deep Research Deliverable: Alpha Sources, Indicators, Indices, and Signal Frameworks

**Project:** tradingagents-webapp  
**Date:** 2026-02-15  
**Scope:** actionable research blueprint for webapp modules and watchboard design; API-dependent parts mocked by default.

---

## Executive implementation view (what to build first)
1. Build a **Watchboard** (indices + regime + risk status) before adding more alpha complexity.
2. Implement alpha modules as **toggleable, score-producing components** (standardized z-score output + confidence + data quality flag).
3. Add **regime filters and hard risk guardrails** that can veto signals.
4. Keep external feeds/APIs mocked unless credentials are available.

---

## 1) Alpha categories (what they are, where they tend to work, failure modes)

### A. Trend / Momentum
- **Definition:** buy recent winners / sell losers across horizons (time-series and cross-sectional).
- **When it works:** persistent macro shocks, slow information diffusion, institutional flow persistence.
- **Failure mode:** sharp reversals and crowded unwind episodes.
- **Practical signals:** 1/3/6/12M returns, moving-average slope, breakout strength, ADX trend strength.

### B. Mean Reversion
- **Definition:** bet on reversion after short-term overreaction/dislocation.
- **When it works:** range-bound regimes, liquidity replenishment, post-news overshoot.
- **Failure mode:** structural trend regime; “cheap gets cheaper.”
- **Practical signals:** z-score of price vs rolling mean, Bollinger %B, intraday reversal patterns.

### C. Volatility / Convexity
- **Definition:** harvest volatility risk premia or trade vol regime transitions.
- **When it works:** stable realized-vol periods (short vol carry) or rising-stress transitions (long convexity).
- **Failure mode:** left-tail events; vol-of-vol spikes.
- **Practical signals:** implied-realized spread, term structure (VIX/VIX3M), ATR shock, skew proxies.

### D. Carry
- **Definition:** earn premium from term/yield differentials (FX, rates, commodities roll).
- **When it works:** benign risk environments, stable macro policy expectations.
- **Failure mode:** risk-off de-leveraging, policy shocks.
- **Practical signals:** FX carry basket spread, futures roll yield, curve carry.

### E. Quality / Value
- **Definition:** long fundamentally strong and/or cheap assets vs weak/expensive.
- **When it works:** medium/long horizon, post-bubble normalization.
- **Failure mode:** long growth/momentum dominance, accounting lag, value traps.
- **Practical signals:** earnings quality, ROE/ROIC stability, valuation spreads (P/B, EV/EBITDA).

### F. Event-driven
- **Definition:** exploit predictable post-event drift or repricing (earnings, macro releases, policy).
- **When it works:** repeated event structures with consistent surprise dynamics.
- **Failure mode:** event crowding, revised guidance whipsaws.
- **Practical signals:** earnings surprise deciles, macro surprise index overlays, gap-follow/gap-fade rules.

### G. Cross-asset Relative Value
- **Definition:** trade mispricing between related instruments or macro proxies.
- **When it works:** temporary dislocations in linked markets.
- **Failure mode:** broken correlations/regime breaks.
- **Practical signals:** equity-vs-rates beta gap, credit-vs-equity stress divergence, gold-vs-real-yields spread.

### H. Microstructure / Volume
- **Definition:** exploit order-flow and liquidity signatures.
- **When it works:** intraday horizons, high-quality trade/quote data.
- **Failure mode:** transaction costs/slippage, venue fragmentation, latency disadvantage.
- **Practical signals:** volume imbalance, VWAP deviation, signed volume proxies, spread/impact monitor.

---

## 2) Key indicators and why/when they work

## 2.1 Price / Volume indicators
- **Momentum stack:** 20/60/120-day returns, MA cross, Donchian breakout.
  - Works in persistent trends; weaker in chop.
- **Volume confirmation:** OBV trend, volume spike percentile, VWAP distance.
  - Filters false breakouts; sensitive to one-off block prints.
- **Implementation tip:** require momentum + volume confirmation to reduce whipsaws.

## 2.2 Volatility indicators
- **ATR / realized volatility:** short-horizon risk scaling and stop calibration.
- **Implied vol indices (e.g., VIX complex):** forward stress expectations.
- **Term structure:** contango/backwardation signals regime and carry quality.
- **Implementation tip:** size down when vol regime shifts abruptly (vol shock gate).

## 2.3 Breadth indicators
- **Advance/decline line, % above 50D/200D, high-low spreads.**
- Works as “market participation health” for index signals.
- Divergence (index up, breadth down) often warns of fragility.

## 2.4 Market internals
- **Up/down volume ratio, new highs-lows, sector leadership rotation.**
- Useful for timing confirmation and avoiding late-cycle entries.

## 2.5 Macro / liquidity indicators
- **Financial conditions:** Chicago Fed NFCI trend.
- **Rates/liquidity proxies:** front-end rates path, real yields, dollar strength.
- **Event calendars:** FOMC, CPI/NFP windows.
- Implementation tip: near high-impact macro windows, reduce gross exposure or switch to event template.

---

## 3) Core indices and universes to monitor (watchboard baseline)

## 3.1 US
- **Equity benchmarks:** S&P 500, Nasdaq-100, Russell 2000, Dow.
- **Sector:** GICS sector proxies (XLK, XLF, XLE, XLV, XLI, XLY, XLP, XLU, XLB, XLRE, XLC).
- **Rates:** UST 2Y, 10Y, 30Y; 2s10s slope.
- **Credit:** IG/HY spread proxies (e.g., LQD/HYG OAS proxy).
- **Vol:** VIX, VIX3M, VVIX.

## 3.2 EU
- **Equity:** STOXX Europe 600, EURO STOXX 50, DAX, CAC 40.
- **Rates/Credit:** Bund 10Y, BTP-Bund spread, iTraxx main/CDX parity checks.
- **FX anchor:** EURUSD + EUR effective exchange rate context.

## 3.3 UK
- **Equity:** FTSE 100, FTSE 250.
- **Rates:** UK Gilt 2Y/10Y; GBP rates expectations.
- **FX:** GBPUSD, EURGBP.

## 3.4 Cross-asset global set
- **FX:** DXY, USDJPY, EURUSD, GBPUSD; BIS broad EER where available.
- **Commodities:** Brent/WTI, Nat Gas, Gold, Silver, Copper.
- **Volatility:** VIX family, MOVE (rates vol if available).

**Webapp recommendation:** tiered watchlist
- Tier-1 (always): SPX, NDX, RTY, VIX, UST2Y/10Y, DXY, Brent, Gold
- Tier-2 (regional): SX5E, STOXX600, FTSE100, DAX, CAC
- Tier-3 (strategy-specific): sector and factor baskets

---

## 4) Evidence-backed recommendations (selected references)

## 4.1 Momentum / Trend
- Moskowitz, Ooi, Pedersen (2012), **Time Series Momentum**, Journal of Financial Economics.
- Hurst, Ooi, Pedersen (2017), **A Century of Evidence on Trend-Following Investing** (AQR / Journal of Portfolio Management).

## 4.2 Value / Quality / Factors
- Fama & French (1993), **Common risk factors in returns on stocks and bonds**.
- Asness, Frazzini, Pedersen (2019), **Quality Minus Junk**.
- Ken French Data Library (factor research and implementation datasets):
  - https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html

## 4.3 Volatility / Risk Premia
- Cboe VIX documentation and product materials (implied vol benchmark):
  - https://www.cboe.com/tradable-products/vix

## 4.4 Macro / Liquidity
- Chicago Fed NFCI documentation (financial conditions):
  - https://fred.stlouisfed.org/series/NFCI
- BIS effective exchange rates overview (competitiveness/financial-conditions context):
  - https://data.bis.org/topics/EER

## 4.5 Event frameworks
- Federal Reserve FOMC calendars/statements:
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
- BLS release schedules (labor data timing):
  - https://www.bls.gov/schedule/news_release/

## 4.6 Practitioner references
- Grinold & Kahn, **Active Portfolio Management** (information ratio / breadth logic).
- Marcos López de Prado, **Advances in Financial Machine Learning** (labeling, backtest overfitting controls).
- Chan, **Algorithmic Trading** (practical alpha/risk implementation).

---

## 5) Practical webapp implementation design

## 5.1 Indicator/Index Watchboard (UI)

### Panels
1. **Regime panel**: Risk-On / Neutral / Risk-Off + confidence.
2. **Macro event panel**: upcoming high-impact events (T-24h/T-4h warnings).
3. **Cross-asset pulse**: equities, rates, credit, FX, commodities, vol (green/yellow/red status).
4. **Breadth/internal panel**: % above 200D, A/D trend, sector dispersion.
5. **Risk panel**: gross/net exposure, VaR proxy, stop distance utilization.

### UX rules
- Red badge if any hard guardrail breached.
- Tooltips include signal rationale and data freshness timestamp.
- “Explain decision” drawer should display contributing module scores.

## 5.2 Data model proposal

```json
{
  "timestamp": "2026-02-15T21:45:00Z",
  "symbol": "NVDA",
  "regime": {"label": "Risk-On", "confidence": 0.74},
  "indices": [
    {"code": "SPX", "last": 9999.0, "ret_1d": 0.42, "vol_regime": "normal", "source": "mock"},
    {"code": "VIX", "last": 20.6, "ret_1d": -1.06, "vol_regime": "elevated", "source": "mock"}
  ],
  "alpha_modules": {
    "trend": {"enabled": true, "score": 0.61, "confidence": 0.68},
    "mean_reversion": {"enabled": false, "score": null, "confidence": null},
    "volatility": {"enabled": true, "score": -0.12, "confidence": 0.57},
    "carry": {"enabled": false, "score": null, "confidence": null},
    "quality_value": {"enabled": true, "score": 0.23, "confidence": 0.55},
    "event_driven": {"enabled": true, "score": 0.05, "confidence": 0.40},
    "cross_asset_rv": {"enabled": true, "score": 0.31, "confidence": 0.52},
    "microstructure": {"enabled": false, "score": null, "confidence": null}
  },
  "risk_guardrails": {
    "max_position_pct": 0.05,
    "daily_loss_limit_pct": 0.015,
    "stop_loss_atr_multiple": 2.0,
    "event_blackout_hours": 4,
    "hard_breach": false
  },
  "decision": {"action": "BUY", "size_pct": 0.03, "reason": "Trend+Breadth positive, no hard risk breach"}
}
```

## 5.3 Alpha module toggles
- Add UI toggles for each alpha category.
- Each module outputs:
  - `score` in [-1, +1]
  - `confidence` in [0,1]
  - `data_quality` (good/stale/missing)
- Ensemble decision:
  - weighted sum by regime-conditioned weights
  - veto layer: guardrails can force HOLD/REDUCE

## 5.4 Regime filters

**Suggested first-pass rules (deterministic, transparent):**
- `Risk-Off` if:
  - VIX percentile > 80 OR
  - credit spread proxy widening > threshold OR
  - macro-event window active + elevated realized vol
- `Risk-On` if:
  - breadth strong, vol stable, credit tight, dollar not spiking
- else `Neutral`

**Per-regime module weighting:**
- Risk-On: trend/carry ↑, mean-reversion ↓
- Neutral: balanced blend
- Risk-Off: quality/defensive + event-aware + tight risk caps

## 5.5 Risk guardrails (hard constraints)
- Max position per symbol (e.g., 2–5%)
- Max gross exposure
- Daily loss stop (circuit breaker)
- ATR-based stop and trailing logic
- Event blackout windows around FOMC/CPI/NFP
- Liquidity gate (min ADV, max participation rate)

---

## 6) Mock-first implementation plan (if API keys unavailable)

## Phase 1 (now)
- Build mock adapters for:
  - indices snapshots
  - macro calendar
  - sentiment scores
  - breadth/internal stats
- Persist to local JSON fixtures under `data/mock/`.

## Phase 2
- Swap adapters one by one to real providers (feature-flagged).
- Keep the same schema to avoid frontend churn.

## Phase 3
- Add backtest harness and offline replay of historical snapshots.

---

## Actionable backlog (for this webapp repo)
1. `backend/watchboard_service.py` with normalized schema above.
2. `backend/modules/*.py` for each alpha module (score + confidence).
3. `frontend/watchboard.html` (or integrated section in existing page).
4. `docs/SIGNAL_GOVERNANCE.md` defining thresholds, vetoes, and versioning.
5. `tests/test_regime_and_guardrails.py` deterministic rule tests.

---

## Notes on evidence and access
- Some academic pages are access-restricted through anti-bot/CDN controls in this environment.
- References above were selected from widely recognized academic/exchange/practitioner sources; implementation should treat them as conceptual evidence and validate empirically with your own historical tests before deployment.
