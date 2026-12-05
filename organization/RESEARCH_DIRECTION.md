# Research Direction (Paper 2): Cold-Start Risk Forecasting for Newly Listed Crypto Assets

*Nicholas Tanzola · drafted 2026-12-03 · **adopted as Paper 2 on 2026-12-04** · living document.*
*The previous direction (Rough State-Space Networks) is banked in `banked/RoughSSM/` (see `BANKED.md` there).*
*Novelty was checked with targeted web and arXiv searches, not a full systematic review. Run a final arXiv sweep before committing (see Phase 0).*

> **Before building on this plan, see §0.** The plan below was written assuming full-time effort and a richer data picture than has been verified. §0 records what has been checked and what is still open.

## 0. Status, evidence and open decisions (added 2026-12-04)

### Data audit (2026-12-04): the main feasibility risk is cleared
Source: `data_audit/2026-12-04_listing_registry/` (registry CSVs plus the scripts that built them from the `data.binance.vision` S3 listing).
- **Delisted symbols are kept.** Spot: 206 of 723 USDT pairs no longer trade and are still archived (the live `BREAK` flag and the last archived month agree for 718/723). USDT perps: 165 stopped and are still archived.
- **The sample is large.** Assets first appearing on Binance (spot or perp): 2020: 106 · 2021: 125 · 2022: 44 · 2023: 66 · 2024: 98 · **2025: 229 · 2026 (to Nov): 403**. About 965 since 2021. 935 USDT perps in total.
- **Recent-heavy.** About two-thirds of listings since 2021 are from 2025–26. The listing-climate confound (§4) matters a lot, and any out-of-time split puts training mostly in one boom period.
- **Cross-listing confound, first look.** 457 perps never had a Binance spot USDT pair (most probably traded elsewhere first). 196 perps launched in the same month as spot, and 48 before spot. Those ~244 are the best candidates for genuine launches. The archive alone can't separate launches from cross-listings.
- **Not yet checked:** exact listing time (only first archived *month* so far; needs the first trade in each symbol's first file); pre-market perps specifically; USDC-margined perps; download size for the first 30–60 days per listing.
- Geo note: `api.binance.com` and `fapi.binance.com` return HTTP 451 from this machine. `data-api.binance.vision` and the S3 archive work.

### Open decisions (resolve during Phase 0)
- [ ] **Scope cut to fit the calendar.** §5 assumes ~full-time for 4–5 months; the real budget is ~1 h/day to Dec 17, ≥5 h/day to ~Jan 20, then ~15–20 h/week (confirm). Candidate cuts: perps only first; 3–4 baselines (age prior, empirical-Bayes HAR, pooled mature-asset model, one of TMAML/TSFM); no conformal wrapper; margin test kept simple.
- [ ] **Target venue and deadline** (ICAIF 2027, ~Aug, as before? or an earlier workshop for a stylized-facts paper?)
- [ ] **Markets:** perps only, or perps + spot
- [ ] **How to label genuine launches vs cross-listings** (Binance announcements? Launchpool/pre-market lists? first trade on any venue?)
- [ ] **Code location:** new repo, proposed `C:\Users\nickt\repos\ColdStartRisk`
- [ ] **Reuse of Paper 1:** event-time clocks may suit young listings, where activity changes enormously with age (possible encoder input, not a headline)

### Decision log
| date | decision |
|---|---|
| 2026-12-01 | Chose "market-informed architectures" (Rough SSM) as Paper 2; dropped learned sampler, predictable-target training and the scaling study. (Full log in `banked/RoughSSM/RESEARCH_DIRECTION.md` §12.) |
| 2026-12-04 | Listing-registry audit run: delisted symbols kept, ~965 new assets since 2021. **Switched Paper 2 to cold-start risk forecasting; banked Rough SSM.** Reason: as a new researcher with one paper, a well-bounded problem with a cleared feasibility risk and a guaranteed descriptive result is the better next step; Rough SSM's main risk (intraday room) was untested. Revisit Rough SSM after Paper 2. |

---

---

## 1. The problem in one paragraph

When a token starts trading on Binance (spot, USD-M perpetual, or pre-market perpetual), anyone who must set margin, quote liquidity or size a position needs a **forecast of its near-term return distribution right away**: volatility, and especially the left and right tails. At that moment the asset has almost no history of its own. Classical volatility models cannot even be estimated yet. HAR needs about a month of daily data for its monthly component, and GARCH needs hundreds of observations. Yet the first hours and days are exactly when volatility is most extreme and changing fastest. The research question:

> **Can a model pooled across hundreds of past listings, conditioned on listing age and on whatever own history exists so far, produce calibrated volatility and tail-risk forecasts for a brand-new asset, and how quickly does the value of that pooled prior decay as the asset's own history grows?**

---

## 2. Where this sits in the literature: the gap

The project sits where four literatures meet. Each covers part of the problem, and none covers all of it.

### 2.1 Crypto listing event studies (finance)
- A sizeable event-study literature measures **abnormal returns** around exchange listings and cross-listings. Examples: Benedetti & Kostovetsky; Momtaz; Ante; Ante & Meyer (2021, 250 cross-listings of 135 ICO tokens on 22 exchanges). Typical findings: positive abnormal returns around the event, then negative drift afterwards.
- The Blockchain Research Lab study notes in passing that **listings raise both liquidity and volatility**.
- **What's missing:** these papers are descriptive and mostly at daily frequency. They estimate average return effects. None of them **forecasts the conditional return distribution** of an individual new listing, and none evaluates risk forecasts out of sample.

### 2.2 Pooled / universal ML volatility forecasting (financial ML)
- Zhang, Zhang, Cucuringu & Qian (*J. Financial Econometrics*, 2024) pool stocks to forecast intraday realized volatility. Their models **generalize to stocks left out of training**, which they read as evidence of a universal volatility mechanism.
- DeepVol (Moreno-Pino & Zohren) uses high-frequency data for day-ahead volatility.
- Time-series foundation models (TSFMs): Goel et al. (2025) test TimesFM on realized volatility. Brini (2026) compares nine zero-shot TSFMs with HAR across 50 assets and finds **no uniform gain**.
- **What's missing:** the "unseen asset" tests in this literature use **mature assets with full histories**. A held-out stock with 10 years of data is a very different test from a token that is 3 hours old. Nobody has asked how universality behaves along the **asset life-cycle axis**, i.e. as a function of listing age.

### 2.3 Cold-start time-series forecasting (ML)
- N-BEATS meta-learning (Oreshkin et al., AAAI 2021), METAFORS (Norton et al., 2025) and, most directly, **TMAML** (NeurIPS 2026, arXiv 2610.04547) treat cold-start forecasting as a few-shot or few-window problem.
- **What's missing:** these are generic **point or mean forecasters** tested on retail, energy and similar benchmarks. They don't target **variance or tail quantiles**. Their assumption that new series resemble the old ones ignores a systematic **age-dependent nonstationarity**: new listings are not just short series, they are in a different regime that changes with age. They also don't use risk-specific evaluation (VaR/ES backtests, QLIKE).
- **Treat TMAML as your closest ML neighbour and your most important baseline.**

### 2.4 IPO aftermarket (traditional finance analogue)
- The IPO literature is dominated by **first-day underpricing and return prediction** (e.g., Colak, Fu & Hasan, *JBF* 2025, using XGBoost on 863 pre-IPO variables). An NBER paper notes that little is known about IPO return volatility in the first days of trading.
- **What's missing:** equity IPOs come in the hundreds per year, open with a book-built price, and trade only during market hours. Crypto listings trade 24/7 from the first second, often with leveraged perpetuals on day one or even before spot listing (Binance runs pre-market perpetuals). Crypto is a **richer and less studied** setting for the same question.

### 2.5 The gap, stated precisely
> No existing work forecasts the **full conditional return distribution (volatility and tails) of newly listed assets as a function of listing age**, from pooled cross-listing information plus a short, growing own history, with **risk-appropriate out-of-sample evaluation**.

Contributions you could defensibly claim:
1. **Stylized facts of listing age:** the first systematic, survivorship-free description of how intraday volatility, tail thickness, trade intensity and order-flow imbalance evolve as a function of time since listing, across the full Binance spot and perpetual universe.
2. **A cold-start risk forecasting benchmark:** a precise task definition (forecast at age τ using only information up to τ), with strong classical, pooled, TSFM and meta-learning baselines.
3. **An age-conditioned pooled distributional model**, plus a measured **decay curve** showing at what age a new asset's own history overtakes the pooled prior. That crossover point is a useful, interpretable result in its own right.
4. **An economic application:** margin and leverage-tier setting for new listings, framed as a quantile-forecasting problem.

---

## 3. Why I believe this is feasible

### 3.1 Data is free, complete enough, and exactly the right shape
- Binance's public archive (`data.binance.vision`) publishes **raw trades with an `isBuyerMaker` aggressor flag**, aggregated trades and klines down to **1 second**, for spot and USD-M/COIN-M futures. Trade history goes back to about 2019 for futures.
- The archive is organized by symbol, so the **first trade timestamp of each symbol defines its listing time** without needing announcement scraping. That gives an exact age clock.
- Third-party tooling suggests the futures archive **keeps delisted symbols**, which you need for a survivorship-free sample. Several hundred USDT perpetuals have existed since 2019 (about 327 trading at one recent count). **Verify retention yourself in week 1**; it's the single most important data assumption.
- Context variables come from the same source: BTC/ETH trades for market volatility, and the cross-section of other recent listings for the "listing climate".

### 3.2 The statistical setting is unusually favourable for a solo researcher
- **Built-in advantage for pooling.** For an asset a few hours old, per-asset models are undefined or extremely noisy. The pooled prior should help a lot early and less later. That gives you a measurable effect and a natural crossover to report, not a fight over tiny accuracy margins as in mature-asset volatility forecasting.
- **Lots of intraday data even early.** A new listing often prints thousands of trades in its first hour. The "short history" is short in calendar time, not in observations, which suits neural encoders.
- **Effective sample size is honest and adequate.** The independent unit is the *listing* (expect several hundred across spot and perps; count them in Phase 0), each contributing many forecast windows. That's enough to train a compact pooled model and to compute confidence intervals by **block-bootstrapping over listings**.
- **Models stay small.** A compact encoder (under ~2M parameters) plus a distributional head trains on one consumer GPU, or even a CPU, in hours.

### 3.3 Each failure mode still yields a paper
- If the pooled model wins early and the advantage decays with age, you have the main result plus the crossover curve.
- If a simple age-conditioned empirical-Bayes prior matches the neural model, that's a strong and useful finding: "the cold-start signal is mostly an age prior". Combined with the stylized-facts section, it's still publishable.
- If TSFMs or TMAML win, you have a rigorous benchmark showing it, in a domain where Brini (2026) found mixed results for mature assets.
- The descriptive "life-cycle of a listing" analysis (Phase 0) is valuable whatever happens later.

### 3.4 Scope is naturally bounded
The target (volatility and quantiles at a few horizons), the information set (own trades since listing plus market context) and the population (Binance listings) are all well defined. There's no simulator to build, no rollouts and no order book to reconstruct.

---

## 4. Main risks and how to handle them

| Risk | Why it matters | Mitigation |
|---|---|---|
| **Hidden history on other venues** | Many tokens trade elsewhere (DEXs, other CEXs) before Binance lists them, so "cold on Binance" ≠ "cold everywhere". | Classify listings as *genuine launches* (token generation event, Launchpool/airdrop, pre-market perp first) vs *cross-listings*. Report results separately. With Binance-only data, cross-listings are a fair test of how fast the model infers a regime it can't see. |
| **Delisted symbols missing** | Survivorship bias would overstate stability. | Verify archive retention in week 1. If gaps exist, document the missing share and run a bounded-bias robustness check. |
| **Heterogeneity** (memecoins vs L1s vs RWA) | One pooled model may average across very different regimes. | Learn from early-trading features (intensity, trade-size distribution, imbalance) rather than hand labels. Optionally add coarse metadata. Report by quantile of early activity. |
| **Market-regime confound** | Listings cluster in bull markets, and listing volatility tracks market volatility. | Condition on market context (BTC/ETH realized vol, recent listings' average vol). Test out-of-time on listings after a fixed cutoff date. |
| **Leakage across listings** | Concurrent listings share market shocks. | Split by **listing date** (train on listings before D, test after D + embargo), never at random. Bootstrap by listing. |
| **Contract-spec changes** | Binance adjusts leverage, tick size and margin tiers after launch. | Use returns and volatility (spec-invariant) as targets. Note spec changes as known events. |
| **Bid-ask bounce in early trading** | Wide early spreads inflate trade-based realized volatility. | Use subsampled or pre-averaged RV estimators and a de-bounced reference price. Compare 1s vs 5s vs 30s sampling. |

---

## 5. Plan of attack (high level)

Assumes roughly full-time effort. **Total: about 4–5 months.** Stretch goals add 1–2 months.

### Phase 0: Audit and stylized facts (weeks 1–3)
- Run the final novelty sweep on arXiv/SSRN: "new listing volatility", "cold-start volatility", "post-listing risk", "token launch volatility". Read TMAML closely.
- Enumerate every spot and USD-M symbol, its first-trade timestamp, delisting date and market type (spot / perp / pre-market perp). Build a **listing registry**.
- Confirm delisted-symbol retention. Count listings per year.
- Compute **stylized facts against listing age τ**: realized vol, jump frequency, tail index (Hill estimates on standardized returns), trade intensity, order-flow imbalance, spot–perp basis where both exist. Plot cross-sectional medians and bands.
- **Milestone:** a figure showing the "volatility life-cycle" of a listing. This is the paper's anchor exhibit.

### Phase 1: Task definition and baselines (weeks 3–6)
- **Query ages:** τ ∈ {15m, 1h, 4h, 12h, 1d, 3d, 7d, 14d, 30d}.
- **Horizons:** 5m, 1h, 1d forward.
- **Targets:** forward log realized variance; standardized forward return quantiles; VaR/ES at 1%/5% (left and right).
- **Information set at τ:** the asset's own trades since listing, market context, cross-section of other listings up to τ. Nothing after τ.
- **Baselines (all must be implemented before the proposed model):**
  1. *Age prior:* cross-sectional median log-RV at age τ from past listings.
  2. *Empirical-Bayes / shrinkage HAR:* own short-history estimate shrunk toward the age prior, with weights by history length.
  3. *GARCH / GJR with pooled priors*, where estimable.
  4. *Mature-asset pooled model* (Zhang-et-al.-style) applied to new listings, which tests whether "universality" extends to young assets.
  5. *Zero-shot TSFMs* (e.g. Chronos, TimesFM, Moirai) on the available history.
  6. *Meta-learning:* TMAML-style training on the same task.
- **Kill criterion:** if baselines 1–2 already fit within the noise floor at all ages, pivot to a descriptive + benchmark paper.

### Phase 2: Age-conditioned pooled distributional model (weeks 6–12)
- **Encoder:** variable-length encoder over the asset's own history since listing (1s bars or event-level), plus a market-context encoder and an **age embedding** φ(τ).
- **Head:** distributional output, i.e. log-RV mean/scale plus a skewed Student-t, or a GPD-spliced tail head for standardized returns. This is where the EVT work from your previous plan fits naturally.
- **Training:** **episodic cold-start sampling**. For each training listing, cut its history at a random age τ and forecast forward, so the model is trained on exactly the task it's tested on. Optionally add mature assets with their age clock set to "mature" as auxiliary data.
- **Loss:** NLL for the distribution, plus a pinball or Fissler–Ziegel term at the tail quantiles.
- **Optional:** an online adaptive-conformal wrapper for coverage guarantees during the fast-changing early period.

### Phase 3: Evaluation (weeks 12–16)
- **Out-of-time test:** all listings after a cutoff date, with an embargo.
- **Metrics by age bucket:** QLIKE and MSE on log-RV; pinball loss and Fissler–Ziegel score for VaR/ES; Kupiec/Christoffersen coverage tests on non-overlapping windows.
- **Comparisons:** Diebold–Mariano with listing-clustered (or block-bootstrap) standard errors.
- **The headline figure:** loss vs age τ for each model, showing where the pooled prior's advantage disappears (the crossover age).
- **Stratification:** genuine launch vs cross-listing; perp vs spot; activity quantiles; market regime.
- **Economic test:** a simple margin-setting exercise. Set initial margin at forecast ES over a liquidation horizon, then compare breach rates and capital tied up against fixed and age-schedule rules.

### Phase 4: Ablations and write-up (weeks 16–20)
- **Ablations:** no age embedding; no market context; no episodic training; Gaussian vs Student-t vs GPD head; trade-level vs 1s-bar encoder.
- **Release:** the listing registry and the benchmark split (from public data), which adds to the paper's citation value.
- **Venues:** ACM ICAIF or a NeurIPS/ICML time-series or finance workshop (fast feedback), then *Quantitative Finance* or *Journal of Financial Econometrics* (with the economic test strengthened).

### Stretch goals (+1–2 months)
- **Pre-market perps as a natural experiment:** tokens that trade as perps before spot listing. Does the perp period cut spot-launch uncertainty?
- **Transfer to other venues' listings**, if you later get Bybit/OKX data.
- **Link to liquidation risk:** do early tail forecasts predict the first liquidation cascade?

---

## 6. Expected outcome and what to watch

- **Most likely result:** large gains for pooled and age-conditioned models in the first hours to days, converging to own-history models after roughly 1–3 weeks. The exact crossover is the interesting number.
- **Where the neural model must earn its place:** beating the empirical-Bayes age prior (baseline 2). Reviewers will focus on this, so keep it strong and well tuned.
- **Biggest single threat:** the cross-listing confound (Section 4). Handle it explicitly from Phase 0 onward.

---

## 7. Key references

- Ante, L. & Meyer, A. (2021). Cross-listings of blockchain-based tokens issued through ICOs. *Journal of Economics and Finance / Decisions in Economics and Finance* (Springer). https://link.springer.com/10.1007/s10203-021-00323-0
- Blockchain Research Lab (2019). Market Reaction to Exchange Listings of Cryptocurrencies (working paper). https://www.blockchainresearchlab.org/wp-content/uploads/2019/10/Exploring-Market-Reactions-to-Exchange-Listings-of-Cryptocurrencies-BRL-working-paper3.pdf
- Zhang, C., Zhang, Y., Cucuringu, M. & Qian, Z. (2024). Volatility Forecasting with Machine Learning and Intraday Commonality. *J. Financial Econometrics* 22(2). https://arxiv.org/abs/2202.08962
- Moreno-Pino, F. & Zohren, S. DeepVol: Volatility Forecasting from High-Frequency Data with Dilated Causal Convolutions. https://arxiv.org/abs/2210.04797
- Goel, A., Pasricha, P., Magris, M. & Kanniainen, J. (2025). Foundation Time-Series AI Model for Realized Volatility Forecasting. https://arxiv.org/abs/2505.11163
- Brini, A. (2026). Forecasting Realized Volatility with Time Series Foundation Models: A Comparison with Econometric Benchmarks. https://arxiv.org/abs/2607.05291
- TMAML: Temporal Model-Agnostic Meta-Learning for Cold-Start Time Series Forecasting (NeurIPS 2026). https://arxiv.org/abs/2610.04547
- Oreshkin, B. et al. (2021). Meta-learning framework with applications to zero-shot time-series forecasting. *AAAI*. https://arxiv.org/abs/2002.02887
- Norton, D. et al. (2025). Tailored Forecasting from Short Time Series via Meta-learning (METAFORS). https://arxiv.org/abs/2501.16325
- Colak, G., Fu, M. & Hasan, I. (2025). Predicting IPO first-day returns: Evidence from machine learning analyses. *J. Banking & Finance* 178. https://ideas.repec.org/a/eee/jbfina/v178y2025ics0378426625001207.html
- NBER Working Paper w12295 on the dispersion of IPO initial returns. https://www.nber.org/system/files/working_papers/w12295/revisions/w12295.rev0.pdf
- Binance public data documentation. https://github.com/binance/binance-public-data
- Binance pre-market perpetual announcement (example). https://www.binance.com/en/support/announcement/be07ab993e9846b2a4c91458c8ce8468
