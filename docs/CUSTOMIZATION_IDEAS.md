# Customization Ideas (with evidence links)

## 1) RSS/News enrichment layer
**Idea:** ingest multiple RSS/news feeds (company-specific + macro) and deduplicate headlines before analyst prompts.

**Why it matters:** news freshness and source diversity reduce single-feed bias.

**Evidence links:**
- MarketWatch top stories RSS endpoint: https://www.marketwatch.com/rss/topstories
- Federal Reserve meeting calendars/statements: https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm

**MVP approach:**
- Add `NewsAdapter` with mocked feed parser now.
- Later add real adapters with source reliability scoring.

---

## 2) Sentiment + positioning overlays
**Idea:** add sentiment/positioning factors (headline sentiment, options sentiment proxies, social trend velocity).

**Why it matters:** sentiment often drives short-term dislocations before fundamentals catch up.

**Evidence links:**
- CME FedWatch (rate expectation proxy from futures pricing): https://www.cmegroup.com/markets/interest-rates/cme-fedwatch-tool.html
- Cboe VIX product page (implied volatility context): https://www.cboe.com/tradable_products/vix/

**MVP approach:**
- Mocked `SentimentAdapter` returning standardized z-scores.
- Add confidence weighting in final decision panel.

---

## 3) Regime filters (risk-on/risk-off)
**Idea:** classify regime using volatility + macro calendar context, then constrain strategy templates.

**Why it matters:** same signal can perform differently across regimes.

**Evidence links:**
- BLS release schedule (macro event timing): https://www.bls.gov/schedule/news_release/empsit.htm
- FOMC release schedule (policy-event regime shifts): https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm

**MVP approach:**
- Rule-based regime classifier (mocked input features).
- UI badge: `Risk-On`, `Neutral`, `Risk-Off`.

---

## 4) Economic calendar overlays in UI
**Idea:** overlay upcoming high-impact events (CPI, NFP, FOMC) onto run panel and block risky entries near events.

**Why it matters:** prevents avoidable event-risk exposure.

**Evidence links:**
- Federal Reserve calendar: https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
- BLS schedule: https://www.bls.gov/schedule/news_release/

**MVP approach:**
- Start with mocked calendar adapter and static JSON feed.
- Add pre-trade warning chips in result panel.

---

## 5) Risk controls library
**Idea:** codify max position size, stop-loss, max daily loss, and exposure caps by sector/symbol.

**Why it matters:** robust risk framework often dominates alpha quality in production.

**MVP approach:**
- Implement policy engine in backend (deterministic rules first).
- Show pass/fail checks in result panel.
