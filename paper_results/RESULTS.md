# Data and results

> **Frozen.** This replication package has moved to its own repo, `taxes-support-size`. The copy in `nash-climate/paper_results/` is frozen as of commit `bd11205` (17 December 2026) and won't get further updates; make changes in the new repo.

Every number here comes from one script, `run_results.py`. It reads only the files in `input/`, which
`fetch_data.py` downloads (`data_inputs.md` lists them all), and takes about 7 seconds:

```
python fetch_data.py       # once
python run_results.py
```

It writes 14 CSVs to `csv/`, listed at the end. The inputs used here were downloaded on 15 December 2026, except two snapshots from 2026 (Dolphin, OECD effective carbon rates; see `data_inputs.md`).

**One rule for timing.** Each outcome is averaged over the 5 years ending at its latest data year, using whichever
of those years the country has. Population and every control are averaged over the same 5 years. The dynamics
section uses each period's own population (section 5).

**Conventions.** Size is the log of mean population over the window. Each measure is regressed on it by OLS with
HC1 standard errors. Coefficients are standardised: SDs of the measure per SD of log population. Stars: \*\*\*
p<0.01, \*\* p<0.05, \* p<0.1. N is in parentheses. "Controls" means all six controls in section 4.3, standardised
and entered linearly. This is the main specification.

**Samples.**
- **All:** every country that has the measure and the controls.
- **Excl. big 3:** drops the US, China and India.
- **EPS-40:** the 40 OECD EPS countries, so every measure can be compared on the same countries.

**Hump test.** Adds log population squared and applies the Lind & Mehlum (2010) test for an inverted U. The slope
must be positive at the smallest country and negative at the largest; p is the larger of the two one-sided
p-values.

---

## Windows

| Window (outcome and controls) | Measures | Notes |
|---|---|---|
| **2020–24** | CAPMF (all scores), Dolphin prices, IEA R&D, CPL R&D, IEA spending tracker | 2024 is the latest year in each. The tracker is one Sept 2024 snapshot, used as is (below) |
| **2016–20** | OECD EPS overall scores (non-price, carbon price) and the EPS share | The EPS ends in 2020. The outcome is the 2016–20 mean of the EPS score |
| **2019–23** | OECD effective carbon rate | Only 2021 and 2023 are in the file used; the outcome is their mean. It is a 2026 snapshot that includes the US: the current OECD release marks US values missing (`data_inputs.md`) |
| **Earliest of the two** | Tilts and shares | A tilt takes the window of its earlier part. Spending − OECD effective rate uses 2019–23; spending − Dolphin uses 2020–24 |

Within each window:
- **Gini:** the window mean. Countries with none take their latest value from the 10 years before, else the
  nearest later value. For 2020–24, 115 countries use the window mean and 49 an earlier year (section 4.3).
- **Fossil fuel assets:** the 1995 stock divided by window population. It is an initial endowment, and the CWON
  data start in 1995; the outline says 1990.
- **IEA spending tracker:** every program in the Sept 2024 snapshot, past, current and committed future tranches,
  as % of 2023 GDP. It is not a panel, so it enters as is in every window.
- **IEA and CPL R&D:** each country's mean over whichever 2020–24 years it has. Countries with nothing in 2020–24
  are left out, and older data are not used.
  - **Left out of IEA R&D:** the US (the IEA file stops in 2015), Greece and Luxembourg.
  - **Left out of CPL:** Greece, Luxembourg and Saudi Arabia.
  - **China (CPL):** no renewables RD&D after 2019. Its 2023 energy efficiency figure is a ~7× spike (as in
    2015–18) and is dropped.
- **Gaps:** IEA R&D 2024 covers 29 of 31 countries; CAPMF 2024 has
  about 3× as many OECD-estimated values as earlier years.

---

## 4. Data

### 4.1 Measures of subsidies

| | Measure | Definition | Window | Countries (with controls) |
|---|---|---|---|---|
| **1. Spending** | IEA R&D | Low-carbon public RD&D (total minus fossil), % of GDP, logged. No US: the IEA file has US data only to 2015 | 2020–24 | 30 (30) |
| | CPL R&D | Climate Policy Lab RD&D (low-carbon groups), % of GDP (PPP), logged. Built on the IEA budgets but covers 2000–24 and adds the US, China, India and South Africa | 2020–24 | 36 (36) |
| | IEA spending tracker | Clean energy investment support (all but consumer affordability), every program as of Sept 2024, % of 2023 GDP, log(1+x). Budget commitments, not outlays | Sept 2024 snapshot | 74 (67) |
| | **R&D index** | Mean of z(IEA R&D) and z(CPL R&D), using whichever exists | 2020–24 | 36 (36) |
| | **Spending composite** | Mean of z(R&D index) and z(tracker). Tracker records with R&D-type titles (about 3% of tracker money) are dropped first, so R&D isn't counted twice | 2020–24; tracker snapshot | 36 (36) |
| **2. OECD scores** | **CAPMF non-price, US and Brazil imputed** (main) | Equal weights on renewable certificates, max(feed-in tariff, auction), and financial support for renewables in electricity, buildings and transport (0–10) | 2020–24 | 109 (96) |
| | CAPMF deployment, imputed | ½ certificates, ½ max(feed-in tariff, auction) | 2020–24 | 130 (108) |
| | CAPMF non-price (EPS weights), imputed | ½ certificates, ¼ RD&D, ¼ max(feed-in tariff, auction) | 2020–24 | 32 (32) |
| | *Robustness:* CAPMF without imputing | The same three without the US and Brazil | 2020–24 | 107 / 128 / 30 |
| | *Robustness:* EPS non-price (overall) | Renewable trading schemes, R&D, solar and wind support (0–6) | 2016–20 | 40 (40) |

The patent tilt is dropped. The EPS enters only through its overall non-price and carbon-price scores; its R&D component is no longer used as a spending measure.

### 4.2 Measures of taxes

| | Measure | Definition | Window | Countries (with controls) |
|---|---|---|---|---|
| **1. Pricing** | **Dolphin & Merkle, corrected** (main) | Emissions-weighted carbon price, taxes plus ETS including sub-national schemes, 2021 US$/tCO₂. Corrected from the World Bank Carbon Pricing Dashboard: Uruguay's coverage (16.8% → 4.5% of GHG), plus Albania's carbon tax and Liechtenstein's Swiss levy and EU ETS, which Dolphin misses | 2020–24 | 195 (136); 49 positive |
| | Dolphin & Merkle, as published | The same without the corrections | 2020–24 | 195 (136) |
| | *Robustness:* OECD effective carbon rate | Carbon taxes + ETS + **fuel excise taxes**, EUR/tCO₂e. Mean of 2021 and 2023. Includes the US (snapshot) | 2019–23 | 79 (77) |
| **2. OECD scores** | **CAPMF carbon price, US and Brazil imputed** (main) | Mean of the carbon tax and ETS scores, each averaged over electricity, industry, buildings and transport (0–10) | 2020–24 | 132 (109); 46 positive |
| | *Robustness:* CAPMF without imputing | The same without the US and Brazil | 2020–24 | 130 (107) |
| | *Robustness:* EPS carbon price | Mean of the CO₂ tax and CO₂ trading scores (0–6) | 2016–20 | 40 (40) |

### 4.3 Controls

Each control is a mean over the measure's window (cross-section) or the 5-year period (dynamics), using whichever
of those years have data. No control is winsorised or zero-filled, and only land area is imputed (below). Each enters standardised and
linearly.

| Control | Source | Construction and cleaning |
|---|---|---|
| **GDP per capita** | World Bank | Current US$ in the cross-section; constant 2015 US$ in the dynamics, so periods are comparable |
| **Gini** | World Bank (`SI.POV.GINI`) | Window mean. If none: the latest value in the 10 years before; if still none, the nearest later value (`gini_src` and `gini_year` in `data_country.csv` and `dynamics_controls.csv`). **New Zealand** has no World Bank Gini in any year; it gets the OECD Income Distribution Database value for 2020, 31.8, in every window and period. **Jordan**'s World Bank series ends in 2010 (33.7; no later survey has been published), so in 2021–25, the one period with no other value, it keeps the 2010 figure. This is the only exception to the 10-year limit |
| **Corruption** | V-Dem political corruption index, via Our World in Data | Window mean. OWID aggregates (`OWID_*`) removed |
| **Democracy** | V-Dem electoral democracy index, via Our World in Data | As corruption |
| **Population density** | World Bank population ÷ land area | Both window means. Land area barely changes, so where the window has none (e.g. 2024 for ~45 countries, or Belgium and Luxembourg before 2000) it is the country's mean over every year in the file, 1990–2024. Density is never missing |
| **Fossil fuel assets per person** | World Bank Changing Wealth of Nations | Oil, gas and coal subsoil assets (real chained 2019 US$) in **1995**, the first CWON year, as an initial endowment (the outline says 1990), divided by window population. CWON records zero for 47 countries with no reserves; countries absent from CWON are missing, not zero |

**Population** (`SP.POP.TOTL`) comes from one World Bank file, `input/wb_wdi.csv`, for both the cross-section and
the dynamics. It is averaged over the same window or period as the outcome.

**How Gini is filled:**

| Window or period | Window mean | Earlier year (≤ 10 years) | Later year | New Zealand (OECD) |
|---|---|---|---|---|
| 2020–24 (cross-section) | 115 | 49 | 0 | 1 |
| 2019–23 (OECD rate) | 123 | 42 | 0 | 1 |
| 2016–20 (EPS) | 127 | 36 | 3 | 1 |
| 1991–95 (dynamics) | 97 | 3 | 71 | 1 |
| 1996–00 | 106 | 18 | 47 | 1 |
| 2001–05 | 131 | 18 | 22 | 1 |
| 2006–10 | 135 | 23 | 12 | 1 |
| 2011–15 | 138 | 23 | 7 | 1 |
| 2021–25 | 108 | 55 + Jordan (2010) | 0 | 1 |

Later values matter only in the dynamics' early periods. Among the EPS countries they fill Japan (2008 value) and
Korea (2006) for 1991–2005, and Portugal and Iceland (2003) for 1991–2000. Most of the 71 later values in 1991–95
are outside the EPS group and enter only the CAPMF dynamics.

**Countries each control drops.** Each cell counts the countries in the main sample that have every other control
but lack this one (`data_controls.csv`). Corruption and democracy both come from V-Dem and are always missing
together, so they are counted as a pair:

| Measure | N, all controls | Gini | Fossil assets | V-Dem (corruption + democracy) | Density |
|---|---|---|---|---|---|
| Dolphin price | 136 | 10 | 16 | 2 | 0 |
| CAPMF price | 109 | 7 | 9 | 1 | 0 |
| CAPMF non-price | 96 | 6 | 5 | 0 | 0 |
| CAPMF deployment | 108 | 7 | 9 | 1 | 0 |
| IEA spending tracker | 67 | 4 | 1 | 1 | 0 |
| OECD effective carbon rate | 77 | 1 | 1 | 0 | 0 |
| EPS scores, IEA and CPL R&D, R&D index, composite | 30–40 | 0 | 0 | 0 | 0 |

- **Gini:** drops mostly Gulf states, Singapore and a few others (aze bhr guy khm kwt omn png sau sgp tto).
- **Fossil assets:** drop mostly small island states.
- **V-Dem:** drops Belize and St Lucia.
- **Density:** never missing.
- **OECD and IEA samples:** every control is available for every country.

**Does dropping a control change the results?** Each non-GDP control, and the V-Dem pair, was dropped from the main
specification in turn (`controls_leave_one_out.csv`). No main coefficient changes sign. Changes in significance:

| Control dropped | What changes |
|---|---|
| **Gini** | Weakens every R&D measure: IEA R&D +0.40\*\* → +0.19, CPL +0.35\* → +0.19, R&D index +0.36\* → +0.20, composite +0.30\* → +0.05. Tilts unaffected. Tax hump p 0.024 → 0.059 |
| **V-Dem (both)** | Weakens the spending measures: CPL +0.35\* → +0.10, R&D index +0.36\* → +0.10, composite +0.30\* → +0.09, tracker +0.27\*\*\* → +0.19\*. CAPMF price +0.13\*\* → +0.07. Tax hump p 0.024 → 0.010 |
| **Democracy** (alone) | CPL R&D +0.35\* → +0.22, R&D index +0.36\* → +0.23. Tax hump p → 0.009 |
| **Corruption** (alone) | Nothing material (tax hump p 0.031) |
| **Fossil assets** | CAPMF price +0.13\*\* → +0.19\*\*\* (9 more countries). Tax hump p → 0.008 |
| **Population density** | CPL and R&D index become significant at 5% |

**Summary:**
- **The tilts and the CAPMF and EPS score results** survive dropping any control. Every tilt keeps its sign and stays significant at 10%.
- **The tax hump** stays significant at 10% whichever control is dropped, and at 5% unless it is Gini.
- **The R&D spending results** depend on Gini and V-Dem alongside GDP per capita; without either they are not significant.

### 4.4 Imputation and cleaning of the measures

**US and Brazil in CAPMF.**
- **Why:** CAPMF suppresses every US and Brazil value. Both are in the EPS, so each CAPMF score is predicted from
  the country's EPS counterpart.
- **How:**
  - **Fit:** an OLS of the CAPMF window mean on the EPS 2016–20 mean (the EPS's latest window), among the
    countries in both.
  - **Prediction:** applied to the US and Brazil, clipped to 0–10.
  - **Every window:** the fit is redone for each CAPMF window (`imputed_us_bra.csv`).
- **Carbon price is a hurdle:**
  - **Brazil:** has no explicit carbon price through 2024 and an EPS carbon-price score of 0, so it gets 0.
  - **US:** has RGGI and California's ETS. Its value comes from the OLS fitted only on countries positive on both
    scores.
- **Pairings:** the CAPMF deployment scores are predicted from EPS deployment, and the other non-price scores from
  EPS non-price. The no-certificate versions use the matching no-certificate EPS score.
- **Robustness:** every CAPMF result is also run on the published scores without the US and Brazil
  (`_pub` measures).

Imputed values for 2020–24 (CAPMF 0–10; EPS 0–6):

| CAPMF measure | EPS predictor | US: EPS → imputed | Brazil: EPS → imputed | Fit N | R² | Leave-one-out RMSE (CAPMF SD) |
|---|---|---|---|---|---|---|
| Carbon price | EPS carbon price | 0.5 → 2.50 | 0.0 → 0 (hurdle) | 32 | 0.28 | 1.16 (1.32) |
| Non-price broad | EPS non-price | 3.1 → 5.98 | 0.5 → 3.33 | 34 | 0.34 | 1.77 (2.08) |
| Deployment | EPS deployment | 2.6 → 3.24 | 0.0 → 0.40 | 38 | 0.45 | 1.52 (1.99) |
| Non-price, EPS weights | EPS non-price | 3.1 → 4.79 | 0.5 → 1.34 | 28 | 0.64 | 1.21 (1.94) |
| Non-price broad, no certificates | EPS non-price, no trading scheme | 2.0 → 4.90 | 1.0 → 4.27 | 34 | 0.13 | 2.26 (2.34) |
| Deployment, no certificates | EPS solar and wind support | 1.0 → 1.21 | 0.0 → 0.54 | 38 | 0.32 | 1.93 (2.24) |
| Non-price EPS weights, no certificates | EPS non-price, no trading scheme | 2.0 → 3.24 | 1.0 → 2.35 | 28 | 0.47 | 1.38 (1.79) |

**How much the imputation matters.**
- **The fits are loose:** for the broad and no-certificate measures, the leave-one-out error is close to the CAPMF
  standard deviation. So the published-only results are the check that matters.
- **H2 and H3 levels:** the published-only results are almost the same:

  | Measure, controls | Imputed | Published only |
  |---|---|---|
  | Broad | +0.36\*\*\* | +0.35\*\*\* |
  | Deployment | +0.43\*\*\* | +0.45\*\*\* |
  | EPS weights | +0.53\*\*\* | +0.52\*\*\* |
  | Carbon price | +0.13\*\* | +0.16\*\* |

- **H1 tilts:** imputing the US matters more, because the US has a high non-price score and a low price score.

  | Tilt, controls | Imputed | Published only |
  |---|---|---|
  | Broad | +0.21\* | +0.15 (p = 0.19) |
  | EPS weights | +0.37\*\* | +0.28 (p = 0.17) |
  | Deployment | +0.23\*\*\* | +0.22\*\* |

**Cleaning of each source** (all in `run_results.py`):

| Source | Cleaning |
|---|---|
| **All** | Each measure is the mean over its window of whichever years have data. Country codes are lowercase ISO3, mapped from country names with the files in `input/`. Regional aggregates (World Bank, OWID, CAPMF's EU27) are dropped. Logged measures are missing, not zero, where the level is 0 |
| **CAPMF** | The 15 instrument scores are pivoted to country × year. A composite is missing in a year when any of its parts is missing (no partial means), so the sample is set by the sparsest part (RD&D is scored for only about 31 countries). Feed-in tariff and auction scores enter as their maximum, so countries using either are not penalised for lacking the other |
| **EPS** | Restricted to the 40 countries scored in 2020 (the EPS-40). Carbon-price, non-price, R&D and deployment scores are rebuilt from the instruments (section 4.1) rather than taken from the OECD's sub-indices |
| **IEA R&D** | Country-years with zero total budget are dropped. Low-carbon = total minus fossil fuels (IEA group B), so nuclear, hydrogen, storage and cross-cutting R&D are included. GDP (PPP) is backed out of the IEA's own RD&D per thousand GDP, so numerator and denominator share prices. The API has no US data after 2015 |
| **CPL R&D** | The fossil fuel group (GROUP 2) is dropped. China's energy-efficiency RD&D jumps about 7× in 2015, 2017, 2018 and 2023 (above 4× its median), so those four country-years are dropped; an assert checks the list. Each group's window mean is divided by World Bank GDP (PPP) and summed over groups. China reports no renewables RD&D after 2019 |
| **IEA spending tracker** | Government-funded records only. The 3 records missing a start year or technology are dropped. Consumer energy affordability (32% of the money) is excluded. EU-level programs are dropped, since they belong to no country. Every program in the Sept 2024 snapshot counts, including tranches starting after 2024, divided by 2023 GDP. For the composite, records with R&D-type titles (3% of the money) are dropped so R&D isn't counted twice |
| **Dolphin & Merkle** | National jurisdictions only. Corrected for Uruguay, Albania and Liechtenstein (section 4.2); the corrected values are lower bounds on a CO₂-weighted price |
| **OECD effective carbon rate** | The 2026 snapshot that still has the US (`data_inputs.md`). Effective rate (`ECRATE`), not the net rate. 2021 and 2023 only |
| **Standardisation** | Composites, tilts and the R&D index z-score each part on the countries that have it (for tilts and the composite, on the countries with both parts), in the pair's window. Regression coefficients are standardised by the SDs in the regression sample |

---

## 5. Results

### H1. Larger countries lean more toward subsidies than taxes: support on nearly every measure

**Main measure: the tilt** z(subsidy) − z(tax). Each part is standardised on the countries that have both, in the
pair's window.
- **Like for like only:** spending (% of GDP) is compared with dollar carbon prices, entered as log(1 + price).
  Policy scores are compared only with the carbon-price score from the same source (CAPMF with CAPMF, EPS with
  EPS). A continuous measure is never set against a rating.
- **No problem with zero taxes:** every country without a carbon price gets the same z(tax), so the tilt still
  ranks them by how much they subsidise.
- **It is not a ratio:** it compares where a country sits in the subsidy distribution with where it sits in the
  tax distribution. The claim it tests is that larger countries lean more toward subsidies than toward taxes.
- **It depends on the sample:** the same pair standardised on a different set of countries can give a somewhat
  different coefficient.

**Spending against carbon prices** (2020–24; the OECD rate pairs are 2019–23):

| Spending measure | − Dolphin, no controls | − Dolphin, controls | − Dolphin, controls, excl. big 3 | − Dolphin, controls, EPS-40 | − OECD effective rate, controls |
|---|---|---|---|---|---|
| **Spending composite** (main) | +0.49\*\*\* (36) | +0.69\*\*\* (36) | +0.43 (33) | +0.86\*\*\* (33) | +0.65\*\*\* (35) |
| R&D index | +0.58\*\*\* (36) | +0.67\*\*\* (36) | +0.41 (33) | +0.88\*\*\* (33) | +0.66\*\*\* (35) |
| IEA R&D | +0.57\*\*\* (30) | +0.58\*\*\* (30) | +0.58\*\*\* (30) | +0.65\*\*\* (29) | +0.56\*\*\* (30) |
| CPL R&D | +0.58\*\*\* (36) | +0.66\*\*\* (36) | +0.41 (33) | +0.88\*\*\* (33) | +0.65\*\*\* (35) |
| IEA spending tracker | +0.46\*\*\* (73) | +0.48\*\*\* (67) | +0.43\*\*\* (64) | +0.61\*\*\* (39) | +0.50\*\*\* (57) |

The published Dolphin price gives the same coefficients to ±0.03.

**Policy scores against the same source's carbon-price score:**

| Score pair | No controls | Controls | Controls, excl. big 3 | Controls, EPS-40 |
|---|---|---|---|---|
| **CAPMF non-price − CAPMF price** (imputed, main) | +0.28\*\* (109) | +0.21\* (96) | +0.14 (93) | +0.39\*\* (36) |
| CAPMF deployment − CAPMF price (imputed) | +0.26\*\*\* (130) | +0.23\*\*\* (108) | +0.20\*\* (105) | +0.40\*\* (40) |
| CAPMF non-price, EPS weights − CAPMF price (imputed) | +0.52\*\*\* (32) | +0.37\*\* (32) | +0.32 (31) | +0.36\* (30) |
| CAPMF non-price − CAPMF price (not imputed) | +0.26\*\* (107) | +0.15 (94) | +0.12 (92) | +0.26 (34) |
| CAPMF deployment − CAPMF price (not imputed) | +0.26\*\*\* (128) | +0.22\*\* (106) | +0.20\*\* (104) | +0.37 (38) |
| CAPMF non-price, EPS weights − CAPMF price (not imputed) | +0.48\*\*\* (30) | +0.28 (30) | +0.28 (30) | +0.28 (28) |
| EPS non-price − EPS carbon price (2016–20) | +0.47\*\*\* (40) | +0.43\* (40) | +0.28 (37) | same |

**Summary.** There are 22 like-for-like tilts. **All 22 are positive with and without controls.** With controls 20
are significant at 10% and 18 at 5%; without controls 22 and 21.
- **Spending against prices is the strongest evidence:** +0.48 to +0.69 with controls, all significant at 1%.
  - **Without the big 3:** IEA R&D and the tracker stay significant at 1%. CPL, the R&D index and the composite
    keep coefficients of about +0.42, but on 33 countries they lose significance (p = 0.10–0.15).
- **Scores against scores are smaller:** +0.15 to +0.43. The CAPMF price score rises with population through
  entry (H3), which narrows the tilt.
  - **Significant with controls:** the main CAPMF tilts (+0.21 to +0.37) and the EPS tilt.
  - **Not significant:** two of the three unimputed CAPMF tilts. They lose the US, the one large country that
    subsidises heavily and prices little.
- **Controls don't matter:** no main tilt changes sign or loses 10% significance when any control is dropped.
- **Curvature:** no tilt has a significant inverted U (hump test p ≥ 0.5).

**Robustness: shares** s / (s + T), on one scale, for the 40 EPS countries only. Most of these countries price
carbon, so the share is defined and varies.

| Share | No controls | Controls | Controls, excl. big 3 |
|---|---|---|---|
| EPS: non-price / (non-price + carbon price) (2016–20) | +0.48\*\*\* (39) | +0.35 (39) | +0.33 (36) |
| CAPMF non-price (EPS weights) / (+ price), imputed (2020–24) | +0.67\*\*\* (30) | +0.39\*\*\* (30) | +0.43\*\* (29) |
| CAPMF deployment / (+ price), imputed | +0.51\*\*\* (39) | +0.34\*\* (39) | +0.43\*\*\* (36) |
| CAPMF non-price / (+ price), imputed | +0.43\*\* (35) | +0.15 (35) | +0.23 (32) |

- **Every share rises with population.**
  - Without controls all four are significant.
  - With controls, two of four are significant. The EPS share falls just short (p = 0.12), but it is significant
    at 5% when Gini, density or V-Dem is dropped.
- **Why the wide CAPMF sample is excluded:** 70 of its 109 countries have a mean carbon price of 0, and 22 of those
  also score 0 on non-price support.
  - **What the share becomes:** it is 1 or undefined for most of that sample, so it measures *whether* a country
    prices carbon, not how far it leans toward subsidies.
  - **The result:** in the previous version it gave −0.15\* with controls. The tilt has no such problem.
- **Curvature:** no share has a significant inverted U (hump test p ≥ 0.15).

### H2. Subsidies rise with population: support on most measures, with controls

| Measure (window) | No controls | GDP pc only | Controls | Controls, excl. big 3 | Controls, EPS-40 |
|---|---|---|---|---|---|
| **OECD scores** | | | | | |
| CAPMF non-price, imputed (main) (2020–24) | +0.25\*\*\* (109) | +0.32\*\*\* | +0.36\*\*\* (96) | +0.28\*\*\* (93) | +0.56\*\*\* (36) |
| CAPMF deployment, imputed (2020–24) | +0.32\*\*\* (130) | +0.37\*\*\* | +0.43\*\*\* (108) | +0.38\*\*\* (105) | +0.64\*\*\* (40) |
| CAPMF non-price, EPS weights, imputed (2020–24) | +0.39\*\*\* (32) | +0.45\*\*\* | +0.53\*\*\* (32) | +0.53\*\*\* (31) | +0.47\*\*\* (30) |
| CAPMF non-price, not imputed (2020–24) | +0.22\*\* (107) | +0.32\*\*\* | +0.35\*\*\* (94) | +0.27\*\*\* (92) | +0.54\*\* (34) |
| EPS non-price, overall (2016–20) | +0.08 (40) | +0.41\*\*\* | +0.57\*\*\* (40) | +0.44\*\* (37) | same |
| **Spending** | | | | | |
| Spending composite (2020–24) | −0.16 (36) | −0.04 | +0.30\* (36) | +0.17 (33) | +0.36\*\* (33) |
| R&D index (2020–24) | −0.02 (36) | +0.09 | +0.36\* (36) | +0.19 (33) | +0.48\*\*\* (33) |
| IEA R&D (2020–24) | −0.03 (30) | +0.14 | +0.40\*\* (30) | +0.40\*\* (30) | +0.50\*\*\* (29) |
| CPL R&D (2020–24) | −0.02 (36) | +0.09 | +0.35\* (36) | +0.20 (33) | +0.48\*\*\* (33) |
| IEA spending tracker (2020–24) | +0.00 (74) | +0.15 | +0.27\*\*\* (67) | +0.22\*\* (64) | +0.41\*\* (39) |

- **OECD scores:** every subsidy score rises with population once controls are in (+0.35 to +0.57).
  - **The CAPMF measures** rise even without controls (+0.22 to +0.39) and hold without the big 3.
  - **Imputation doesn't matter:** imputed and unimputed coefficients agree to ±0.02.
- **Spending:** every measure is positive with controls (+0.27 to +0.40), and significant at 10% or better.
  - **Strongest:** the tracker (+0.27, p < 0.01, 67 countries) and IEA R&D (+0.40, p < 0.05).
  - **Significant at 10%:** CPL R&D (+0.35\*, p = 0.06), the R&D index (+0.36\*, p = 0.06) and the composite
    (+0.30\*, p = 0.09). They add the US, China, India and South Africa to the IEA countries.
  - **They lean on the big 3:** without the US, China and India they fall to +0.17 to +0.20 (n.s.).
  - **The extra small countries pull them down:** on the 33 EPS countries, which drops the UAE, Latvia and
    Lithuania, they rise to +0.36\*\* to +0.48\*\*\*.
  - **Without controls** they are flat or slightly negative, because small rich countries spend heavily.
  - **GDP per capita alone isn't enough** (−0.04 to +0.15, none significant); Gini and V-Dem do the rest
    (section 4.3).
- **Curvature:** no subsidy measure has a significant inverted U (hump test p ≥ 0.40).

### H3. Taxes are not monotonically increasing in population: the hump is not robust, but nothing rises

| Measure (window) | Linear, no controls | Linear, controls | Hump test p, no controls | Hump test p, controls | Peak (m), controls | Slope at largest country, t |
|---|---|---|---|---|---|---|
| **Dolphin price, corrected** (2020–24; 195 / 136) | −0.01 | −0.01 | 0.069 | **0.024** | 14.0 (5.1–39) | −2.0 |
| — price > 0 (49 / 46) | −0.44\*\*\* | −0.11 | 0.72 | 0.069 | 7.3 (2.0–27) | −2.0 |
| — excl. big 3 | +0.00 | +0.03 | 0.077 | **0.015** | 13.9 | −2.2 |
| — EPS-40 | −0.50\*\*\* | −0.04 | 0.35 | 0.11 | — | −1.8 |
| Dolphin price, as published | +0.04 | −0.01 | **0.001** | **0.026** | 12.9 | −2.0 |
| — price > 0 | −0.41\*\*\* | −0.20 | 0.23 | 0.15 | — | −2.0 |
| OECD effective carbon rate (2019–23; 79 / 77) | −0.50\*\*\* | −0.16\*\* | 1.00 | 0.46 | — | −1.7 |
| **CAPMF price, imputed** (2020–24; 132 / 109) | +0.01 | +0.13\*\* | 0.22 | 0.73 | — | +0.6 |
| — price > 0 (46 / 45) | −0.21\* | −0.05 | 0.67 | 0.40 | — | −0.6 |
| CAPMF price, not imputed | +0.01 | +0.17\*\* | 0.18 | 0.87 | — | +1.1 |
| EPS carbon price (2016–20; 40) | −0.47\*\*\* | +0.05 | 0.70 | 0.37 | — | −0.3 |

**Whether a country prices vs how much:**

| | No controls | Controls |
|---|---|---|
| Prices at all, Dolphin (linear probability) | +0.17\*\*\* (195) | +0.18\*\*\* (136) |
| Prices at all, CAPMF | +0.09 (132) | +0.21\*\*\* (109) |
| log Dolphin price, if positive | −0.53\*\*\* (49) | −0.31\*\* (46) |
| log OECD effective rate, if positive | −0.50\*\*\* (75) | −0.20\*\* (73) |
| log CAPMF price, if positive | −0.28\* (46) | −0.19 (45) |

- **The hump is in Dolphin prices only.**
  - **Where it holds:** with controls it is significant at 5% (p = 0.024 corrected, 0.026 published, 0.015
    without the big 3), peaking at 13–14 million. The positive-only version is at 10% (p = 0.069).
  - **Where it doesn't:** it fails on the EPS-40 countries (p = 0.11), on the OECD rate (p = 0.46), on CAPMF
    (p = 0.73) and on the EPS score (p = 0.37).
- **Nothing rises monotonically.**
  - **Falling or flat:** among countries that price carbon, the price falls with population (Dolphin −0.31\*\*,
    OECD −0.20\*\*) or is flat (CAPMF). The fitted slope at the most populous country is negative in every
    Dolphin, OECD and EPS specification.
  - **The one positive coefficient:** CAPMF price with controls (+0.13\*\*, +0.17\*\* unimputed). It comes from
    entry: larger countries are more likely to price at all (CAPMF +0.21\*\*\*, Dolphin +0.18\*\*\*), not to price
    higher. This is the pattern a fixed cost of taxing predicts.
- **The corrections:** the three Dolphin corrections weaken the no-controls hump (p 0.001 → 0.069) and barely
  change the controlled one (0.026 → 0.024).

### Dynamics: the size gradient moved toward deployment; the R&D decline is weaker

Each measure is averaged over a 5-year period and regressed on log population averaged over the same period (World
Bank, `input/wb_controls/population_1990_2025.csv`). The six controls are period means, built as in section 4.3,
including the Gini fallbacks. The trend is a pooled country × period regression with period fixed effects,
controls × period and log population × period, with SEs clustered by country. It gives the change per period in
SDs of the outcome per SD of log population (`dynamics_periods.csv`, `dynamics_trend.csv`; controls in
`dynamics_controls.csv`).

**Standardised coefficient on log population, with controls:**

| Period | EPS R&D | IEA R&D | CAPMF R&D | EPS deployment | CAPMF deployment (all) | CAPMF deployment (EPS-40) |
|---|---|---|---|---|---|---|
| 1991–95 | +0.51\*\*\* (40) | +0.82\*\*\* (23) | +0.50 (22) | +0.08 | +0.08 (110) | +0.24 (38) |
| 1996–00 | +0.43\*\* | +0.72\*\*\* (23) | +0.45 (22) | +0.26 | +0.17\* (110) | +0.47\* |
| 2001–05 | +0.20 | +0.56\*\*\* (25) | +0.34\*\* (24) | +0.42\*\*\* | +0.29\*\*\* (110) | +0.59\*\*\* |
| 2006–10 | +0.24 | +0.64\*\*\* (27) | +0.42\* (26) | +0.41\*\*\* | +0.36\*\*\* (110) | +0.76\*\*\* |
| 2011–15 | +0.19 | +0.36\*\* (32) | +0.48\*\* (30) | +0.62\*\*\* | +0.44\*\*\* (109) | +0.88\*\*\* |
| 2016–20 | +0.23 | +0.27 (30) | +0.29 (30) | +0.50\*\*\* | +0.50\*\*\* (107) | +0.63\*\*\* |
| 2021–25 | — | +0.38\*\* (30) | +0.45\*\*\* (30) | — | +0.44\*\*\* (106) | +0.74\*\*\* |
| **Trend per period** | −0.04 (p = 0.38) | **−0.10 (p = 0.06)** | +0.01 (p = 0.87) | **+0.14 (p = 0.001)** | **+0.13 (p < 0.001)** | **+0.17 (p < 0.001)** |

**Countries lost or gained against 2020 controls:**
- **Lost:** none.
- **Gained (CAPMF only):** Azerbaijan, Guyana and Papua New Guinea in some periods, which have Gini values for
  those periods but none in 2010–20.

- **Deployment: the rise is robust.** The gradient grows steadily on both the EPS and CAPMF, and the trend is
  very significant (+0.13 to +0.17 per period).
  - **Excluding the big 3:** CAPMF +0.11 (p < 0.001), EPS +0.12 (p = 0.04).
- **R&D: positive throughout, declining at the 10% level.**
  - **IEA R&D:** +0.82 in 1991–95, +0.56 to +0.72 through 2010, then +0.27 to +0.38. The trend is −0.10 per period
    (p = 0.06), and −0.11 (p = 0.07) without the big 3.
  - **EPS R&D score:** falls from +0.51 in 1991–95 to about +0.2 from 2001. The trend is −0.04 (p = 0.38).
  - **CAPMF R&D score:** no trend (+0.01, p = 0.87; 22–30 countries, none of the big 3).
  - **Compared with 2020 controls:** the IEA trend was −0.13 (p = 0.007). Period controls shrink it somewhat.
- **The total:** EPS non-price is +0.45 to +0.63 in every period, a trend of +0.12 (p = 0.02).
- **Reading:** size increasingly pays off through deployment support. The R&D gradient stays positive and falls
  over time on the IEA spending data (p = 0.06), but not significantly on the EPS score.
- **Caveats:**
  - **No controls, no pattern:** without controls the EPS R&D gradient is ≤ 0 from 1996. Deployment rises only
    on CAPMF (+0.07 → +0.41\*\*\*).
  - **Deployment barely existed in the early 1990s:** the mean EPS deployment score was 0.08 of 6 in 1991–95,
    so the near-zero early gradient is partly mechanical.

### Sensitivity: subsidy scores without renewable certificates (RPS)

**Why.** Tradable renewable certificates under a quota (an RPS) are a standard, not a subsidy: a mandate on
utilities, paid for by ratepayers rather than the budget. The theory predicts a size gradient in support that raises
the reward to innovation, not in mandates or per-unit deployment support. So every OECD score is rerun without them.

**What changes.**
- **The standards in our scores:** certificates are the only standard-type instrument in the subsidy scores (CAPMF
  `LEV3_RECS`, EPS `TRADESCH_RENEW`).
  - **Other EPS standards** (emission limits, the diesel sulphur limit) were never in the scores.
  - **FITs and auctions** are subsidies and stay in.
- **New measures:** each `_nostd` measure drops the certificate part and keeps the other parts' relative weights.
- **Not changed:**
  - **US and Brazil:** imputed for each new measure from its EPS counterpart, as before.
  - **Spending measures:** they contain no standards, so they are not rerun.
  - **Earlier results:** all unchanged. The new rows have role `no_standards` in the CSVs.

| Measure | Main version | Without certificates |
|---|---|---|
| CAPMF non-price broad | mean(certificates, FIT/auctions, 3 financial support) | mean(FIT/auctions, 3 financial support) |
| CAPMF deployment | mean(certificates, FIT/auctions) | FIT/auctions |
| CAPMF non-price, EPS weights | ½ certificates + ¼ RD&D + ¼ FIT/auctions | ½ RD&D + ½ FIT/auctions |
| EPS non-price | ½ trading scheme + ½ technology support | technology support (½ R&D, ¼ solar, ¼ wind support) |
| EPS deployment (dynamics) | ½ trading scheme + ½ solar and wind support | solar and wind support |

**Who uses certificates.**
- **Coverage:** 16 CAPMF countries in 2020–24 (plus the EU aggregate), and 10 of the EPS-40, including the US.
  Many are large: China, India, the US, Mexico, Korea, the UK, Australia. So certificates can carry much of a size
  gradient.
- **Design** (coded by hand from the scheme rules; unverified against primary documents):
  - **Technology-neutral, one certificate per MWh from any eligible renewable (8):** Australia, Canada, Chile,
    Mexico, Norway, Sweden, the Philippines, Poland.
  - **Differentiated by technology (7):** China, India, the US, the UK, Korea, Belgium, Romania. These use bands
    and multipliers, or separate solar and non-hydro sub-targets.
  - **No binding certificate quota found (2):** Iran and Vietnam, though both score 10 in CAPMF.
  - **By population:** neutral schemes are slightly more common, but the differentiated ones cover about 85% of
    the population of certificate users.

**H2, subsidies on log population** (standardised, N):

| Measure | No controls | Controls | Controls, excl. big 3 | Controls, EPS-40 |
|---|---|---|---|---|
| **CAPMF non-price broad** (main) | +0.25\*\*\* (109) | +0.36\*\*\* (96) | +0.28\*\*\* (93) | +0.56\*\*\* (36) |
| … without certificates | +0.19\*\* (109) | +0.28\*\*\* (96) | +0.23\*\*\* (93) | +0.42\* (36) |
| CAPMF deployment | +0.32\*\*\* (130) | +0.43\*\*\* (108) | +0.38\*\*\* (105) | +0.64\*\*\* (40) |
| … without certificates | +0.16 (130) | +0.20\* (108) | +0.24\*\* (105) | +0.42\* (40) |
| CAPMF non-price, EPS weights | +0.39\*\*\* (32) | +0.53\*\*\* (32) | +0.53\*\*\* (31) | +0.47\*\*\* (30) |
| … without certificates | +0.39\*\* (32) | +0.54\*\* (32) | +0.63\*\*\* (31) | +0.60\*\* (30) |
| EPS non-price (2016–20) | +0.08 (40) | +0.56\*\*\* (40) | +0.44\*\* (37) | same |
| … without the trading scheme | −0.11 (40) | +0.25 (40) | +0.28 (37) | same |

The published (non-imputed) CAPMF versions move the same way:

| Published CAPMF measure, controls | With certificates | Without |
|---|---|---|
| Broad | +0.35\*\*\* | +0.28\*\*\* |
| Deployment | +0.45\*\*\* | +0.24\*\* |
| EPS weights | +0.52\*\*\* | +0.59\*\*\* |

**H1, score tilts against the same source's carbon-price score:**

| Tilt | No controls | Controls | Controls, excl. big 3 | Controls, EPS-40 |
|---|---|---|---|---|
| **CAPMF non-price − price** (main) | +0.27\*\* (109) | +0.21\* (96) | +0.14 (93) | +0.39\*\* (36) |
| … without certificates | +0.21\* (109) | +0.13 (96) | +0.10 (93) | +0.30\* (36) |
| CAPMF deployment − price | +0.26\*\*\* (130) | +0.23\*\*\* (108) | +0.20\*\* (105) | +0.40\*\* (40) |
| … without certificates | +0.11 (130) | +0.05 (108) | +0.09 (105) | +0.23 (40) |
| CAPMF non-price, EPS weights − price | +0.52\*\*\* (32) | +0.37\*\* (32) | +0.32 (31) | +0.36\* (30) |
| … without certificates | +0.56\*\*\* (32) | +0.40\*\* (32) | +0.42\*\* (31) | +0.48\* (30) |
| EPS non-price − EPS carbon price | +0.47\*\*\* (40) | +0.43\* (40) | +0.27 (37) | same |
| … without the trading scheme | +0.32 (40) | +0.17 (40) | +0.13 (37) | same |

- **Published CAPMF tilts:** they move the same way (`regressions.csv`).
- **Spending − carbon price tilts:** the strongest H1 evidence. They contain no standards and are unchanged.
- **EPS-40 shares:** they mostly weaken a little. CAPMF with EPS weights stays significant (+0.39\*\*\* →
  +0.43\*).

**Dynamics, pooled trend in the deployment gradient** (controls, per period):

| Measure | Main version | Without certificates |
|---|---|---|
| CAPMF deployment, all | +0.13 (p < 0.001) | +0.07 (p = 0.001) |
| CAPMF deployment, excl. big 3 | +0.11 (p < 0.001) | +0.07 (p = 0.002) |
| CAPMF deployment, EPS-40 | +0.17 (p < 0.001) | +0.11 (p = 0.003) |
| EPS deployment, all | +0.14 (p = 0.001) | +0.03 (p = 0.48) |
| EPS non-price, all | +0.12 (p = 0.02) | −0.01 (p = 0.88) |

- **CAPMF:** without certificates, the deployment gradient still rises, from +0.08 (1991–95) to +0.42\*\*\*
  (2016–20), then falls to +0.23\*\* in 2021–25.
- **EPS:** the solar and wind support gradient is flat and insignificant in every period.

**Reading.**
- **Certificates carry much of the deployment results.** Without them:
  - **H2:** the CAPMF deployment gradient halves (+0.43 → +0.20\*), and EPS non-price loses significance
    (+0.56\*\*\* → +0.25).
  - **H1:** the deployment and EPS tilts lose significance.
  - **Dynamics:** the EPS deployment trend disappears, and the CAPMF trend halves but stays significant.
- **The R&D-weighted measures are robust and get stronger:** CAPMF non-price with EPS weights (½ RD&D) has
  +0.54\*\* in H2 and +0.40\*\* in H1.
- **The broad CAPMF measure,** dominated by financial support for renewables, survives in H2 (+0.28\*\*\*) but
  its tilt does not (+0.13).
- **FIT and auction support still rises with size,** but modestly (+0.20\* with controls, +0.24\*\* without the
  big 3).
- **Fit with the theory:** the per-unit deployment and mandate gradient is much weaker once certificates are
  removed. The innovation-weighted subsidy gradient, and the spending tilts, are untouched.

### R&D workforce: R&D workers scale slightly more than one for one with population

**Question.** Does the number of R&D workers (all fields, not just energy) scale with population, given income? An
elasticity of 1 means a fixed share of the population works in R&D.

**Data and model.**
- **Workers:** UNESCO full-time-equivalent researchers, and R&D technicians, per million people (World Bank
  `SP.POP.SCIE.RD.P6`, `SP.POP.TECH.RD.P6`), times population. Business, government, higher education and
  non-profits.
- **Model:** log workers on log population and log GDP per capita, then adding the five other controls
  (standardised). HC1 SEs. The reported coefficient is the elasticity itself, not standardised.
- **Timing:** the paper's rule. Researchers end in 2024 (2020–24; 2016–20 as a check). Technicians end in 2018
  (2014–18).

| Workers, window | Log pop only | + log GDP per capita | + all controls | + GDP pc, excl. big 3 | + all, excl. big 3 |
|---|---|---|---|---|---|
| **Researchers, 2020–24** (main) | 0.89 (103) | **1.15** [1.07, 1.22] (103) | 1.13 [1.04, 1.22] (82) | 1.17 [1.08, 1.25] (100) | 1.17 [1.08, 1.27] (79) |
| Researchers, 2016–20 | 0.79 (106) | 1.08 [1.00, 1.17] (106) | 1.11 [1.02, 1.21] (89) | 1.09 [0.98, 1.19] (103) | 1.14 [1.02, 1.25] (86) |
| Technicians, 2014–18 | 0.88 (93) | 1.15 [1.03, 1.27] (93) | 1.14 [1.03, 1.25] (76) | 1.14 [1.02, 1.27] (92) | 1.14 [1.02, 1.26] (75) |

Elasticity of R&D workers with respect to population, [95% CI], (N).

- **Given income, the elasticity is about 1.1–1.15.**
  - **Main window:** above 1 at 1% (p < 0.001 with GDP per capita, p = 0.007 with all controls).
  - **2016–20, GDP per capita only:** 1.08 is not significantly above 1 (p = 0.06; p = 0.11 without the big 3).
  - **Elsewhere:** above 1 at 5% in every other cell with GDP per capita.
  - **A 10× larger country at the same income has about 14× the R&D workers.**
- **Without the income control it is below 1** (0.79–0.89), because large countries tend to be poorer.
- **Income matters about one for one too:** the GDP-per-capita elasticity is 1.05 (0.82 with all controls).
- **Not driven by the big 3:** the elasticity is slightly higher without them.
- **Reading:** a fixed share of the population in R&D is a close approximation. The small excess points the way a
  market-size mechanism would: larger countries put a slightly larger share of their workforce into R&D.
- **Caveats:**
  - **Coverage leans toward middle- and high-income countries.**
  - **Full-time equivalents depend on national survey practice.**
  - **Macao** is a World Bank economy outside the other samples; it is included here.

---

## Changes from earlier numbers in the repo

- **Timing:** one rule throughout. Each outcome is averaged over the 5 years to its latest data year, with controls
  over the same 5 years (see "Windows"). The EPS scores are 2016–20 means with 2016–20 controls; the OECD
  effective rate uses 2019–23 controls.
- **R&D spending:** the two spending sources are IEA and CPL. The EPS R&D score is no longer used (it is a 0–6
  binning of the same IEA budgets), nor the EPS deployment score in the cross-section (the dynamics still use
  both). The R&D index is now z(IEA) and z(CPL), and the composite adds the tracker, all 2020–24. Previously the index and composite used the EPS R&D score.
- **H1:** the tilt is the main measure, like for like only: spending against dollar prices, and each source's
  scores against its own carbon-price score. Shares are robustness only, on the EPS-40.
- **Patents:** dropped from the paper results, including the dynamics.
- **Spending tracker:** every program as of Sept 2024, % of 2023 GDP.
- **IEA R&D:** the IEA file now includes Lithuania. That pulled the old 2015–20 coefficient down to +0.30; over
  2020–24 it is +0.40\*\*.
- **Fossil fuel assets:** 1995, the first year of the CWON data. The outline says 1990.
- **Dynamics:** patents dropped. Size and every control are now period means, not 2020 values, with Gini filled
  from the nearest later year where nothing earlier exists, and land area filled from each country's own mean. The
  deployment rise holds; the IEA R&D decline is weaker (−0.10, p = 0.06, against −0.13, p = 0.007).

## Files (`paper_results/csv/`)

| File | Contents |
|---|---|
| `data_country.csv` | One row per country and window (2016–20, 2019–23, 2020–24): population, controls (with the source of each Gini), every measure, shares and tilts |
| `data_measures.csv` | One row per measure: definition, source, window, units, main or robustness, coverage, countries |
| `data_controls.csv` | Countries each control drops from each measure's sample, and which ones |
| `imputed_us_bra.csv` | Imputed CAPMF scores for the US and Brazil, per window, with the fit of each map |
| `measure_correlations.csv` | Spearman and Pearson correlations among the subsidy measures and among the tax measures |
| `regressions.csv` | Every cross-section regression. Columns: hypothesis × measure × window × sample × spec; role (`main`, `robustness`, `no_standards` for the scores without certificates, `margin`); linear standardised coefficient, SE, p, N; squared term; hump test p; peak and its 95% CI; slope t at the smallest and largest country |
| `h1_ratio.csv`, `h2_subsidies.csv`, `h3_taxes.csv` | The rows of `regressions.csv` for each hypothesis |
| `controls_leave_one_out.csv` | Main-spec coefficient against the same model without each non-GDP control (and without the V-Dem pair) |
| `dynamics_periods.csv` | Period-by-period gradients (EPS, CAPMF, IEA R&D; with and without controls; all, excl. big 3, EPS-40) |
| `dynamics_trend.csv` | Pooled trend in each gradient |
| `rd_workforce.csv` | Elasticity of R&D researchers and technicians with respect to population: by window, sample (all, excl. big 3) and spec (population only, + log GDP per capita, + all controls); CI, p for b = 0 and b = 1 |
| `dynamics_controls.csv` | Size and controls by country and period, with the source of each Gini |
