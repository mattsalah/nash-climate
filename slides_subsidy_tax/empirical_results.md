# Empirical results: population, taxes and subsidies

Evidence for points 3–5 of the slide outline, plus the bonus. The model has constant per capita damages, so
damages scale with population, and the size variable throughout is **log population (2020)**.

## Conventions

- **Taxes $T_i$:** Dolphin & Merkle effective carbon price (US\$/tCO$_2$e; taxes and ETS, including
  subnational schemes), 2020 unless noted. The OECD EPS carbon price score (0–6) is used as a check.
- **Subsidies $s_i$:** OECD EPS non-price score (0–6), 2020, plus its R&D piece (`RD_SUB`) and deployment piece
  (renewable trading schemes plus solar and wind feed-in). Also public low-carbon energy RD&D as % of GDP,
  2015–20 mean, from the Climate Policy Lab (CPL) or the IEA, and the climate change mitigation (CCM) share of
  patent families filed in 2+ offices, 2015–19 (OECD).
- **Controls:** GDP per capita, Gini, corruption, democracy, fossil assets per capita, population density.
  Fossil assets and land area enter per person so the controls don't themselves scale with size.
- **Estimation:** coefficients are standardised (SDs of outcome per SD of log population) unless noted.
  Standard errors are HC1. Stars: \*\*\* p<0.01, \*\* p<0.05, \* p<0.1.
- **Hump test:** a quadratic in log population, with the Lind & Mehlum (2010) U-test. An inverted U needs the
  slope to be positive at the sample minimum and negative at the maximum; p is the larger of the two
  one-sided p-values. The peak is $\exp(-b_1/2b_2)$, in millions of people.
- **Samples:** "EPS" is the 40 OECD + BRIICS countries in the EPS. "World" is every Dolphin jurisdiction
  with population data. "Excl. big 3" drops the US, China and India.

## 3. Taxes are hump-shaped in population — mostly supported

### Carbon price levels

Quadratic in log population, no controls unless noted.

| Sample | Price | N | Squared term | Hump test p | Peak (m) | 95% CI | Countries above peak |
|---|---|---|---|---|---|---|---|
| World, all | CO₂ 2020 | 195 | −0.25\*\*\* | 0.006 | 6.0 | 2.6–13.9 | 110 |
| World, all | GHG 2020 | 195 | −0.18\*\*\* | 0.008 | 6.4 | 2.6–15.8 | 109 |
| World, all | CO₂ 2024 | 195 | −0.54\*\*\* | 0.002 | 4.3 | 2.1–8.8 | 126 |
| World, price > 0 | CO₂ 2020 | 45 | −1.08\*\* | 0.051 | 4.4 | 1.5–12.6 | 36 |
| World, price > 0 | GHG 2020 | 45 | −0.79\*\* | 0.045 | 4.6 | 1.7–12.7 | 36 |
| World, price > 0 | CO₂ 2024 | 45 | −1.35\* | 0.286 | 1.2 | — | 42 |
| OECD+BRIICS, all | CO₂ 2020 | 44 | −0.93\*\* | 0.099 | 3.5 | 0.6–19.1 | 38 |
| OECD+BRIICS, price > 0 | CO₂ 2020 | 36 | −1.34\*\* | 0.038 | 5.7 | 2.0–16.3 | 25 |
| OECD+BRIICS, price > 0 | GHG 2020 | 36 | −1.01\*\* | 0.026 | 6.3 | 2.4–16.3 | 24 |
| World, all, **with controls** | GHG 2020 | 132 | −0.34\*\* | 0.032 | 24.5 | — | 46 |

The squared term is in price units (US\$) per log point squared. The 95% CIs on the peak are the ones written by
`plot_carbon_price_population.py`. The with-controls row (and everything below that uses the world sample)
is from `regress_population_hump.py`: the 168 Dolphin countries with own damages, 132 with every control.

### Fixed cost: population predicts whether a country prices carbon, not how much

The model with a fixed cost of taxing predicts that size raises the chance of a positive price. Among
countries that do price, the interior hump should remain.

| Margin (world, GHG 2020) | Controls | N | Linear slope | Squared term p | Hump test p | Peak (m) |
|---|---|---|---|---|---|---|
| 1[price > 0], linear probability | none | 168 | +0.11 (p=0.13) | 0.87 | 0.58 | — |
| 1[price > 0], linear probability | controls | 132 | +0.20\*\*\* | 0.94 | 0.77 | — |
| 1[price > 0], probit, marginal effect per log point | controls | 132 | +0.059\*\*\* | 0.71 | — | — |
| log price, price > 0 | none | 43 | −0.48\*\*\* | <0.001 | 0.041 | 2.6 |
| log price, price > 0 | controls | 42 | −0.20 (p=0.23) | 0.009 | 0.014 | 6.6 |

- **Whether to price:** the chance rises steadily with population, with no curvature.
- **How much:** among countries that price, log price is hump-shaped. With controls, 28 of 42 countries lie
  above the peak, so a linear fit comes out negative. That is the model's "either sign" result.
- **Two margins:** the Cragg double hurdle rejects a single-process Tobit with population as the size measure
  (likelihood-ratio p = 0.0003; 0.013 excl. big 3; `output/regressions/dolphin_hurdle_lr_tests.csv`).

### Weaknesses

- **Microstates:** the rising side of the all-country hump is mostly microstates (largely small island
  states) with no carbon price. Among mid-sized and large countries, the price only falls with size
  (README section 14).
- **High pricers:** dropping the six countries at the peak (Nordics, Switzerland, Iceland) weakens the 2020
  all-country hump (hump test p = 0.07 for CO₂, 0.11 for GHG). In 2024, among countries that price, the
  hump disappears without them (p ≈ 0.86).
- **EPS score:** the EPS carbon price score has no hump. It falls with population without controls
  (−0.53\*\*\*) and is flat with them (−0.03). Hump test p = 0.71 raw and 0.40 with controls. The hump shows
  up in actual prices, not in the 0–6 score.
- **Dolphin price in the EPS sample:** the hump is there but weaker (hump test p = 0.14 raw, 0.08 with
  controls; 0.010 and 0.026 excl. big 3).

## 4. Subsidies rise steadily with population — supported with controls

EPS sample. "Linear" is the standardised coefficient on log population. The squared term and hump test
come from adding log population squared.

| Measure | N | Linear, raw | Linear, controls | Squared term p (controls) | Hump test p (controls) |
|---|---|---|---|---|---|
| EPS non-price score | 40 | +0.13 | +0.57\*\*\* | 0.89 | 0.82 |
| — R&D score (`RD_SUB`) | 40 | −0.20 | +0.41\*\* | 0.14 | 0.34 |
| — deployment score | 40 | +0.24 | +0.43\*\* | 0.72 | 0.85 |
| log low-carbon RD&D, % GDP (CPL) | 33 | −0.04 | +0.29 (p=0.16) | 0.49 | 0.89 |
| log low-carbon RD&D, % GDP (IEA) | 29 | −0.05 | +0.48\*\*\* | — | — |
| CCM patent share | 40 | −0.02 | +0.32\*\* | 0.82 | 0.85 |

Excluding the big 3, with controls: non-price +0.49\*\*, R&D score +0.47\*\*, deployment +0.35, CPL RD&D
+0.23, patent share +0.29\*\*. None has a hump (hump test p ≥ 0.68).

The patent tilt toward mitigation builds over time. With controls: 2000–04 −0.03, 2005–09 +0.05,
2010–14 +0.28, 2015–19 +0.32\*\*.

### Weaknesses

- **Controls are doing the work.** The subsidy slope is flat without controls (+0.13, p = 0.41). Small rich
  countries subsidise heavily. Adding one control at a time:

  | Control added alone | Coefficient on log population |
  |---|---|
  | GDP per capita | +0.45\*\*\* |
  | Corruption | +0.44\*\* |
  | Democracy | +0.33\* |
  | Gini | +0.30\* |
  | Fossil assets per capita | +0.15 |
  | Population density | +0.08 |

  The talk needs a line on why income belongs in the regression.
- **Hints of a hump without controls:** the patent share has an inverted U without controls (squared term
  p = 0.019, hump test p = 0.028), which goes away with controls. Excluding the big 3, the raw non-price
  score hints at one too (hump test p = 0.11).
- **R&D spending is weak:** the CPL RD&D level is positive but not significant with controls.

## 5. Larger countries have a higher ratio of subsidies to taxes — strongly supported

Standardised coefficient on log population. Tilts are differences of z-scores within the sample.

| Ratio | N | Raw | Controls | Raw, excl. big 3 | Controls, excl. big 3 |
|---|---|---|---|---|---|
| EPS share: non-price ÷ (non-price + EPS price) | 39 | +0.53\*\*\* | +0.41\*\* | +0.44\*\*\* | +0.43\*\* |
| z(EPS non-price) − z(EPS price) | 40 | +0.51\*\*\* | +0.47\*\* | +0.39\*\* | +0.36 |
| z(EPS non-price) − z(Dolphin price) | 40 | +0.42\*\*\* | +0.43\*\* | +0.27\* | +0.33 |
| z(EPS non-price) − z(log(1 + Dolphin price)) | 40 | +0.54\*\*\* | +0.56\*\*\* | +0.40\*\*\* | +0.46\*\* |
| rank(EPS non-price) − rank(Dolphin price), z-scored | 40 | +0.49\*\*\* | +0.48\*\* | +0.33\* | +0.38 |
| z(log RD&D, CPL) − z(EPS price) | 33 | +0.52\*\*\* | +0.47\*\* | +0.35\*\* | +0.30 |
| z(log RD&D, IEA) − z(EPS price) | 29 | +0.40\*\* | +0.46\*\* | — | — |
| z(CCM patent share) − z(EPS price) | 40 | +0.40\*\*\* | +0.28\* | +0.40\*\*\* | +0.19 |

- **No control is doing the work:** unlike the subsidy level, the EPS share is positive and significant
  with no controls and with each control added on its own (+0.43\*\*\* to +0.63\*\*\*;
  `output/regressions/population_hump_one_control.csv`).
- **Rank correlation:** the Spearman correlation of the EPS share with population is 0.54 (p < 0.001).
- **Other controls:** the EPS share stays positive when each extra control is added on its own to the base
  controls: EU member +0.44\*\*\*, ETS member +0.39\*\*, trade openness +0.59\*\*\*
  (`output/regressions/pred1_controls.csv`).
- **No curvature:** no ratio has a significant squared term (smallest p = 0.19).
- **Which side drives it:** with controls, the tilt comes from the subsidy side. Subsidies rise with
  population (+0.57\*\*\*) while the EPS tax score is flat (−0.03). This fits the model, where taxes are
  flat-to-humped and subsidies keep rising.

## Bonus: the population gradient moved from R&D to deployment — supported with controls

EPS scores are averaged over each 5-year period. The table gives the standardised coefficient on log
population (2020), with controls; GDP per capita is the period mean. N = 40 per period
(`output/regressions/pred1_periods.csv`).

| Period | R&D score | Deployment score | All non-price | EPS carbon price |
|---|---|---|---|---|
| 1991–95 | +0.59\*\*\* | +0.06 | +0.56\*\*\* | +0.09 |
| 1996–00 | +0.45\*\* | +0.18 | +0.48\*\*\* | +0.02 |
| 2001–05 | +0.24 | +0.33 | +0.43\* | −0.02 |
| 2006–10 | +0.20 | +0.33\*\* | +0.48\*\* | −0.11 |
| 2011–15 | +0.19 | +0.56\*\*\* | +0.57\*\*\* | +0.01 |
| 2016–20 | +0.22 | +0.44\*\* | +0.51\*\*\* | +0.03 |

- **Pooled trend:** from a country × period regression with period fixed effects, controls × period and
  SEs clustered by country. The deployment gradient rises by +0.12 score points per period (p = 0.005). The
  R&D gradient falls by −0.09 per period (p = 0.27).
- **Excluding the big 3:** the pattern is the same. R&D goes from +0.62\*\*\* to +0.23; deployment goes from
  +0.13 to +0.49\*\*\* (2011–15) and +0.37 (2016–20). Deployment trend +0.10\* (p = 0.06).
- **Stable total:** the overall subsidy gradient stays positive throughout. Only its composition changes.

### Weaknesses

- **No pattern without controls.** The R&D gradient is negative throughout (−0.00 to −0.33\*), and
  deployment is flat to slightly positive (+0.22 by 2016–20, p = 0.15).
- **Deployment barely existed early on.** The average deployment score was 0.08 of 6 in 1991–95, so its
  near-zero early gradient is partly mechanical.
- **R&D spending doesn't show the early peak.** The CPL spending data start in 2001; log RD&D on population
  is +0.45\* in 1996–2000 (N = 24, IEA members only) and insignificant afterwards.

## Open issues

1. Subsidies only rise with population once GDP per capita (or corruption) is controlled for.
2. The tax hump rests partly on the Nordics and Switzerland, and the EPS carbon price score doesn't show it.
3. The model's hump is in levels of damages, which scale with market size. All tests here use a quadratic
   in *log* population. A quadratic in population levels, or a spline, is still to do.

## Sources and code

| Result | Code | Output |
|---|---|---|
| Tax hump, world and OECD+BRIICS | `plot_carbon_price_population.py` | `output/regressions/carbon_price_population.csv` |
| Hurdle likelihood-ratio tests | `regress_dolphin_hurdle.py` | `output/regressions/dolphin_hurdle_lr_tests.csv` |
| Subsidy levels, R&D/deployment split, IEA RD&D | `regress_subsidy_tax_split.py` | `output/regressions/subsidy_tax_split.csv` |
| CPL RD&D, patents | `regress_subsidy_tax_innovation.py` | `output/regressions/subsidy_tax_innovation.csv` |
| Subsidy share with extra controls | `regress_pred1_controls.py` | `output/regressions/pred1_controls.csv` |
| Periods (bonus) | `regress_pred1_periods.py` | `output/regressions/pred1_periods.csv` |
| Entry vs. how much; subsidy hump tests; ratio tilts; one control at a time | `regress_population_hump.py` | `output/regressions/population_hump.csv`, `population_hump_probit.csv`, `population_hump_one_control.csv` |

