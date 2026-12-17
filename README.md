# nash-climate

Do countries' climate policies look like a non-cooperative (Nash) equilibrium, where each country abates only up to its own country-level social cost of carbon (CSCC), or like the cooperative optimum at the global SCC?

The pipeline compares predicted abatement under both benchmarks with the abatement that countries' policies actually delivered. Predicted abatement comes from RICE50x marginal abatement cost (MAC) curves combined with Ricke et al. (2018) CSCCs, plus the RICE50x results of Gazzotti et al. (2021). Delivered abatement is the counterfactual emissions avoided by policy density and stringency since 2015. Observed carbon prices and the OECD Environmental Policy Stringency index are also used.

# Key findings

1. **Predicted Nash abatement vs delivered abatement:** policy-density-implied abatement rises with predicted Nash abatement in the full sample (CSCC and RICE, most specs). The relationship is fragile without the US, China and India. Stringency-implied abatement is flat, and turns negative without those three.
2. **CSCC vs carbon prices:** carbon prices *fall* with own CSCC on all three measures (OECD, Dolphin, EPS carbon pricing score), mostly in ranks (Spearman ρ ≈ −0.4 to −0.6 in specs 1, 3 and 4). Controlling for GDP per capita weakens it but the rank relationship survives (partial ρ ≈ −0.3 to −0.46). It is mostly a contrast between Europe (low CSCCs, high prices) and the rest of the world: within Europe and outside Europe, the relationship is close to zero once GDP per capita is controlled.
3. **Implied carbon prices:** the abatement policies delivered implies carbon prices of $0–31/t in 2020 ($0–57/t in 2022). That is far below the global SCC ($135–781/t), so no country is near the cooperative benchmark. Implied prices are unrelated to actual carbon prices and show no consistent link with own CSCC.
4. **Country size:** larger countries have *more* policies but not *more stringent* ones. Population predicts policy counts strongly but not stringency. Explicit carbon pricing on the OECD EPS is lower in large countries, which are also the ones with the most predicted Nash abatement. Non-price support (renewable trading schemes, solar/wind support) goes the other way and is higher in large countries, so the two cancel in the EPS climate score. Instrument by instrument (section 6c), the flat headline EPS hides 0.2–0.4 SD movements in opposite directions, but only with the US, China and India in the sample; without them almost every instrument is lower in larger and higher-CSCC countries.
5. **Robustness:** controlling for lobbying (LobbyMap) or treating the EU as one cooperative player doesn't change these conclusions. The lobbying measure mostly proxies economy size, and the EU bloc's predicted Nash abatement is about zero.

6. **Green technology support:** green spending doesn't rise with own CSCC in specs 1, 3 or 4 on any measure (World Bank program counts, OECD EPS R&D scores, IEA public energy RD&D, IEA clean-energy spending commitments). Larger economies spend more in total, which spec 2, a near-proxy for GDP, picks up. Relative to GDP, spending *falls* with own CSCC in specs 1, 3 and 4 (ρ ≈ −0.3 to −0.6), mostly because richer countries spend more and have lower CSCCs; controlling for GDP per capita leaves rank correlations of about −0.3 to −0.4. Splitting the EPS climate score shows the one place support does rise with own CSCC: off-budget deployment support (renewable trading schemes, solar and wind support), +0.2 to +0.4 SD in all four specs, while carbon prices fall. In the full sample this split survives 2015–2020 and 2010–2020 averages, extra controls (EU membership, CO2 per capita, abatement cost), the Chiani et al. national SCCs and 444 of all 486 Ricke et al. configurations. The exceptions are damage functions that concentrate damages in poor countries (section 6b). Without the US, China and India it survives only for size-driven damages measures (population, BHM long-run, Chiani) with controls, so it is better read as a large-economy effect than a damages effect.

7. **Kitchen sink:** with a size measure (own CSCC or population, one at a time, since population is largely a proxy for own CSCC), corruption, democracy, inequality, 1995 fossil-fuel assets, land area and GDP per capita included, income is the strongest predictor of carbon pricing and policy stringency. Inequality lowers carbon prices, robustly. Democracy predicts *whether* a country prices carbon, and corruption predicts how high the OECD rate is. Own CSCC is negative only because of the US, China and India, population predicts EPS stringency (through non-price support) but not carbon prices, and 1995 fossil-fuel assets have no effect (the one exception is Norway). Controlling for EPS stringency on local air pollution, where a country keeps all the benefits, leaves the negative CSCC coefficients on carbon prices in place and weakens the inequality effect. The stringency of national ambient air quality standards (WHO database) predicts none of the outcomes and changes nothing. Whether a country prices carbon at all and how high are different processes: a Tobit model is rejected against a double hurdle, and democracy is the only robust predictor of pricing at all.

8. **Timing of adoption:** own CSCC doesn't speed up the first adoption of a carbon price. Income is by far the strongest predictor of when a country adopts (hazard ratio 3–13 per SD), democracies adopt earlier (hazard ratio about 3–6), and more populous countries adopt earlier (hazard ratio 1.4–1.9, significant in all but one model).

Overall, observed policy sits well below the cooperative benchmark and doesn't track own CSCC the way a Nash model predicts. The cross-country variation that does exist is mostly about income and size. Large countries favour renewables support over carbon prices.

# Setup

1. Clone the [RICE50xmodel](https://github.com/witch-team/RICE50xmodel/tree/main) into `input/`.
2. Install [GAMS](https://www.gams.com/download/).
3. Configure the environment:
   ```
   source setup.sh
   ```
4. Download the source data:

| Data | Source | Location |
|---|---|---|
| RICE50x `data_ed58` | [RICE50x v2.6.0 release](https://github.com/witch-team/RICE50xmodel/releases/tag/v2.6.0) | `input/RICE50xmodel/data_ed58/` |
| Gazzotti et al. (2021) results | [NC2021_results_dataset.zip](https://github.com/witch-team/RICE50xmodel/releases/download/v1.0.0/NC2021_results_dataset.zip) | `input/NC2021_results_dataset/` |
| Annual CO2 emissions | [Our World in Data](https://ourworldindata.org/explorers/co2) (CO2, territorial, all fossil emissions, per country) | `input/annual-co2-emissions/` |
| Policy intensity replication package | [Nature Communications](https://www.nature.com/articles/s41467-026-68577-z#Sec9) | `input/policy_intensity/` |
| Structural breaks replication package | [PMC11717907](https://pmc.ncbi.nlm.nih.gov/articles/PMC11717907) | `input/structural_breaks/` |
| Stechemesser et al. (2024) policy-matched breaks | [Zenodo 12773811](https://zenodo.org/records/12773811) (`Policy_out.RDS`, `break_detection_regression_input.RDS`; downloaded automatically, read with `pip install rdata`) | `input/stechemesser/` |
| Country-level SCC (Ricke et al. 2018) | [Nature Climate Change, MOESM](https://www.nature.com/articles/s41558-018-0282-y#MOESM1) | `input/country_scc/` |
| National SCC (Chiani et al. 2026) | [World Scientific](https://www.worldscientific.com/doi/10.1142/S2010007826400026), Tables B.1 (global) and C.1 (national), copied by hand; dollar year not yet checked | `input/country_scc/chiani_et_al_2026_{global,national}.csv` |
| OECD effective carbon rates | [OECD data explorer](https://data-explorer.oecd.org/vis?lc=en&fs[0]=Topic%2C1%7CTaxation%23TAX%23%7CTax%20and%20environment%23TAX_ENV%23&pg=0&fc=Topic&bp=true&snb=7&df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_NECR%40DF_NECRS&df[ag]=OECD.CTP.TPS&dq=._T._T.ECRATE%2BNETECR..EUR_TCO2E.MEANW.Q.A&to[TIME_PERIOD]=false&pd=2020%2C&vw=tb) | `input/carbon_pricing/carbon_pricing_oecd.csv` |
| Dolphin & Merkle (2024) carbon prices | [ecp_CO2.csv](https://github.com/g-dolphin/ECP/blob/main/_output/_dataset/v2025.0/ecp/ipcc/ecp_economy/ecp_CO2.csv) | `input/carbon_pricing/carbon_pricing_dolphin.csv` |
| World Bank Green Subsidies Database | [World Bank, Subsidies and Trade](https://www.worldbank.org/en/brief/2024/06/04/subsidies-and-trade) ([xlsx](https://documents1.worldbank.org/curated/en/099644006032423503/IDU1b117b6921f0b1ae4c1dd6fbd4c89d9.xlsx)) | `input/green_subsidies/wb_green_subsidies.xlsx` |
| IEA Energy Technology RD&D Budgets | [IEA data explorer](https://www.iea.org/data-and-statistics/data-tools/energy-technology-rdd-budgets-data-explorer) API; `python fetch_iea_rdd.py` (the zipped database needs an IEA login, the API doesn't) | `input/iea_rdd/` |
| IEA Government Energy Spending Tracker | [IEA policy database](https://www.iea.org/data-and-statistics/data-tools/government-energy-spending-tracker-policy-database) (archived Jan 2025), raw file [policies.json](https://iea.blob.core.windows.net/scripts/tsr-tracker/data/policies.json) (snapshot of 26 Sep 2024) | `input/iea_spending_tracker/policies.json` |
| Fossil fuel rents | WDI bulk CSVs (World Bank "Download CSV") for oil [`NY.GDP.PETR.RT.ZS`](https://data.worldbank.org/indicator/NY.GDP.PETR.RT.ZS), natural gas [`NY.GDP.NGAS.RT.ZS`](https://data.worldbank.org/indicator/NY.GDP.NGAS.RT.ZS) and coal [`NY.GDP.COAL.RT.ZS`](https://data.worldbank.org/indicator/NY.GDP.COAL.RT.ZS) rents, see below | `input/fossil_rents/API_NY.GDP.{PETR,NGAS,COAL}.RT.ZS_DS2_*.csv` |
| Fossil fuel subsoil assets | World Bank Data360 [Changing Wealth of Nations](https://data360.worldbank.org/en/dataset/WB_CWON) dataset, full CSV download (uses `WB_CWON_SAOI`, `WB_CWON_SAGA`, `WB_CWON_SACO`), see below | `input/fossil_rents/WB_CWON.csv` |
| Gini, land area, GDP per capita (constant), trade (% of GDP), corruption, democracy | Downloaded by `python fetch_kitchen_sink_inputs.py`: WB API (`SI.POV.GINI`, [`AG.LND.TOTL.K2`](https://data.worldbank.org/indicator/AG.LND.TOTL.K2), `NY.GDP.PCAP.KD`, [`NE.TRD.GNFS.ZS`](https://data.worldbank.org/indicator/NE.TRD.GNFS.ZS)) and the V-Dem political corruption (`v2x_corr`) and electoral democracy (`v2x_polyarchy`) indices via Our World in Data ([corruption](https://ourworldindata.org/grapher/political-corruption-index), [democracy](https://ourworldindata.org/grapher/electoral-democracy-index)) | `input/kitchen_sink/wb_indicators.csv`, `input/kitchen_sink/vdem_corruption.csv`, `input/kitchen_sink/vdem_democracy.csv` |
| GHG embodied in exports, exports (US$) | Downloaded by `python fetch_export_carbon.py`: OECD [Greenhouse Gas Footprints 2025](https://www.oecd.org/en/data/datasets/greenhouse-gas-footprint-indicators.html), emissions embodied in bilateral trade (SDMX `OECD.STI.PIE`, `DSD_ICIO_GHG_TRADE_2025`; exports of all products to the world, t CO2e, 76 countries, 1995–2022), and WB `NE.EXP.GNFS.CD` | `input/export_carbon/` |
| World Bank WDI population and GDP per capita | `WB_WDI_SP_POP_TOTL`, `WB_WDI_NY_GDP_PCAP_CD` | `input/wb_controls/pop_gdp_2015_2025.csv` |
| OECD Environmental Policy Stringency (EPS) | [OECD data explorer](https://data-explorer.oecd.org/vis?lc=en&df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_EPS%40DF_EPS&df[ag]=OECD.ECO.MAD&dq=.A..&pd=,&to[TIME_PERIOD]=false&vw=tb), see below | `input/policy_stringency/oecd_eps.csv` |
| OECD Climate Actions and Policies Measurement Framework (CAPMF) | [OECD data explorer](https://data-explorer.oecd.org/vis?lc=en&df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_CAPMF%40DF_CAPMF&df[ag]=OECD.ENV.EPI): 0–10 stringency scores for carbon taxes, ETS, fossil fuel excise taxes and subsidies (by sector), feed-in tariffs, auctions, renewable certificates, financial support for renewables and RD&D, 1990–2025; every US and Brazil value is suppressed. Its feed-in tariff score replaces the raw OECD mean feed-in tariff dataset (USD/kWh, [methodology note ENV/EPOC/WPCID(2018)15](https://one.oecd.org/document/ENV/EPOC/WPCID(2018)15/en/pdf)), which has been withdrawn. See below | `input/capmf/capmf_instruments.csv` |
| WHO Air Quality Standards (3rd edition, Jan 2026) | [WHO Air Quality Standards database](https://www.who.int/tools/air-quality-standards), microdata via the request form on that page; one cross-section | `input/local_air/aqs_clean_v2.3_webpage.csv` |
| LobbyMap scores and headquarters | [LobbyMap](https://lobbymap.org/LobbyMapScores), downloaded by `python fetch_lobbymap.py` (~40 min) | `input/lobbymap/lobbymap_scores.csv` |

The EPS file covers all countries, years and instruments, downloaded through the SDMX API:
```
curl -L -o input/policy_stringency/oecd_eps.csv "https://sdmx.oecd.org/public/rest/data/OECD.ECO.MAD,DSD_EPS@DF_EPS,/.A..?dimensionAtObservation=AllDimensions&format=csvfilewithlabels"
```

The CAPMF instruments, through the same API:
```
mkdir -p input/capmf
curl -L -o input/capmf/capmf_instruments.csv "https://sdmx.oecd.org/public/rest/data/OECD.ENV.EPI,DSD_CAPMF@DF_CAPMF,/.A.POL_STRINGENCY.LEV3_CARBONTAX_E+LEV3_CARBONTAX_I+LEV3_CARBONTAX_B+LEV3_CARBONTAX_T+LEV3_CARBONTAX_W+LEV3_CARBONTAX_A+LEV3_ETS_E+LEV3_ETS_I+LEV3_ETS_B+LEV3_ETS_T+LEV3_ETS_W+LEV3_ETS_A+LEV3_EXCISETAX_E+LEV3_EXCISETAX_I+LEV3_EXCISETAX_B+LEV3_EXCISETAX_T+LEV3_FFS_E+LEV3_FFS_I+LEV3_FFS_B+LEV3_FFS_T+LEV3_FIT+LEV3_AUCTION+LEV3_RECS+LEV3_FSR_E+LEV3_FSR_B+LEV3_FSR_T+LEV3_FIN_MECH_I+LEV3_FIN_MECH_B+LEV3_CCUS_I+LEV3_RDD+LEV1_SEC.?dimensionAtObservation=AllDimensions&format=csvfilewithlabels"
```

**Fossil fuel rents.** Each indicator page's "Download → CSV" gives a zip, also available from the API. Unzip all three into `input/fossil_rents/`, either flat or each in its own folder (`regress_kitchen_sink.py` finds `API_<indicator>_DS2_*.csv` anywhere under it):
```
mkdir -p input/fossil_rents
for code in NY.GDP.PETR.RT.ZS NY.GDP.NGAS.RT.ZS NY.GDP.COAL.RT.ZS; do
  curl -L -o "input/fossil_rents/$code.zip" "https://api.worldbank.org/v2/en/indicator/$code?downloadformat=csv"
  unzip -o "input/fossil_rents/$code.zip" -d "input/fossil_rents/" && rm "input/fossil_rents/$code.zip"
done
```

**Fossil fuel subsoil assets.** On the [WB_CWON dataset page](https://data360.worldbank.org/en/dataset/WB_CWON), download the full dataset as CSV and save it as `input/fossil_rents/WB_CWON.csv` (~200 MB). The script uses the oil, natural gas and coal subsoil components (`WB_CWON_SAOI`, `WB_CWON_SAGA`, `WB_CWON_SACO`) of nonrenewable natural capital, aggregation total, in real chained 2019 US$.

**Gini, land area, constant GDP per capita, trade (% of GDP), corruption and democracy** are downloaded by `python fetch_kitchen_sink_inputs.py` into `input/kitchen_sink/`. It needs no manual steps.

**Country-name mappings** (`input/*_to_iso3.json`, `input/lobbymap/lobbymap_country_to_iso3.json`) are part of the repo. Everything else under `input/` is gitignored, so download it as above.

# Pipeline

First run `gams extract_macc.gms`, `python generate_eps_stringency.py` (the do-file merges its EPS panel) and `policy_intensity_counterfactuals.do` (Stata). Then `execute.sh` runs everything else:

| Step | Script | Output |
|---|---|---|
| CSCC dataset | `generate_cscc_vs_cntfc.py` | `output/data/mitigation_cscc_v_cntfc_2020.csv` |
| Implied carbon prices | `generate_implied_carbon_price.py` | `output/data/implied_carbon_price_{2020,2022}.csv`, `output/regressions/implied_price_correlations.csv` |
| EPS stringency | `generate_eps_stringency.py` | `output/data/eps_stringency_2020.csv`, `output/data/eps_stringency_{2015_2020,2010_2020}_mean.csv` |
| Structural break abatement (unattributed) | `generate_structural_break_abatement.py` | `output/data/structural_break_abatement.csv` |
| Policy-matched break abatement | `generate_policy_break_abatement.py` | `output/data/policy_break_abatement.csv` |
| Green subsidy counts | `generate_green_subsidies.py` | `output/data/green_subsidies.csv` |
| Green spending (EPS, IEA RD&D, IEA spending tracker) | `generate_green_spending.py` | `output/data/green_spending.csv` |
| LobbyMap country scores | `generate_lobbymap_country_scores.py` | `output/data/lobbymap_country_scores.csv` |
| RICE dataset | `generate_rice_vs_cntfc.py` | `output/data/mitigation_rice_v_cntfc_2022.csv` |
| Ambient air quality standards stringency | `generate_local_air_standards.py` | `output/data/local_air_standards.csv` |
| MAC/MAB charts | `plot_MAC_MAB.py <country> <spec>` | `output/charts/mac_mab_*.png` |
| Predicted vs policy charts | `plot_pred_vs_policy.py <year> --dataset cscc\|rice --spec N` | `output/charts/{cscc,rice}_*plot_*.png` |
| Main regressions | `report_regression_coeffs.py` | `output/regressions/_regression_coefficients_table.csv` |
| Population regressions | `regress_population.py` | `output/regressions/population_regressions.csv` |
| EPS regressions | `regress_eps_stringency.py` | `output/regressions/eps_stringency_regressions.csv` |
| Carbon price vs CSCC by region | `regress_carbon_price_cscc.py` | `output/regressions/carbon_price_cscc_regressions.csv` |
| Green subsidy regressions | `regress_green_subsidies.py` | `output/regressions/green_subsidies_regressions.csv` |
| Green spending regressions | `regress_green_spending.py` | `output/regressions/green_spending_regressions.csv` |
| Kitchen sink regressions | `regress_kitchen_sink.py` | `output/regressions/kitchen_sink_regressions.csv`, `output/data/kitchen_sink_inputs.csv` |
| EPS carbon price vs non-price support | `regress_eps_price_split.py` | `output/regressions/eps_price_split_regressions.csv` |
| Price / non-price sensitivity | `regress_eps_price_split_sensitivity.py` | `output/regressions/eps_price_split_sensitivity.csv` |
| Size gradient by 5-year period | `regress_eps_period_gradient.py` | `output/regressions/eps_period_gradient.csv` |
| Subsidy vs tax slides, part 3 evidence (size and subsidy share; tax and subsidy damage gradients, with Dolphin prices for taxes; holding market size constant; learning extension as backup frames). Run after `regress_pred1_periods.py` and `fetch_patents.py` | `slides_subsidy_tax/make_slides.py` | `slides_subsidy_tax/figures/*.pdf`, `slides_subsidy_tax/empirics.tex`, `slides_subsidy_tax/empirics_backup.tex` (beamer frames to `\input`; need `booktabs` and the deck's `\deriv` macro) |
| Prediction 1 by subsidy type (R&D vs deployment) | `regress_subsidy_tax_split.py` | `output/regressions/subsidy_tax_split.csv` |
| Prediction 1 with EU, trade openness and export carbon controls | `regress_pred1_controls.py` | `output/regressions/pred1_controls.csv` |
| Population hump tests: taxes, subsidies, subsidy / tax ratios, entry vs. how much (section 15). Run after `fetch_cpl_rdd.py` and `fetch_patents.py` | `regress_population_hump.py` | `output/regressions/population_hump.csv`, `output/regressions/population_hump_probit.csv`, `output/regressions/population_hump_one_control.csv` |
| Subsidy spending vs population: R&D (OECD EPS, IEA, CPL), feed-in tariffs (CAPMF), IEA spending tracker and R&D + tracker composites; R&D sample comparison (section 15). Run after `generate_green_spending.py` and `fetch_cpl_rdd.py` | `regress_subsidy_population.py` | `output/regressions/subsidy_population.csv`, `output/regressions/subsidy_population_rd_samples.csv`, `output/regressions/subsidy_population_rd_sample_summary.csv` |
| Price / non-price split on CAPMF instruments, compared with the EPS (section 15a, robustness) | `regress_capmf_price_split.py` | `output/data/capmf_price_split.csv`, `output/regressions/capmf_price_split.csv`, `output/regressions/capmf_eps_correlations.csv`, `output/regressions/capmf_us_bra_imputed.csv` |
| Total vs per capita damages (section 13) | `regress_damages_total_vs_pc.py` | `output/regressions/damages_total_vs_pc.csv`, `output/regressions/damages_total_vs_pc_diagnostics.csv` |
| Carbon price vs population, hump test (section 14) | `plot_carbon_price_population.py` | `output/regressions/carbon_price_population.csv`, `slides_subsidy_tax/figures/carbon_price_population.{pdf,png}`, `slides_subsidy_tax/figures/carbon_price_population_table.tex` |
| Subsidies vs population, net of the same controls (slide figure) | `plot_subsidy_population.py` | `slides_subsidy_tax/figures/subsidy_gradient.{pdf,png}` |
| EPS pillars and instruments | `regress_eps_subindex.py` | `output/regressions/eps_subindex_regressions.csv`, `output/regressions/eps_subindex_decomposition.csv` |
| Price / non-price clusters | `generate_eps_clusters.py` | `output/data/eps_clusters.csv`, `output/data/eps_cluster_centroids.csv`, `output/regressions/eps_cluster_diagnostics.csv` |
| Tobit vs double hurdle (Dolphin price) | `regress_dolphin_hurdle.py` | `output/regressions/dolphin_hurdle_regressions.csv`, `output/regressions/dolphin_hurdle_lr_tests.csv` |
| Country-year policy panel | `generate_policy_panel.py` | `output/data/policy_panel.csv` |
| Carbon price adoption hazard | `regress_carbon_price_adoption.py` | `output/regressions/carbon_price_adoption_hazard.csv` |

**Paper results (sections 4–5):** `paper_results/` was a self-contained replication package. **It has moved to its own repo, `taxes-support-size`, and the copy here is frozen as of commit `bd11205` (17 December 2026).** It is kept for reference only and won't get further updates, so make changes in the new repo. `paper_results/fetch_data.py` downloads its inputs into `paper_results/input/` (`paper_results/data_inputs.md` lists every input, including the two snapshots shipped with the package: Dolphin & Merkle prices and the OECD effective carbon rates); `paper_results/run_results.py` builds every measure and runs all the H1–H3 and dynamics analysis → `paper_results/csv/*.csv`, summarised in `paper_results/RESULTS.md`. It doesn't read the repo's top-level `input/`.

Countries are keyed by lowercase ISO3 codes in an `n` column throughout. `n = 'eu'` is an EU aggregate row where one is built.

## MAC curves

`gams extract_macc.gms` extracts the RICE50x MAC curves without running the full model. It writes `macc_extract.gdx`, which has everything the model uses including SSP scaling, and `output/data/macc_ed_early.csv` with the raw coefficients for 2015, 2020 and 2025.

Each region's marginal abatement cost curve is

    MAC(μ) = a·μ + d·μ⁴

where μ is the abatement rate (0 = none, 1 = full) and MAC is in $/tCO2. Total abatement cost is the integral:

    ABATECOST(μ) = emi_bau · (a·μ²/2 + d·μ⁵/5)

| Column | Description |
|---|---|
| `sector` | Always `Total_CO2`, the economy-wide aggregate in the RICE50x cost equation. |
| `Dim2` | Coefficient: `a` is the linear term (c1), `d` the quartic term (c4). |
| `t` | Period: `1` = 2015, `2` = 2020, `3` = 2025. |
| `n` | Region in the RICE50x `ed58` mapping (e.g. `usa`, `chn`, `deu`). Some are aggregates (e.g. `rsam` = Rest of South America, `noap` = Non-OECD Asia Pacific). |
| `Val` | Coefficient in $/tCO2. 0 means no Enerdata coverage and should be treated as missing. Coverage is denser for Europe, sparser for African, South-East Asian and Latin American aggregates. |

| sector | Dim2 | t | n | Val |
|---|---|---|---|---|
| Total_CO2 | a | 1 | arg | 564.82 |
| Total_CO2 | d | 1 | arg | 5480.24 |
| Total_CO2 | a | 2 | usa | 812.70 |
| Total_CO2 | d | 2 | usa | 9633.49 |

- These are the **raw** Enerdata coefficients before SSP scaling, appropriate for backward-looking comparisons of observed abatement with 2015–2025 predictions.
- The coefficients are identical across the three periods.
- `d` is larger than `a` for every region (medians ~8,000 vs ~570). Because μ⁴ is tiny at low abatement, the linear term still dominates below μ ≈ (a/d)^(1/3) ≈ 0.4. The dispersion of `a` across countries is what matters at observed abatement levels. `Rscript plot_macc.R` plots it by year.

## Policy intensity counterfactuals

`policy_intensity_counterfactuals.do` (Stata) uses the policy intensity replication package. It estimates the emissions avoided by each country's policy density and stringency relative to holding policy at 2015 (also 2000, and zero) levels, through 2022. The output is `output/data/country_year_counterfactual_CO2.csv`.

`pct_diff_2015` (density) and `pct_diff_2015_strng` (stringency) are avoided emissions as a % of *actual* emissions, with confidence bounds. In the datasets below these are renamed `policy_den_cntfc` and `policy_strng_cntfc`.

A third model swaps the stringency index for the OECD EPS climate score, split into explicit carbon prices (`eps_carbon_price`: CO2 tax, CO2 ETS) and non-price support (`eps_nonprice`: renewable trading schemes, low-carbon R&D, solar and wind support). Both are 0–6 scores, entered jointly with the same controls and fixed effects. The EPS panel comes from `generate_eps_stringency.py` (`output/data/eps_stringency_panel.csv`). It covers 40 of the 43 countries (not Colombia, Latvia or Lithuania) and ends in 2020, so the model is estimated on 2000–2020 (N = 800). Columns are suffixed `_eps` (both parts, CI from the full covariance matrix), `_eps_price` and `_eps_nonprice` (one part moves, the other is held at baseline). The parts don't sum to the total because the effects multiply in levels.

## CSCC dataset

`generate_cscc_vs_cntfc.py` builds the main 2020 country dataset. It merges:
- four Ricke et al. CSCC specs (own and global, median and 66% range)
- the 2020 MAC curves
- the policy counterfactuals
- OECD (2021, effective carbon rate `ECRATE`) and Dolphin (2020) carbon prices
- World Bank population and GDP per capita

For each spec it solves MAC(μ) = SCC for the Nash (`noncoop_optimal_mu_specN`, own CSCC) and cooperative (`coop_optimal_mu_specN`, global SCC) abatement rates, and flags whether realized abatement falls in the Nash or cooperative range (with Monte Carlo draws).

| Spec | Run | Global SCC ($/t) |
|---|---|---|
| 1 | BHM short run, SSP2, RCP6.0, PRTP 2% | 418 |
| 2 | BHM long run, SSP2, RCP6.0, PRTP 2% | 781 |
| 3 | BHM rich/poor short run, SSP1, RCP4.5, PRTP 2% | 135 |
| 4 | BHM short run, SSP2, RCP6.0, fixed 3% discounting | 406 |

**EU aggregate row (`n = 'eu'`):** treats the EU as a single player, built from the EU27 members that have a counterfactual and MAC curves.
- **SCC:** the sum of member SCCs.
- **Abatement:** members abate until their own MAC reaches the common price; bloc μ is the BAU-weighted mean.
- **Realized abatement:** total avoided over total emissions.
- **Not filled in:** policy counts, stringency levels and carbon prices.

## RICE dataset

`generate_rice_vs_cntfc.py` takes the Gazzotti et al. (2021) `CBA_regional_data.csv`. It keeps the 2022 CBA results for `noncoop-pop` and `coop-pop` and pivots them to one row per region. Each column is the mitigation rate for one baseline (SSP1–5) × impact function (BHM-LR, BHM-LRdiff, BHM-SR, BHM-SRdiff, DJO, KAHN) × PRTP (0.001, 0.015, 0.03) combination. It then merges the 2022 policy counterfactuals, structural breaks and World Bank controls into `output/data/mitigation_rice_v_cntfc_2022.csv`. The regressions use specs 1–4 = `ssp2_BHM-SR_0.015`, `ssp2_BHM-LR_0.001`, `ssp1_BHM-SRdiff_0.03`, `ssp2_DJO_0.015`.

## Main regressions

`report_regression_coeffs.py` regresses each policy outcome on predicted Nash abatement for both datasets and all four specs, with HC1 standard errors. The outcomes are the density and stringency counterfactuals, the policy count and stringency index (levels and changes since 2015), and carbon prices on CSCC.

- **Control sets:** none, `gdppc`, `log_gdppc`, `lobby_pressure`, `log_gdppc + lobby_pressure`.
- **Samples:** `full`, `no_us_chn_ind`, `no_eu`, and `eu_bloc` (EU members replaced by the `eu` row).
- Set `MAKE_PLOTS = True` to also save partial-regression plots.

## Charts and web app

- **`plot_pred_vs_policy.py`:** scatter plots of predicted abatement against the policy counterfactuals, with error bars, fit lines and R².
- **`plot_MAC_MAB.py`:** draws one country's MAC curve against its marginal benefit (own and global SCC), marking realized abatement.
- **`plot_rice_predictions.py`:** bar charts of cooperative vs non-cooperative RICE abatement.

`webapp/` serves the MAC/MAB chart interactively. You pick a country, year, spec and abatement measure, and it shows where realized abatement sits relative to the Nash and cooperative optima, with an over/under-abatement verdict. It needs only the standard library; see `webapp/README.md`.

```
python webapp/server.py          # reads output/data/, serves http://127.0.0.1:8000/
python webapp/server.py --demo   # synthetic sample data, no pipeline needed
```

## Running BAU

```
gams run_rice50x.gms --policy=bau
```

# Alternative analyses

Robustness checks and alternative approaches to the Nash vs cooperative comparison.

## 1. Lobbying intensity (LobbyMap)

Does controlling for corporate climate lobbying change the cross-country regressions?

- **Data:** `fetch_lobbymap.py` scrapes the [LobbyMap scores](https://lobbymap.org/LobbyMapScores) league table (1,042 companies, 369 industry associations) and each organization's headquarters into `input/lobbymap/lobbymap_scores.csv`. The organization score (0–100, higher = more Paris-aligned) is the grade; letter bands are 5-point bins of it (F < 25, E- 25–30, …, A+ ≥ 95).
- **Country scores:** `generate_lobbymap_country_scores.py` assumes each organization lobbies only where it is headquartered (`input/lobbymap/lobbymap_country_to_iso3.json`). It computes the engagement-weighted score Σ(engagement × score) / Σ engagement per country.
  - Brussels-based European associations (BusinessEurope, Cefic, ACEA, …) go to the `eu` row, not Belgium. The `eu` row also includes every organization headquartered in an EU27 member.
  - Global associations (IIF, Ipieca, World Steel, …) are dropped, as are organizations with no score or engagement intensity.
- **Regressions:** `lobby_pressure` = weighted score × total engagement is added as a control in `report_regression_coeffs.py`. Countries without rated organizations drop out (CSCC n = 36, RICE n = 32).
- **Findings:**
  - The CSCC Nash-abatement slope on `policy_den_cntfc` survives in specs 1, 3 and 4.
  - The slopes on policy counts and on the RICE outcomes roughly halve and lose significance.
  - `lobby_pressure` is mostly a size proxy (correlation 0.68 with log GDP) and is insignificant once log GDP is controlled. Split into its parts, only total engagement matters, never the pro-climate score.
  - The product also mixes direction with volume: the US lobbies heavily against climate policy yet has the second-highest value.

## 2. EU as a single cooperative player

The `eu_bloc` sample in `report_regression_coeffs.py` replaces the EU27 members with the `eu` aggregate row.

- **Findings:** slopes are within ~0.01 of the `no_eu` sample. Most members have a negative own CSCC, so the summed EU SCC is negative in specs 1, 3 and 4 and the EU's predicted Nash abatement is 0. The bloc is a single point at the bottom of the x-axis.
- **Not covered:**
  - The `eu` row has no policy counts, stringency levels or carbon prices; those `eu_bloc` rows are left empty with a note.
  - The RICE outputs have no EU aggregate. A proper RICE version needs a RICE50x run with an EU coalition.

## 3. Population only

`regress_population.py` regresses observed 2020 policy density (`pol_dens_cum`), stringency (`strng_wght_ind`) and the Dolphin effective carbon price (all GHG) on population as a % of world population, with HC1 SEs.

| Outcome | Slope per 1pp of world pop | n | Without US/China/India |
|---|---|---|---|
| Policy density | +6.9 policies\*\*\* (R² 0.26) | 43 | +14.1, p = 0.06 |
| Policy stringency | ≈ 0 (p = 0.94) | 41 | −0.11, p = 0.07 |
| Dolphin carbon price | −$0.30/t\*\*\* (R² 0.004) | 168 | −1.32, p = 0.06 |

Larger countries have more climate policies but not more stringent ones or higher carbon prices, so policy density partly measures economy size.

## 4. Implied carbon price

This reverses the methodology. Instead of asking how much a country should abate at its SCC, it takes the abatement its policies actually delivered and asks what carbon price would justify it.

- **Method** (`generate_implied_carbon_price.py`):
  - Abatement is the density-, stringency- and EPS-split-implied counterfactual (combined, price-only and non-price-only), including CI bounds. The EPS split has no 2022 values. It is converted from % of actual emissions to a share of BAU: μ = pct / (100 + pct).
  - Implied price = MAC(μ) = a·μ + d·μ⁴.
  - The EU price is the common price at which its 22 members' abatement, each read off its own MAC curve, adds up to the EU's actual abatement.
  - Each price is compared with own CSCC (the Nash benchmark), the global SCC (the cooperative benchmark) and the 2020 Dolphin carbon price.
- **Findings, 2020:**
  - Implied prices are $0–31/t: median $7.6 (density) and $11.6 (stringency); EU about $15 on both.
  - No country comes close to the global SCC.
  - Below own CSCC (density, spec 1): Brazil, China, Colombia, Indonesia, India, the US and South Africa.
  - Most other countries look "above Nash" only because 26–28 of 43 have a negative own CSCC in specs 1, 3 and 4. Spec 2 (all CSCCs positive) is the real test: 12 of 43 fall below Nash.
  - Implied prices are uncorrelated with actual Dolphin carbon prices (r = −0.02 density, 0.24 stringency). Norway, Sweden and Finland price carbon at $58–66/t but have implied prices of $6–26.
- **Correlations** (Pearson r, Spearman ρ in brackets):

| Implied price from | vs | 2020 | 2022 |
|---|---|---|---|
| Density | pop share | 0.39\*\* [0.46\*\*\*] | 0.28\* [0.45\*\*\*] |
| Density | pop share, no US/China/India | 0.19 [0.38\*\*] | 0.13 [0.35\*\*] |
| Stringency | pop share | −0.02 [−0.05] | −0.06 [−0.31\*] |
| Density | own CSCC, spec 2 | 0.23 [0.58\*\*\*] | 0.57\*\*\* [0.59\*\*\*] |
| Density | own CSCC, specs 1, 3, 4 | 0.24–0.32 [≈ 0.05] | 0.25–0.36 [≈ 0.07] |
| Stringency | own CSCC, any spec | ≈ 0 | negative, n.s. |

The positive population link with density-implied prices comes from China and India, though the rank correlation stays positive without them. Holding population share fixed, no own-CSCC effect is consistent across both years and both policy measures.

- **Sensitivity (2022):** the policy counterfactuals end in 2022 and the 2025 MAC coefficients are identical to 2020, so 2022 abatement is the latest available.
  - Implied prices rise: median $7.6 → $16.2 (density) and $11.6 → $15.0 (stringency); EU $15 → $23 and $15 → $20.
  - Rankings are stable (0.85 and 0.78 correlation with 2020). The biggest movers are the US (+$46) and the UK (+$26).
  - Still no country is above the global SCC, and fewer are below their own CSCC (density, spec 1: 7 → 4).
- **Caveat:** the abatement is incremental since 2015 but is read off a MAC curve starting at zero abatement, so 2015 policy is treated as the baseline. This is the same convention as the main comparison. Implied prices for total policy would be higher.

## 5. CSCC vs carbon prices, by region

`regress_carbon_price_cscc.py` regresses three carbon pricing measures on own CSCC (all four specs), with and without a GDP per capita control, with HC1 SEs. It runs on all countries, within Europe (EU27 + UK, Switzerland, Norway, Iceland) and outside Europe → `output/regressions/carbon_price_cscc_regressions.csv`. It also reports the matching partial correlations, Pearson and on ranks (partial Spearman).

| Measure | What it covers | n (all / Europe / non-Europe) |
|---|---|---|
| OECD effective carbon rate | €/tCO2e, 2021; carbon taxes, ETS **and fuel excise** | 72 / 27 / 45 |
| Dolphin & Merkle | $/tCO2e, 2020; explicit carbon pricing only | 168 / 30 / 138 |
| EPS `eps_carbon_price` | 0–6 score, 2020; CO2 tax and CO2 ETS | 40 / 24 / 16 |

The measures agree with each other mostly through the Europe vs rest-of-world gap. Correlations with `eps_carbon_price` are 0.72 for OECD and 0.85 for Dolphin overall. Within Europe and outside Europe, OECD falls to about 0.3 (it tracks fuel taxes), while Dolphin stays at 0.80–0.88.

Partial Spearman ρ with own CSCC, controlling for GDP per capita (no-control value in brackets):

| Region | Measure | Spec 1 | Spec 2 | Spec 3 | Spec 4 |
|---|---|---|---|---|---|
| All | OECD | −0.32\*\*\* [−0.53\*\*\*] | −0.36\*\*\* [−0.04] | −0.31\*\*\* [−0.54\*\*\*] | −0.28\*\* [−0.56\*\*\*] |
| | Dolphin | −0.41\*\*\* [−0.44\*\*\*] | +0.15\* [+0.41\*\*\*] | −0.37\*\*\* [−0.45\*\*\*] | −0.28\*\*\* [−0.45\*\*\*] |
| | EPS | −0.46\*\*\* [−0.57\*\*\*] | −0.38\*\* [−0.45\*\*\*] | −0.42\*\*\* [−0.52\*\*\*] | −0.46\*\*\* [−0.57\*\*\*] |
| Europe | OECD | −0.03 [−0.24] | +0.18 [+0.23] | −0.01 [−0.23] | +0.02 [−0.20] |
| | Dolphin | −0.26 [−0.39\*\*] | +0.23 [+0.30] | −0.30 [−0.41\*\*] | −0.31 [−0.41\*\*] |
| | EPS | −0.07 [−0.19] | −0.03 [−0.04] | −0.07 [−0.18] | −0.13 [−0.23] |
| Non-Europe | OECD | −0.18 [−0.15] | −0.26\* [−0.02] | −0.20 [−0.20] | −0.19 [−0.25] |
| | Dolphin | −0.06 [−0.01] | +0.29\*\*\* [+0.39\*\*\*] | −0.04 [−0.02] | +0.05 [+0.00] |
| | EPS | −0.27 [−0.33] | −0.05 [−0.03] | −0.29 [−0.35] | −0.19 [−0.30] |

- **All countries:** the negative relationship survives the GDP per capita control on every measure. On ranks it's −0.28 to −0.46 in specs 1, 3 and 4. The OECD Pearson slopes in specs 1, 3 and 4 lose significance with the control, but spec 2 strengthens (−0.38\*\*\*, as the OECD rate and spec-2 CSCC are both high in rich countries).
- **Within Europe:** nothing survives the control. Europe's spec-1 CSCCs span only −5 to +3.4 $/t. The one remaining signal is Dolphin spec 4 in Pearson terms (partial r = −0.50\*\*\*), driven by the Nordics' negative CSCCs and $58–66/t carbon taxes.
- **Outside Europe:** essentially zero in specs 1, 3 and 4. Spec 2 splits: Dolphin is positive in ranks (+0.29\*\*\*, many poor countries with low CSCC and no price) while OECD is negative (−0.26\*). The US, China and India, with high CSCCs and little carbon pricing, pull it negative.
- **Overall:** the negative full-sample result is mostly a between-region contrast that GDP per capita doesn't fully absorb. No region or measure shows the positive own-CSCC → carbon price link a Nash model predicts.

## 6. OECD EPS climate policy stringency

`generate_eps_stringency.py` turns the OECD EPS index (40 countries, 1990–2020, instruments scored 0–6) into a 2020 cross-country stringency measure. The output has one column per spec plus the 13 instrument scores.

The headline EPS is the equal-weighted mean of three pillars:

| Pillar | Instruments (weight within pillar) |
|---|---|
| Market-based | CO2 tax, NOx tax, SOx tax, diesel tax, CO2 trading scheme, renewable energy trading scheme (1/6 each) |
| Non-market (standards) | NOx, SOx and PM emission limits, sulphur content of diesel (1/4 each) |
| Technology support | low-carbon R&D (1/2), solar support, wind support (1/4 each) |

Each spec drops instruments but keeps this structure: pillars stay equally weighted, the remaining instruments keep their relative weights within a pillar, and a pillar with nothing left drops out. Rebuilding `eps` reproduces the official index exactly.

| Spec | Drops | What's left |
|---|---|---|
| `eps` | nothing | headline EPS |
| `eps_no_air` | NOx/SOx taxes, all emission limits (the whole non-market pillar) | market-based + technology support |
| `eps_climate` | also the diesel tax (a fuel excise, not a carbon price) | CO2 tax, CO2 ETS, renewable trading, solar/wind support, low-carbon R&D |
| `eps_carbon_price` | also renewable trading and technology support | CO2 tax and CO2 ETS only |
| `eps_nonprice` | the complement of `eps_carbon_price` within `eps_climate`: drops the CO2 tax and CO2 ETS instead | renewable trading, low-carbon R&D, solar/wind support |
| `eps_local_air` | the complement of `eps_no_air`: drops everything except the local air pollution instruments | NOx/SOx taxes, NOx/SOx/PM emission limits, diesel sulphur limit |

In 2020, `eps_no_air` and `eps_climate` are nearly identical (correlation 0.99) and correlate ~0.9 with the headline EPS. `eps_carbon_price` correlates only 0.57–0.68 with the others: the US, China, India, Australia and Brazil score 0–0.5, while Ireland and Iceland (3.5) and the Nordics and Switzerland (4.5) score highest. The two halves of `eps_climate` barely move together: `eps_carbon_price` and `eps_nonprice` correlate 0.17.

`regress_eps_stringency.py` regresses each spec, one regressor at a time, on Nash abatement (`noncoop_optimal_mu_spec2`), cooperative abatement (`coop_optimal_mu_spec2`) and population share, with HC1 SEs.

| EPS spec | Nash μ (spec 2) | Coop μ (spec 2) | Pop share (pp of world) |
|---|---|---|---|
| `eps` | +0.000 (p = 0.99) | −0.041 (p = 0.21) | −0.011 (p = 0.54) |
| `eps_no_air` | −0.028 (p = 0.16) | −0.034 (p = 0.27) | −0.042\*\* |
| `eps_climate` | −0.016 (p = 0.45) | −0.023 (p = 0.47) | −0.028 (p = 0.18) |
| `eps_carbon_price` | −0.106\*\*\* (R² 0.10) | −0.037 (p = 0.28) | −0.125\*\*\* (R² 0.12) |
| `eps_nonprice` | +0.061\* (p = 0.09) | −0.008 (p = 0.83) | +0.043 (p = 0.42) |

n = 40. Without the US, China and India (n = 37):
- Every population-share slope on the first four specs is negative and significant (−0.41 to −0.88). On `eps_nonprice` it is −0.24 (p = 0.20).
- The Nash slope on `eps_carbon_price` steepens to −0.71\*\*\*. On `eps_nonprice` it is ≈ 0 (p = 0.92).

No spec rises significantly with Nash or cooperative abatement. Explicit carbon pricing is lower where predicted Nash abatement is higher. Non-price support rises slightly (p < 0.1), but only with the US, China and India included. Those are mostly the large countries (Nash μ correlates 0.62 with population), so the two effects can't be separated with 40 countries.

### 6a. Carbon prices vs non-price support

`eps_climate` mixes two kinds of instrument that respond to country characteristics in opposite directions. `regress_eps_price_split.py` regresses each half, and each non-price instrument, on own CSCC (specs 1–4) or population share, one at a time, under three control sets: none, GDP per capita, and the six kitchen-sink controls of section 10 (corruption, democracy, Gini, 1995 fossil assets, land area, GDP per capita). HC1 SEs. Outcome and regressors are standardised within each sample → `output/regressions/eps_price_split_regressions.csv`.

The non-price instruments are renewable trading schemes (`TRADESCH_RENEW`, green certificates and portfolio standards), low-carbon public R&D (`RD_SUB`, scored by size relative to GDP; the EPS R&D score of section 9) and solar and wind support (`FIT_SOLAR`, `FIT_WIND`, averaged here as `eps_fit`).

**Standardised coefficients, full sample (n = 40):**

| Outcome | Controls | Spec 1 | Spec 2 | Spec 3 | Spec 4 | Pop share |
|---|---|---|---|---|---|---|
| EPS climate | none | −0.10 | −0.02 | −0.06 | −0.00 | −0.10 |
| | kitchen sink | +0.11\*\* | +0.14 | +0.10\*\* | +0.12\*\* | +0.21\*\* |
| Carbon price part | none | −0.37\*\*\* | −0.27\*\* | −0.31\*\*\* | −0.25 | −0.34\*\*\* |
| | GDP per capita | −0.26\*\* | −0.28\*\*\* | −0.19\* | −0.15 | −0.20\*\* |
| | kitchen sink | −0.15\*\*\* | −0.14\* | −0.15\*\*\* | −0.14\*\*\* | −0.07 |
| Non-price part | none | +0.22\*\* | +0.24\*\*\* | +0.22\*\*\* | +0.21\* | +0.13 |
| | GDP per capita | +0.32\*\*\* | +0.23\*\*\* | +0.33\*\*\* | +0.30\*\*\* | +0.28 |
| | kitchen sink | +0.35\*\*\* | +0.30\*\* | +0.35\*\*\* | +0.34\*\*\* | +0.35\* |
| Renewable trading | kitchen sink | +0.38\*\*\* | +0.25\* | +0.39\*\*\* | +0.35\*\*\* | +0.28 |
| Low-carbon R&D | none | −0.24\*\* | −0.02 | −0.24\*\*\* | −0.22 | −0.29\*\*\* |
| | kitchen sink | −0.05 | +0.09 | −0.07 | −0.04 | +0.06 |
| Solar/wind support | kitchen sink | +0.15\*\*\* | +0.16\* | +0.14\*\*\* | +0.18\*\*\* | +0.24\*\*\* |

**Without the US, China and India (n = 37):**

| Outcome | Controls | Spec 1 | Spec 2 | Spec 3 | Spec 4 | Pop share |
|---|---|---|---|---|---|---|
| Carbon price part | none | −0.35\*\* | −0.34\*\* | −0.32\*\* | −0.05 | −0.49\*\*\* |
| | kitchen sink | −0.20 | −0.05 | −0.20 | −0.40\* | −0.15 |
| Non-price part | none | −0.20 | +0.05 | −0.21 | +0.03 | −0.14 |
| | GDP per capita | −0.09 | +0.16 | −0.11 | +0.04 | +0.07 |
| | kitchen sink | +0.12 | +0.34\* | +0.06 | +0.50\* | +0.45\*\* |
| Low-carbon R&D | kitchen sink | −0.23 | +0.44\*\*\* | −0.32\* | −0.37\* | +0.27 |
| Solar/wind support | kitchen sink | +0.01 | +0.30\*\* | +0.02 | +0.29 | +0.51\*\*\* |

**Findings:**
- **Carbon prices fall with size and own CSCC; non-price support rises.** In the full sample the price part is negative for every size or damages measure and control set (20 of 30 significant across both samples), and the non-price part is positive in all 15 full-sample regressions (13 significant). The two cancel in `eps_climate`, which is why it is flat without controls and turns positive only once the controls absorb part of the price side (section 10).
- **The non-price effect is deployment support, not R&D.** Renewable trading schemes and solar/wind support carry it. Low-carbon R&D, the EPS measure in section 9, is negative without controls and ≈ 0 with them. Deployment support is largely financed by electricity consumers rather than budgets, so this doesn't conflict with section 9's finding that public green spending relative to GDP doesn't rise with own CSCC.
- **Without the US, China and India, the damages effect goes.** Without controls, every non-price coefficient is ≈ 0 or negative. With the kitchen-sink controls it is positive only for the size-like measures: spec 2 (+0.34, p < 0.1; rank correlation 0.93 with log GDP), spec 4 (+0.50, p < 0.1) and population share (+0.45, p < 0.05). Specs 1 and 3 are ≈ 0. So the positive non-price association is driven by the three largest countries or by size, not by own damages.
- **Carbon prices never rise with size or own CSCC** in any spec, sample or control set.

**Caveats:** 40 mostly OECD countries; up to 8 parameters on 37 observations with the kitchen-sink controls; EPS scores are ordinal 0–6 policy-design scores, not spending or effective prices.

### 6b. Sensitivity of the price / non-price split

`regress_eps_price_split_sensitivity.py` reruns section 6a four ways → `output/regressions/eps_price_split_sensitivity.csv` (one row per regression, with a summary printed to the console). Everything is standardised with HC1 SEs, and every test also runs without the US, China and India. "Main finding" below means carbon price part < 0 and non-price part > 0.

**A. EPS averaged over 2015–2020 and 2010–2020.** The EPS ends in 2020. `generate_eps_stringency.py` also writes the mean of each year's scores over each window → `output/data/eps_stringency_{2015_2020,2010_2020}_mean.csv` (all 40 countries, every year). Against the 2020 scores, the price and non-price parts correlate 0.96–0.98 for the 2015–2020 means and 0.94–0.95 for the 2010–2020 means. Own CSCC specs 1–4 and population share, three control sets as in 6a:

| Outcome | Controls | Average | Spec 1 | Spec 2 | Spec 3 | Spec 4 | Pop share |
|---|---|---|---|---|---|---|---|
| Carbon price part | none | 2015–2020 | −0.32\*\*\* | −0.22\*\* | −0.27\*\*\* | −0.22 | −0.30\*\*\* |
| | | 2010–2020 | −0.31\*\*\* | −0.22\*\* | −0.26\*\*\* | −0.22 | −0.30\*\*\* |
| | kitchen sink | 2015–2020 | −0.13\*\*\* | −0.13 | −0.13\*\*\* | −0.11\*\* | −0.03 |
| | | 2010–2020 | −0.12\*\* | −0.15\* | −0.12\*\*\* | −0.10\* | −0.05 |
| Non-price part | none | 2015–2020 | +0.16 | +0.21\*\*\* | +0.16\*\* | +0.17 | +0.07 |
| | | 2010–2020 | +0.09 | +0.19\*\* | +0.09 | +0.10 | −0.01 |
| | kitchen sink | 2015–2020 | +0.31\*\*\* | +0.30\*\* | +0.30\*\*\* | +0.30\*\*\* | +0.32\* |
| | | 2010–2020 | +0.27\*\*\* | +0.31\*\*\* | +0.26\*\*\* | +0.27\*\*\* | +0.27\* |

- **2015–2020:** the main finding holds in all 15 full-sample regressions per outcome (11 of 15 significant for each part).
- **2010–2020:** the price part is negative in all 15 (11 significant). The non-price part is positive in 14 of 15 (10 significant). The exception is population share without controls (−0.01). Without controls the non-price coefficients are smaller than for 2020 (+0.09 to +0.19), consistent with large countries adding non-price support over the decade. With GDP per capita or kitchen-sink controls they are close to the 2020 values (+0.15 to +0.31).
- **Without the US, China and India:** as in 6a, the price part stays negative in all 15 regressions for 2010–2020 (significant in 6, mostly without controls) and in 14 of 15 for 2015–2020 (spec 2 with kitchen-sink controls is +0.02). The non-price part is significantly positive only with the kitchen-sink controls, and only for spec 2 and population share (+0.34 to +0.41). For specs 1 and 3 it is ≈ 0 (−0.05 to +0.10).

**B. Further controls.** On top of the six kitchen-sink controls, one at a time and then all together: EU membership in 2020 (EU27; the UK left in January 2020), log territorial CO2 per capita in 2020 (OWID), and the RICE50x MAC curve slope *a* (abatement cost). n = 40 (37 without the US, China and India); with all three, 10 parameters.

| Outcome | Added to kitchen sink | Spec 1 | Spec 2 | Spec 3 | Spec 4 | Pop share |
|---|---|---|---|---|---|---|
| Carbon price part | EU member | −0.14\*\* | −0.14\* | −0.13\*\* | −0.12\* | −0.04 |
| | log CO2 per capita | −0.35\*\*\* | −0.18\*\* | −0.36\*\*\* | −0.32\*\*\* | −0.34\*\* |
| | MAC slope | −0.16\*\*\* | −0.16\* | −0.15\*\*\* | −0.14\*\*\* | −0.08 |
| | all three | −0.33\*\*\* | −0.16\* | −0.34\*\*\* | −0.30\*\*\* | −0.32\*\* |
| Non-price part | EU member | +0.34\*\*\* | +0.30\*\* | +0.34\*\*\* | +0.33\*\*\* | +0.33 |
| | log CO2 per capita | +0.34\*\*\* | +0.28\*\* | +0.35\*\*\* | +0.33\*\* | +0.32 |
| | MAC slope | +0.35\*\*\* | +0.30\*\* | +0.35\*\*\* | +0.35\*\*\* | +0.35\* |
| | all three | +0.33\*\* | +0.29\*\* | +0.33\*\* | +0.32\*\* | +0.30 |

The main finding holds in all 20 full-sample regressions per outcome. Controlling for CO2 per capita roughly doubles the negative price coefficient (to −0.18 to −0.36): high-emitting countries price carbon less, and they also have higher CSCCs and populations. Without the US, China and India, the price part stays negative in 19 of 20 (significant in 9, mostly with CO2 per capita in; spec 2 with all three is +0.02), and the non-price part is positive in all 20 but significant only for spec 2, spec 4 and population share (+0.33 to +0.50 where significant); for specs 1 and 3 it is +0.02 to +0.12.

**B2. Trade openness.** Leakage runs through trade, so openness could drive both halves: open economies lose more to leakage from carbon prices, and subsidies don't raise their producers' costs. On top of the six kitchen-sink controls (not in "all three" above): real openness, trade in US$ as a % of PPP GDP (World Bank, mean 2015–2019; section 10), and its log as a robustness check. n = 40 (37).

| Outcome | Added to kitchen sink | Spec 1 | Spec 2 | Spec 3 | Spec 4 | Pop share |
|---|---|---|---|---|---|---|
| Carbon price part | none (main) | −0.15\*\*\* | −0.14\* | −0.15\*\*\* | −0.14\*\*\* | −0.07 |
| | real openness | −0.19\*\*\* | −0.21\* | −0.17\*\*\* | −0.17\*\* | −0.09 |
| | log real openness | −0.18\*\* | −0.15 | −0.16\* | −0.15\* | −0.06 |
| Non-price part | none (main) | +0.35\*\*\* | +0.30\*\* | +0.35\*\*\* | +0.34\*\*\* | +0.35\* |
| | real openness | +0.31\*\*\* | +0.24 | +0.32\*\*\* | +0.31\*\*\* | +0.31 |
| | log real openness | +0.21\* | +0.14 | +0.21\*\* | +0.21 | +0.16 |

Without the US, China and India (n = 37):

| Outcome | Added to kitchen sink | Spec 1 | Spec 2 | Spec 3 | Spec 4 | Pop share |
|---|---|---|---|---|---|---|
| Carbon price part | none (main) | −0.20 | −0.05 | −0.20 | −0.40\* | −0.15 |
| | real openness | −0.23 | −0.19 | −0.22 | −0.48\*\* | −0.29 |
| | log real openness | −0.22 | −0.10 | −0.22 | −0.46\* | −0.36 |
| Non-price part | none (main) | +0.12 | +0.34\* | +0.06 | +0.50\* | +0.45\*\* |
| | real openness | +0.09 | +0.31 | +0.05 | +0.45 | +0.41\* |
| | log real openness | +0.03 | +0.25 | −0.02 | +0.38 | +0.34 |

The openness coefficient itself, across the five size/damages measures: on the price part −0.22 to −0.30 (insignificant; −0.33 to −0.45 without the US, China and India, significant in 2/5), on the non-price part −0.30 to −0.35 (insignificant). In logs it is ≈ 0 on the price part (−0.09 to +0.04) and −0.56 to −0.66 (p < 0.1 in 5/5) on the non-price part.

- **The carbon price side gets stronger.** Holding real openness fixed, the negative price coefficient on own CSCC grows by up to a half (−0.14/−0.15 → −0.17 to −0.21, all significant). Without the US, China and India, population share goes from −0.15 to −0.29 and spec 2 from −0.05 to −0.19 (both insignificant).
- **The non-price side survives the level for damages.** Specs 1, 3 and 4 barely move (+0.31 to +0.32, p < 0.01); spec 2 (+0.30\*\* → +0.24) and population share (+0.35\* → +0.31) lose significance. Without the US, China and India only population share stays significant (+0.45\*\* → +0.41\*); spec 2 and spec 4 lose it, and specs 1 and 3 stay ≈ 0.
- **In logs, openness takes over the non-price result.** Less open economies use more non-price support (−0.56 to −0.66 SD, p < 0.1), the non-price coefficient shrinks by about 40% (+0.14 to +0.21) and stays significant only for specs 1 and 3. The level and the log differ because the log spreads out the closed large economies (India 13%, Indonesia 14%, Brazil 16%, China 22%) and compresses Luxembourg and Ireland. Dropping Luxembourg and Ireland instead (n = 38), the level gives price coefficients of −0.14 to −0.19 (p < 0.1 or better for specs 1, 3 and 4; spec 2 −0.19, p = 0.11; population share −0.05) and non-price +0.30 to +0.31 (p < 0.05 for specs 1, 3, 4; spec 2 +0.22 and population +0.30 insignificant), with openness itself ≈ 0 on price and −0.26 to −0.31 (insignificant) on non-price.
- **Caveat: openness and size overlap.** In the 40-country sample real openness rank-correlates −0.81 with population share, −0.52 with spec 1 CSCC, −0.66 with spec 2 and +0.73 with GDP per capita: big economies trade less relative to GDP mechanically. The level hides this (Pearson −0.32 with population share) because Luxembourg and Ireland dominate its variance. With 40 countries the data can't fully separate "large" from "closed"; a geography-based instrument for openness (Frankel & Romer 1999) would.

**C. Chiani et al. (2026) national SCCs.** Six 2020 measures: RICE50+ and WITCH, each at 2%, 2.5% and 3% discounting. The discount rate barely changes country rankings, so the three rates give near-identical coefficients within each model. Ranges across the six:

| Sample | Controls | Carbon price part | Non-price part |
|---|---|---|---|
| Full | none | −0.32 to −0.40 (6/6 significant) | +0.13 to +0.33 (3/6) |
| | GDP per capita | −0.29 to −0.32 (6/6) | +0.21 to +0.33 (5/6) |
| | kitchen sink | −0.10 to −0.23 (3/6) | +0.31 to +0.44 (6/6) |
| No US/CHN/IND | none | −0.38 to −0.44 (6/6) | −0.04 to +0.21 (0/6) |
| | GDP per capita | −0.30 (6/6) | +0.11 to +0.29 (3/6) |
| | kitchen sink | −0.20 to −0.22 (4/6, p < 0.1) | +0.45 (6/6, p < 0.05) |

Significance is p < 0.1. The main finding holds in every regression except the WITCH measures without controls and without the US, China and India, where the non-price part is −0.04. The WITCH measures are generally weaker: without controls the non-price part is +0.13 to +0.16 (insignificant), and with kitchen-sink controls the price part is −0.10 to −0.13 (insignificant). WITCH puts China's 2020 SCC at $17–23, against $2–4 in RICE50+. Unlike Ricke et al., the Chiani measures make the finding survive dropping the US, China and India once the kitchen-sink controls are in.

**D. Every Ricke et al. (2018) configuration.** All 486 combinations in the CSCC database: 5 damage functions (BHM short-run and long-run, pooled and rich/poor, and Dell, Jones & Olken), central or bootstrapped damage parameters, central or uncertain climate, SSP1–5, RCP 4.5/6.0/8.5, and Ramsey (PRTP 2%, η 1.5) or fixed 3% discounting. Median CSCC in each. Ranges across all 486:

| Sample | Controls | Carbon price part | Non-price part | Main finding holds |
|---|---|---|---|---|
| Full | none | −0.46 to −0.15 (86% significant) | −0.10 to +0.25 (61%) | 451 / 486 |
| | GDP per capita | −0.33 to −0.10 (76%) | +0.04 to +0.35 (78%) | 486 / 486 |
| | kitchen sink | −0.18 to +0.19 (57%) | −0.07 to +0.45 (83%) | 444 / 486 |
| No US/CHN/IND | none | −0.53 to +0.06 (73%) | −0.35 to +0.18 (0%) | 112 / 486 |
| | GDP per capita | −0.36 to +0.03 (64%) | −0.20 to +0.23 (1%) | 266 / 486 |
| | kitchen sink | −0.49 to +0.32 (15%) | −0.54 to +0.76 (50%) | 389 / 486 |

By damage function, full sample, kitchen-sink controls:

| Damage function | Configurations | Carbon price part | Non-price part |
|---|---|---|---|
| BHM short-run, pooled | 120 | −0.18 to −0.11 (100% significant) | +0.31 to +0.36 (100%) |
| BHM short-run, rich/poor | 120 | −0.17 to −0.11 (100%) | +0.33 to +0.38 (100%) |
| BHM long-run, pooled | 96 | −0.15 to −0.09 (41%) | +0.27 to +0.40 (96%) |
| BHM long-run, rich/poor | 120 | −0.13 to +0.10 (0%) | +0.15 to +0.45 (60%) |
| Dell, Jones & Olken | 30 | +0.04 to +0.19 (0%) | −0.07 to +0.19 (0%) |

**Outliers that don't reproduce the main finding (full sample):**
- **Dell, Jones & Olken (all 30 configurations).** With kitchen-sink controls the carbon price coefficient turns positive (+0.04 to +0.19) and the non-price coefficient is insignificant. Without controls, the non-price coefficient is ≈ 0 (−0.10 to +0.01). DJO damages hit only poor countries, so every rich country, including the US, Japan, Canada and Australia, has a CSCC of exactly zero. Its CSCC is mainly an indicator for large emerging economies (China, India, Russia, Brazil, Mexico; rank correlation −0.74 with log GDP per capita, against about −0.4 for BHM), not for damages in general. With GDP per capita as the only control, DJO does have the expected signs, but the non-price part is insignificant.
- **BHM long-run rich/poor under SSP3 (12 of its 24 configurations).** The Ramsey-discounted ones have a carbon price coefficient of +0.01 to +0.10 (insignificant) with kitchen-sink controls. Without controls, 7 of the 24 have a non-price coefficient of −0.03 to −0.00. SSP3 keeps poor countries poor, so this damage function also concentrates CSCCs in poorer countries.
- **All other 444 configurations** reproduce the main finding under all three control sets in the full sample.

**Without the US, China and India** the Ricke results are much weaker, as in 6a. Without controls, the non-price coefficient is never significantly positive. With the kitchen-sink controls it is positive in 97% of configurations but significant in only 50%, mostly the BHM long-run functions (pooled long-run 100%, rich/poor long-run 72%, short-run 3–42%, DJO 20%). The price part is negative in 81% but significant in only 15%.

**Findings:**
- **In the full sample the split is robust.** It holds with the 2015–2020 and 2010–2020 averages (except population share without controls for 2010–2020), with all three extra controls, with all six Chiani measures, and in 444 of 486 Ricke configurations under every control set. The exceptions are the damage functions that concentrate damages in poor countries (Dell, Jones & Olken, and BHM long-run rich/poor under SSP3).
- **Without the US, China and India it depends on the damages measure.** It survives with the kitchen-sink controls for population share, spec 2, the Chiani measures and the BHM long-run functions, which all rank countries largely by size. It doesn't survive for the short-run BHM functions (specs 1, 3 and 4). The carbon price side is the more robust half: it is negative almost everywhere, though often insignificant without the three.
- **So the robust statement is about large economies, not own damages.** Large economies, measured by population or by size-driven CSCCs, use non-price support more and carbon prices less. The idea that own damages per se drive non-price support doesn't survive dropping the US, China and India for most damage functions.

**Caveats:** 37–40 countries, mostly OECD; up to 10 parameters with all extra controls. The Chiani dollar year hasn't been checked, but coefficients are standardised so it doesn't matter here. Within a damage function, the Ricke configurations are highly correlated, so the 486 are far from independent tests.

### 6c. Every EPS pillar and instrument

Is the flat headline EPS an artifact of aggregation? `regress_eps_subindex.py` runs the 6a regressions (own CSCC specs 1–4 or population share, one at a time; no controls, GDP per capita, kitchen sink; HC1 SEs; standardised within each sample) on the four aggregates, the three official pillars and all 13 instruments → `output/regressions/eps_subindex_regressions.csv`.

It also decomposes each aggregate exactly. `eps` and `eps_climate` are fixed weighted sums of instruments, so on a common sample the aggregate's OLS slope equals Σ wₖ·bₖ over the instrument slopes bₖ → `output/regressions/eps_subindex_decomposition.csv` (one row per instrument contribution wₖ·bₖ).

**Standardised coefficients, no controls.** Full sample (n = 40) | without the US, China and India (n = 37):

| Outcome | Spec 1 | Spec 2 | Spec 3 | Spec 4 | Pop share | | Spec 1 | Spec 2 | Spec 3 | Spec 4 | Pop share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **EPS (headline)** | −0.12 | +0.02 | −0.10 | +0.01 | −0.04 | | −0.39\*\* | −0.06 | −0.38\*\* | −0.01 | −0.35\*\*\* |
| **Market pillar** | −0.22\*\* | −0.10\* | −0.19\*\* | −0.11 | −0.17\* | | −0.32\*\* | −0.17 | −0.30\* | −0.03 | −0.41\*\*\* |
| CO2 tax | −0.23\*\*\* | −0.18\*\* | −0.19\*\* | −0.18 | −0.22\*\*\* | | −0.20\*\* | −0.15 | −0.19\* | −0.06 | −0.28\*\*\* |
| CO2 trading scheme | −0.43\*\*\* | −0.28\*\* | −0.36\*\*\* | −0.26 | −0.39\*\*\* | | −0.44\*\* | −0.47\*\*\* | −0.38\* | −0.01 | −0.60\*\*\* |
| Renewable trading scheme | +0.30\*\*\* | +0.28\*\*\* | +0.29\*\*\* | +0.22\* | +0.15 | | −0.12 | −0.01 | −0.13 | −0.03 | −0.13 |
| Diesel tax | −0.40\*\*\* | −0.30\*\*\* | −0.35\*\*\* | −0.23 | −0.43\*\*\* | | −0.20 | −0.28\* | −0.18 | +0.14 | −0.54\*\*\* |
| NOx tax | −0.11 | −0.03 | −0.13\*\* | −0.03 | +0.07 | | −0.18\*\* | −0.08 | −0.17\*\* | −0.09 | −0.16 |
| SOx tax | −0.08 | +0.01 | −0.10\*\* | −0.01 | +0.07 | | −0.06 | +0.25 | −0.08 | −0.02 | +0.07 |
| **Non-market pillar** | −0.04 | +0.12\*\* | −0.04 | +0.04 | +0.03 | | −0.46\*\*\* | −0.11 | −0.46\*\*\* | −0.09 | −0.42\*\*\* |
| NOx limit | +0.06 | +0.20\*\*\* | +0.06 | +0.09 | +0.16\*\*\* | | −0.44\*\*\* | +0.01 | −0.46\*\*\* | −0.19 | −0.28\* |
| SOx limit | +0.13 | +0.21\*\*\* | +0.11 | +0.24\* | +0.17\*\*\* | | −0.27 | −0.02 | −0.28 | +0.08 | −0.31\*\* |
| PM limit | −0.14 | +0.04 | −0.13 | −0.05 | −0.13\* | | −0.43\*\* | −0.19 | −0.41\*\* | −0.04 | −0.41\*\*\* |
| Diesel sulphur limit | −0.41\*\*\* | −0.22\*\*\* | −0.35\*\* | −0.31\*\*\* | −0.22 | | −0.63\*\*\* | −0.32\* | −0.60\*\*\* | −0.34 | −0.65\*\*\* |
| **Technology support pillar** | −0.06 | +0.00 | −0.04 | +0.05 | −0.00 | | −0.17 | +0.09 | −0.17 | +0.08 | −0.06 |
| Low-carbon R&D | −0.24\*\* | −0.02 | −0.24\*\*\* | −0.22 | −0.29\*\*\* | | −0.23 | +0.13 | −0.27 | −0.05 | −0.19 |
| Solar support | +0.13 | +0.02 | +0.14\*\*\* | +0.27\*\*\* | +0.23\*\*\* | | +0.01 | −0.08 | +0.04 | +0.18\*\* | −0.03 |
| Wind support | +0.15 | +0.03 | +0.18\*\*\* | +0.26\*\*\* | +0.26\*\*\* | | −0.05 | +0.10 | −0.02 | +0.13 | +0.18 |

**Decomposition of the headline EPS slope, no controls**, in EPS points per SD of the regressor (the EPS has SD 1.05). "Up" and "down" are the sums of the positive and negative instrument contributions wₖ·bₖ:

| Sample | | Spec 1 | Spec 2 | Spec 3 | Spec 4 | Pop share |
|---|---|---|---|---|---|---|
| Full | up | +0.12 | +0.11 | +0.12 | +0.17 | +0.18 |
| | down | −0.24 | −0.09 | −0.23 | −0.17 | −0.22 |
| | **net** | **−0.12** | **+0.02** | **−0.11** | **+0.01** | **−0.05** |
| No US/CHN/IND | up | +0.00 | +0.09 | +0.01 | +0.08 | +0.04 |
| | down | −0.42 | −0.16 | −0.42 | −0.10 | −0.43 |
| | **net** | **−0.42** | **−0.07** | **−0.42** | **−0.01** | **−0.38** |

`eps_climate` looks the same: in the full sample the positive and negative parts are each 0.12–0.31 against a net of −0.11 to 0.00. Without the three, the positive part is ≤ 0.10.

**Findings:**
- **In the full sample the flat headline is an aggregation artifact.** Individual instruments move by 0.2–0.4 SD with own CSCC and population, but in opposite directions: the positive and negative contributions are each 0.09–0.24 EPS points per SD, against net slopes of −0.12 to +0.02. Both explicit carbon prices (CO2 tax and trading scheme), the diesel tax, the diesel sulphur limit and low-carbon R&D are lower in high-CSCC and populous countries. Renewable trading schemes, solar and wind support (specs 3, 4 and population) and NOx/SOx limits (spec 2 and population) are higher. The offset is mostly within pillars, not between them: the technology support pillar is ≈ 0 because R&D falls while solar and wind support rise, and the market pillar mixes falling carbon prices with rising renewable trading.
- **Without the US, China and India it isn't.** For specs 1 and 3 and population, nearly every instrument falls (the positive contributions are ≤ 0.04), so the headline slope of about −0.4 is a broad-based decline. The air pollution limits fall most (−0.3 to −0.65), followed by emissions trading. Renewable trading turns slightly negative. The full-sample offset comes from the three large countries, which score low on carbon prices and high on deployment support; this matches 6a and 6b.
- **Specs 2 and 4 are ≈ 0 in the aggregate in both samples,** but in the full sample they still show the price / deployment split instrument by instrument.
- **With GDP per capita or kitchen-sink controls** (in the CSV, not shown) the full-sample pattern is the same: the carbon price part, the diesel tax and the diesel sulphur limit fall, and renewable trading and wind support rise. R&D shrinks to −0.11 or less in absolute value with GDP per capita and ≈ 0 with the kitchen sink, as in 6a.

**Caveats:** 17 outcomes × 5 regressors × 3 control sets × 2 samples is 510 regressions on 37–40 countries, so expect false positives at p < 0.1; read across specs, not single stars. The CO2 trading scheme score only reaches 3, and the diesel sulphur limit ranges only from 4 to 6.

### 6d. Clusters of price and non-price paths

Do countries fall into groups that moved in a price or a non-price direction? `generate_eps_clusters.py` treats each country's 2000–2020 path of the two `eps_climate` parts as one point: the carbon price score and the non-price score in each of 21 years, 42 features on the same 0–6 scale, left unstandardised. It runs k-means (k-means++ starts, best of 500 by within-cluster sum of squares) for k = 2–6 and keeps k = 4 → `output/data/eps_clusters.csv` (membership with 2000 and 2020 scores), `output/data/eps_cluster_centroids.csv` (each cluster's mean path by year) and `output/regressions/eps_cluster_diagnostics.csv`. Clusters are named from their 2020 centroids by a fixed rule, so the names follow the data rather than the run order.

| k | Silhouette | Agreement with Ward (ARI) | Smallest cluster |
|---|---|---|---|
| 2 | 0.42 | 0.48 | 7 |
| 3 | 0.28 | 0.22 | 5 |
| **4** | **0.33** | **0.88** | **5** |
| 5 | 0.32 | 0.87 | 3 |
| 6 | 0.33 | 0.96 | 3 |

k = 4 is the smallest k that Ward hierarchical clustering reproduces. k = 2 separates more cleanly but only splits off the top carbon pricers (the Nordics, Switzerland, France and the UK) from everyone else.

| Cluster | n | Carbon price 2000 → 2020 | Non-price 2000 → 2020 | Members |
|---|---|---|---|---|
| High price | 5 | 1.40 → 4.20 | 0.75 → 2.58 | Switzerland, Denmark, Finland, Norway, Sweden |
| Moderate price | 17 | 0.09 → 2.18 | 0.38 → 1.12 | Austria, Canada, Czechia, Germany, Spain, Estonia, France, Greece, Hungary, Ireland, Iceland, Italy, Korea, Netherlands, Portugal, Slovakia, Slovenia |
| Non-price-led | 8 | 0.06 → 1.00 | 0.55 → 3.59 | Australia, Belgium, UK, India, Japan, Luxembourg, Poland, US |
| Low on both | 10 | 0.00 → 0.30 | 0.05 → 0.62 | Brazil, Chile, China, Indonesia, Israel, Mexico, New Zealand, Russia, Turkey, South Africa |

Means of members' scores. The centroid paths are in `eps_cluster_centroids.csv`.

**Stability across k:**
- **Non-price-led** keeps the same members from k = 4 to 6, except that the UK moves to a group with Switzerland and France at k = 6. At k = 3 it absorbs the continental EU core (Germany, France, Italy, Netherlands, Austria, Estonia) and Korea.
- **Low on both** is identical from k = 3 to 6, though at k = 3 it also takes the remaining ten moderate-price countries.
- **High price** splits at k = 5: Finland, Norway and Sweden stay together, while Switzerland and Denmark join France, Ireland, Iceland and Slovenia.
- **Moderate price** is the least stable and splits by k = 5–6.

**Findings:**
- **There is a non-price group, and the US and India are in it, but China isn't.** The non-price-led group is defined by renewable trading schemes (portfolio standards and green certificates, scored 5.8 on average in 2020; section 6c). China's EPS scores are low on both parts in every year (0.5 carbon price, 1.1 non-price in 2020), so it clusters with the other large emerging economies.
- **Most of the EU is moderate price, not price-led.** The EU ETS gives every member a similar carbon price score, so what separates the high-price group is a CO2 tax (the Nordics and Switzerland). Germany, Italy and the Netherlands sit in the moderate-price group despite heavy solar and wind support, because their non-price score averages that support with low renewable trading scores.
- **Large economies are spread across three of the four groups:** the US, India, Japan and the UK in non-price-led, Germany, France, Italy, Canada and Korea in moderate price, and China, Brazil, Russia and Indonesia in low on both. So the size effect in sections 6a–6c comes from where the largest countries fall, not from a single bloc of big countries.

**Caveats:** clustering always returns groups. A silhouette of about 0.3 means weak separation, with groups closer to regions of a continuum than distinct types. The 21 yearly values of each part are strongly correlated, so in practice the clustering mostly reflects levels in the 2010s.

### 6e. Has the size gradient changed over time?

If the free-rider game is intensifying on subsidies and loosening on carbon prices, the non-price gradient (large countries do more) should steepen over time and the price gradient (large countries do less) should flatten. `regress_eps_period_gradient.py` averages each part of the EPS over four 5-year periods (2001–2005, 2006–2010, 2011–2015, 2016–2020; same 40 countries throughout) and reruns the section 6a regressions in each → `output/regressions/eps_period_gradient.csv`. Size measures are the 2020 values. The controls are the kitchen sink with GDP per capita replaced by its period mean (constant 2015 US$). Both parts become far more dispersed over time (the cross-country SD of the price part goes from 0.68 to 1.22 points, the non-price part from 0.50 to 1.18). So the table reports the **slope in EPS points per 1 SD of the size measure**, which is comparable across periods, rather than the standardised coefficient of section 6a. The trend column is the change in that slope per 5-year period, from a country × period regression with period fixed effects, the controls interacted with period, and SEs clustered by country.

**Slope (EPS points per SD), full sample (n = 40):**

| Outcome | Controls | Size | 2001–05 | 2006–10 | 2011–15 | 2016–20 | Trend / period |
|---|---|---|---|---|---|---|---|
| Carbon price part | none | Pop share | −0.12\*\* | −0.36\*\*\* | −0.29\*\*\* | −0.37\*\*\* | −0.07\*\*\* |
| | | Spec 1 | −0.12\*\* | −0.36\*\*\* | −0.29\*\*\* | −0.41\*\*\* | −0.08\*\*\* |
| | kitchen sink | Pop share | −0.05 | −0.16\* | −0.04 | −0.04 | +0.01 |
| | | Spec 1 | −0.06 | −0.17\*\*\* | −0.10\*\* | −0.16\*\*\* | −0.02\*\* |
| | | Spec 2 | −0.11 | −0.16\* | −0.16\*\* | −0.15 | −0.01 |
| | | Spec 3 | −0.06 | −0.18\*\*\* | −0.10\*\* | −0.16\*\*\* | −0.02\* |
| | | Spec 4 | −0.05 | −0.17\*\*\* | −0.09 | −0.14\*\* | −0.02 |
| Non-price part | none | Pop share | −0.11\*\*\* | −0.19\*\*\* | −0.07 | +0.09 | +0.07 |
| | | Spec 1 | −0.04 | −0.10 | +0.02 | +0.20\* | +0.08\*\* |
| | kitchen sink | Pop share | +0.07 | −0.03 | +0.23\* | +0.38\* | +0.12\* |
| | | Spec 1 | +0.06 | +0.05 | +0.22\*\*\* | +0.38\*\*\* | +0.11\*\*\* |
| | | Spec 2 | +0.17\*\*\* | +0.29\*\*\* | +0.30\*\*\* | +0.36\*\*\* | +0.06 |
| | | Spec 3 | +0.04 | +0.01 | +0.20\*\*\* | +0.37\*\*\* | +0.12\*\*\* |
| | | Spec 4 | +0.04 | +0.01 | +0.21\*\*\* | +0.36\*\*\* | +0.12\*\*\* |

With GDP per capita as the only control the pattern is the same: the non-price trend is +0.06 to +0.13 per period (significant for all five measures), and the price slopes are −0.05 to −0.11 in 2001–05 and −0.15 to −0.29 in 2016–20.

- **The subsidy gradient has steepened.** In the 2000s larger economies did *no more* non-price support than small ones (without controls, population share was significantly negative: −0.11 to −0.19). From 2011–15 the gradient turns positive, and by 2016–20 a 1 SD larger economy scores about 0.36–0.38 points higher with the kitchen-sink controls. The trend is about +0.12 points per 5 years (p < 0.1 or better) for population share and specs 1, 3 and 4. Spec 2, the measure closest to GDP, already had a positive gradient in 2001–05 (+0.17) and grows only slowly (+0.06, insignificant).
- **The carbon price gradient has not loosened.** It steepened once, from 2001–05 to 2006–10, when the EU ETS started (2005) and gave most of the small European countries a carbon price at once. Since then it has been flat: with the kitchen-sink controls −0.16 to −0.18 in 2006–10 and −0.14 to −0.16 in 2016–20 for the CSCC measures, and back to ≈ 0 for population share. Without controls it keeps steepening (trend −0.07 to −0.08, p < 0.01), so there's no sign of large countries catching up on carbon prices.
- **In standardised terms** (section 6a scale), the non-price coefficient with kitchen-sink controls goes from +0.07 to +0.13 in 2001–05 to +0.31 to +0.32 in 2016–20 for population share and specs 1, 3 and 4. The price coefficient is −0.07 to −0.16 in 2001–05 and −0.03 to −0.13 in 2016–20.

**Without the US, China and India (n = 37)** the steepening mostly goes. Without controls or with GDP per capita, no non-price trend is significant, and specs 1 and 3 are negative in every period. With the kitchen-sink controls, population share rises from +0.13 to +0.50 (p < 0.05 in 2016–20; trend +0.13, insignificant) and spec 4 has a trend of +0.21 (p < 0.05), but specs 1 and 3 are ≈ 0. So much of the steepening is the three largest economies taking up renewable support in the 2010s (China's feed-in tariffs from 2009, India's National Solar Mission from 2010, US state renewable portfolio standards and tax credits). The price gradient without them is negative in every period without controls (population share −0.19 in 2001–05, about −0.50 from 2006) and insignificant with the kitchen-sink controls.

**Caveats:** size and the kitchen-sink controls other than GDP per capita are fixed at about 2020 values, so the change in the gradient comes from policy, not from changes in size. 40 countries, mostly OECD. EPS scores are ordinal policy-design scores, so a steeper slope means a larger gap in scores, not necessarily in spending or effective prices.

## 7. Abatement implied by structural breaks

Two break datasets are aggregated into implied abatement by country. Only the first attributes breaks to policy.

### 7a. Policy-matched breaks (Stechemesser et al. 2024)

`generate_policy_break_abatement.py` uses the published results of [Stechemesser et al. (2024, *Science*)](https://doi.org/10.1126/science.adl6547), "Climate policies that achieved major emission reductions" → `output/data/policy_break_abatement.csv`.

**Source method:** sectoral CO2 (buildings, electricity & heat, industry, transport) for 41 countries in a developed and a developing sample, 2000–2021. Log emissions are regressed on log GDP, log GDP², log population, heating and cooling degree days, and dummies for EU-wide policies (ETS phases, appliance and vehicle standards), with country and year fixed effects. The model is saturated with country step and impulse indicators (GETS, p = 0.01). Only negative breaks are kept (69). Each break is then matched to policy adoptions or tightenings in the same country and sector, from the OECD Climate Actions and Policies Measurement Framework (CAPMF; IPAC for the US). The match requires the policy to fall within the break's confidence interval (`stat`, the paper's main version) or within ±2 years (`2y`).

**Aggregation:** the same as 7b. The counterfactual is E_cf = E_t · exp(−C_t) per country and sector, summed across the four sectors, in kt CO2, % of actual 4-sector CO2 and μ. Specs are match (`none` = all 69 breaks, `stat`, `2y`) × year (2020, 2021; the data end in 2021) × window (all breaks, or breaks after 2015). 47 breaks match a policy under `stat` and 59 under `2y`.

**Totals across the 50 countries, 2020:**

| Match | Breaks | Abated | μ | Since 2015: breaks | Since 2015: abated | Since 2015: μ |
|---|---|---|---|---|---|---|
| Policy within CI (`stat`) | 47 | 1,776 Mt | 6.2% | 17 | 1,396 Mt | 5.0% |
| Policy within ±2 years (`2y`) | 59 | 1,912 Mt | 6.7% | 19 | 1,399 Mt | 5.0% |
| Any break (`none`) | 69 | 2,029 Mt | 7.1% | 19 | 1,399 Mt | 5.0% |

**Findings:**
- **The scale matches the paper's.** The paper reports total reductions of 0.6–1.8 Gt CO2 for its 63 successful interventions. The method behind that range is behind the *Science* paywall and couldn't be checked, but the `stat` point estimate here (1.78 Gt) lies at its top, and coefficient ± 1.96 SE gives 0.87–2.76 Gt. The 47 matches here vs the paper's 63 probably reflect the paper's extra steps: per its replication code, it also credits 4 breaks to EU policies and merges breaks with overlapping confidence intervals.
- **The US power breaks are gone.** With degree-day controls and these four aggregated sectors, the US has only a −0.09 transport break in 2008, matched to fuel economy standards and vehicle support (118 Mt). Japan, Korea and Mexico have no positive breaks to offset, because only negative breaks are kept.
- **China dominates.** Two breaks give 1.25 Gt, 70% of the total: industry in 2016 (−0.23, matched to industrial fossil fuel subsidy reform and financing) and buildings in 2018 (−0.21, matched to appliance standards and building codes). The industry break coincides with the 2016 steel and coal capacity cuts, which are policy but not climate policy. It also coincides with the construction slowdown, which isn't policy at all. The largest clearly climate-driven attributions are the UK power sector (44 Mt, carbon price floor and coal phase-out), Germany and France.
- **Agrees with the policy density counterfactual.** Since 2015, policy-matched μ has a rank correlation of 0.45 (p = 0.003, n = 42) with `policy_den_cntfc`, which uses the same 2015 baseline. It is uncorrelated with `policy_strng_cntfc` (0.11), and weakly correlated with Nash μ, spec 2 (ρ = 0.29, p = 0.04, n = 49). Many countries have no breaks, so these correlations rest on ties at zero.

**Caveats:**
- Matching shows that the timing coincides with a policy change, not that the policy caused the break. CAPMF records many policy changes per country and sector, so the filter is loose: `stat` drops only 22 of 69 breaks, and `2y` only 10.
- Year fixed effects and the EU policy dummies absorb common shifts (e.g. the EU ETS), so this is country-specific abatement only, a lower bound.
- Only negative breaks are kept, so it is a gross measure. Policy-driven *increases* (e.g. nuclear phase-outs) aren't netted out.
- Gradual policy effects don't show up as steps.

### 7b. All breaks, unattributed (Tebecis & Crespo Cuaresma)

`generate_structural_break_abatement.py` turns the structural breaks dataset of [Tebecis & Crespo Cuaresma (2025, *Scientific Data*)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11717907) into the abatement implied by every detected break, by country → `output/data/structural_break_abatement.csv`.

**Source method:** for each gas × IPCC sector × country sample (EU15 or OECD) × target p-value (0.05, 0.01, 0.001), the paper estimates log emissions per capita on log GDP, log GDP² and log population, with country and year fixed effects. The model is saturated with country-specific step indicators and reduced by general-to-specific search (`getspanel`). Each break is a permanent level shift in log emissions from its year onward, relative to the other countries in the sample. Breaks are "abnormal" changes not explained by income or population, meant to be attributed to policy afterwards. The 37 sectors are leaf IPCC categories, so they add up across sectors.

**Aggregation:**
- **Counterfactual:** with C_t the sum of a country–sector's break coefficients up to year t, counterfactual emissions are E_cf = E_t · exp(−C_t) and abatement is E_cf − E_t. This is summed across sectors, using EDGAR sector emissions from the replication package (kt CO2 or kt CO2e).
- **Units:** results are in kt, as % of actual emissions, and as μ = abated / (actual + abated), the share of counterfactual emissions abated (the same basis as the MAC curves).
- **Zero artefacts:** the replication code sets zero emissions to 10⁻⁶ before taking logs, so sectors moving to or from ~0 produce coefficients up to ±20 log points (e.g. Italy's "other transportation" −19.5 then +20.0). Breaks where the sector emits < 1 kt in the break year or the year before are dropped (56 of 233 CO2 breaks at p = 0.01), as are breaks in sectors EDGAR doesn't report for that country.
- **Specs:** gas (CO2, all GHG) × p-value (0.05, 0.01, 0.001) × year (2020, 2022) × window (all breaks since 1996, or only breaks after 2015, the same baseline as the policy counterfactuals) × direction (net, or negative breaks only). Only the OECD sample is used (38 countries); the EU15 runs repeat the same countries with a different comparison group.

**Totals across the 38 OECD countries, 2020** (μ, % of counterfactual emissions):

| Gas | p-value | All breaks, net | All breaks, negative only | Since 2015, net | Since 2015, negative only |
|---|---|---|---|---|---|
| CO2 | 0.05 | 6.9% (825 Mt) | 11.9% | 3.2% | 3.3% |
| CO2 | 0.01 | 9.3% (1,133 Mt) | 13.1% | 3.5% | 3.5% |
| CO2 | 0.001 | 5.9% (698 Mt) | 9.0% | −0.1% | 0.0% |
| All GHG | 0.01 | 7.4% (1,157 Mt CO2e) | 12.1% | 2.7% | 3.0% |

**Not a policy measure.** Breaks here are any country-specific shift not explained by GDP and population: market shocks, accidents and data revisions as much as policy. The largest are the US power sector (shale gas displacing coal), Japan's post-Fukushima power jump and Mexican reclassifications. Of the large ones, only the UK's carbon price floor (2015) and Ontario's coal phase-out (Canada 2005) are clearly policy. Use 7a for policy abatement; this version is kept as an upper-bound comparison.

**Findings:**
- **The US dominates.** Its power sector (−0.36 in 2006, −0.23 in 2017) and refining (−0.48 in 2005) breaks give 1.4 Gt of abatement (μ = 24%), 122% of the net CO2 total at p = 0.01. Without the US, net abatement across the other 37 countries is *negative* (μ = −3.8%).
- **Positive breaks are large.** Japan's +0.53 power-sector break in 2011 (Fukushima nuclear shutdown) is about −180 Mt. Mexico and Korea also have net positive breaks.
- **Since 2015, almost nothing.** Only 19 CO2 breaks fall after 2015 at p = 0.01, and the ~400 Mt is almost entirely the 2017 US power break. At p = 0.001 that break isn't detected and the since-2015 total is ~0.
- **No agreement with the policy intensity counterfactuals.** Rank correlations between break-implied μ and `policy_den_cntfc` / `policy_strng_cntfc` range from −0.27 to +0.26, none significant.

**Caveats:**
- Year fixed effects absorb anything common to the sample, such as EU-wide policy or the overall OECD decarbonisation trend. Breaks only measure country-specific deviations, so this is a lower bound on policy abatement, not total abatement. The paper itself calls the estimates minimum effect sizes.
- Gradual policy effects don't show up as steps.
- Totals hinge on a handful of large breaks and on the significance threshold.
- Positive breaks include data reclassifications (e.g. Mexico carbonate uses +1.7, a jump from 1.9 to 13.5 Mt) and non-climate events, which is why the negative-only version is also reported.

## 8. Green subsidies (World Bank)

`generate_green_subsidies.py` counts programs in the World Bank [Green Subsidies Database](https://www.worldbank.org/en/brief/2024/06/04/subsidies-and-trade) → `output/data/green_subsidies.csv`. `regress_green_subsidies.py` regresses each count, one regressor at a time, on own CSCC (specs 1–4) and population share, with HC1 SEs and Spearman ρ → `output/regressions/green_subsidies_regressions.csv`.

**No amounts.** The database lists 1,480 programs with environmental objectives (name, form, sector, objective, central or subnational) for 20 economies in 2017, 2018, 2021 and 2022. It reports no spending, so total spend and spend as % of GDP can't be measured. Program counts stand in: all programs, central government only, R&D/innovation as the primary objective, and all and R&D programs per $1tn of GDP. The year is 2022 and the EU-level row is dropped (n = 19).

| Outcome | Spec 2 CSCC | Specs 1, 3, 4 | Population share |
|---|---|---|---|
| All programs | +0.84/$\*\*\* (R² 0.90), ρ = 0.38 (p = 0.11) | ≈ 0, ρ ≈ 0 | ≈ 0 (p = 0.21) |
| R&D/innovation programs | +0.16/$\*\*\* (R² 0.82), ρ = 0.45 (p = 0.06) | ≈ 0, ρ ≈ −0.15 | ≈ 0 (p = 0.69) |
| Programs per $1tn GDP | ≈ 0 (p = 0.55) | negative (spec 3 p = 0.01, spec 4 p = 0.03), ρ ≈ −0.2 to −0.3 | ≈ 0 (p = 0.15) |
| R&D programs per $1tn GDP | ≈ 0 (p = 0.30) | ≈ 0, ρ ≈ −0.25 to −0.30 | −0.05 (p = 0.07) |

Without the US, China and India (n = 16), no spec 2 slope is significant. Specs 1, 3 and 4 turn negative, significantly so for spec 4 (all programs p < 0.001, R&D per GDP p < 0.001; ρ ≈ −0.3 to −0.5, p = 0.05–0.2).

**Findings:**
- **No evidence that higher damages mean more green subsidies.** The only positive result is spec 2, where the US's CSCC ($214/t, 2.7× China's) is an outlier, and the US also has 182 of the 391 country-level programs. That one point drives the fit; ranks are weakly positive and not significant. In the other specs, high-damage countries (India, Brazil, China per GDP) run few programs.
- **Scaled by GDP, the relationship is flat or negative.** Australia, Canada, the Netherlands and the UK have the most programs per unit of GDP and low CSCCs.
- **Country size doesn't predict program counts either,** unlike policy density (section 3).

**Caveats:**
- Counts treat a small grant and the IRA tax credits alike, so they say nothing about spending.
- The 20 economies aren't a random sample, and there are no zeros: every included country has at least one program.
- Subnational coverage is uneven (the US, China, Australia and the UK account for nearly all subnational programs), which is why the central-government count is also reported.
- With n = 19 and one dominant observation, HC1 SEs understate uncertainty (the spec 2 p-values are essentially leverage).

## 9. Green technology spending (OECD EPS, IEA)

`generate_green_spending.py` builds three spending or support measures in long format (`n, year, measure, value`) → `output/data/green_spending.csv`. `regress_green_spending.py` regresses each measure in each cross-section year on own CSCC (specs 1–4) and population share, one at a time, with and without a GDP per capita control. It uses HC1 SEs and reports the (partial) Spearman ρ → `output/regressions/green_spending_regressions.csv`. The EU row is dropped.

| Source | Measures | Years (n) |
|---|---|---|
| OECD EPS | `eps_rd_sub`: low-carbon public R&D expenditure, scored by its size relative to GDP (0–6). `eps_techsup`: technology support sub-index (R&D plus solar and wind support). | 2015, 2020 (40); EPS ends in 2020 |
| IEA Energy Technology RD&D Budgets | Public energy RD&D in million USD (y−1 prices, PPP): `rdd_total`, `rdd_low_carbon` (total minus fossil fuels) and `rdd_renewables`, each also as % of GDP | 2015, 2020 (30), 2024 (28), 2025 (21, provisional) |
| IEA Government Energy Spending Tracker | Government budget commitments in billion USD: `gest_clean` (clean energy investment support, i.e. everything but consumer energy affordability) and `gest_innovation` (the "Fuels and technology innovation" category: hydrogen, CCUS, batteries, biofuels, critical minerals), each also as % of GDP | 2020 (commitments starting in 2020), 2024 (all commitments since 2020 as of Sept 2024) (70) |

The EPS stops in 2020 and the spending tracker starts in 2020, so only the RD&D data cover all three years requested (2015, 2020, 2025). 2024 is added because 2025 RD&D is provisional and covers only 21 countries.

**Rank correlations with own CSCC, full sample** (specs 1 / 3 / 4, † p < 0.05):

| Measure | Year | No controls | + GDP per capita |
|---|---|---|---|
| EPS R&D score | 2015 | −0.44† / −0.43† / −0.43† | −0.28 / −0.30 / −0.26 |
| EPS R&D score | 2020 | −0.50† / −0.49† / −0.48† | −0.35† / −0.38† / −0.33† |
| Low-carbon RD&D, % GDP | 2015 | −0.45† / −0.43† / −0.43† | −0.29 / −0.32 / −0.29 |
| Low-carbon RD&D, % GDP | 2020 | −0.57† / −0.53† / −0.55† | −0.40† / −0.40† / −0.39† |
| Low-carbon RD&D, % GDP | 2024 | −0.50† / −0.46† / −0.48† | −0.34 / −0.34 / −0.31 |
| Low-carbon RD&D, % GDP | 2025 | −0.63† / −0.62† / −0.56† | −0.54† / −0.57† / −0.47† |
| Clean spending commitments, % GDP | 2020 | −0.32† / −0.33† / −0.33† | −0.10 / −0.10 / −0.05 |
| Clean spending commitments, % GDP | 2024 | −0.43† / −0.46† / −0.43† | −0.24† / −0.26† / −0.19 |

**Findings:**
- **Spec 2 and population pick up economy size.** Spec 2 CSCC has a rank correlation of 0.93 with log GDP. In *levels*, every RD&D and spending-tracker measure rises with spec 2 (ρ ≈ +0.4 to +0.85) and with population share. RD&D as % of GDP barely does (ρ ≈ +0.2 to +0.4, p < 0.05 only for total RD&D in 2024). Spending-tracker commitments as % of GDP do rise with spec 2 (ρ = +0.24 to +0.48) and with population share, so large economies committed relatively more after 2020. That is the only positive result, and it reflects size rather than damages per se.
- **Relative to GDP, spending falls with own CSCC in specs 1, 3 and 4.** The EPS R&D score, RD&D as % of GDP and clean commitments as % of GDP all fall with own CSCC (ρ ≈ −0.3 to −0.6, mostly significant). Norway, France, Finland and Switzerland are among the most RD&D-intensive countries and have low CSCCs. Mexico, Spain and Türkiye are among the least and have high ones. Japan is the exception (high on both).
- **Mostly income.** Richer countries have lower CSCCs (ρ = −0.23 to −0.38 with log GDP per capita) and spend more relative to GDP. With a GDP per capita control, the OLS slopes are mostly insignificant, but the partial rank correlations stay at about −0.3 to −0.4 (−0.5 in the provisional 2025 data) and never turn positive.
- **Excluding the US, China and India doesn't change this.** None of the three is in the RD&D data after 2015 (see caveats), and dropping them from the spending tracker leaves the negative intensity results intact or stronger.
- Together with section 8, outside spec 2's size effect, nothing suggests that countries with higher own damages support green technology more, as a Nash model would predict. Off-budget deployment support (renewable trading schemes, solar/wind support) is the one exception in the full sample, and it rests on the US, China and India (section 6a).

**Caveats:**
- **The US has no RD&D data after 2015.** The IEA estimates US budgets from 2016 onwards, and the explorer API doesn't serve those estimates. China and India aren't IEA members, so the RD&D sample is OECD-heavy (30 countries).
- RD&D per GDP uses the IEA's own GDP (backed out of its RD&D per thousand GDP ratio, PPP basis). Spending-tracker per GDP uses WB current-USD GDP (2020 for the 2020 cohort, 2023 for the cumulative total).
- **Spending-tracker values are in billions.** The explorer labels them "million USD", but the values are billions (e.g. IRA Sec. 13101 = 51.06). They are commitments, multi-year and announced, not disbursed spending. The 2024 total includes tranches that start after 2024.
- Spending-tracker totals follow the tracker's own aggregation (summing every record with a start year, technology and budget). The tracker has no fossil-fuel categories, so `gest_clean` is all investment support.

## 10. Kitchen sink

`regress_kitchen_sink.py` regresses each outcome jointly on seven country characteristics, with HC1 SEs → `output/regressions/kitchen_sink_regressions.csv` (spec `main`). The first is a size measure, either own CSCC (size `cscc`) or population share (size `pop`). Population is largely a proxy for own CSCC (rank correlation 0.70), so the two are never in the same model and every regression is run once with each. The outcome and all regressors are standardised (mean 0, SD 1) within each estimation sample, so coefficients are the SDs of outcome change per 1 SD of the regressor. Multiply by the outcome SD in the table to get $/t, €/t or EPS points. A sensitivity check (spec `interactions`) adds interactions of corruption and inequality with fossil-fuel assets. Two more (specs `local_air` and `local_aqs`) add a control for general environmental stringency: the EPS local air pollution index, or the stringency of national ambient air quality standards. Spec `trade` adds trade openness in PPP terms, the channel for carbon leakage.

| Regressor | Definition |
|---|---|
| CSCC, spec 2 (size `cscc`) | own country SCC (Ricke et al.), $/tCO2 |
| Population share (size `pop`) | % of world population, 2020 |
| Corruption | V-Dem political corruption index (`v2x_corr`), 2020; 0–1, higher = more corrupt |
| Democracy | V-Dem electoral democracy index (`v2x_polyarchy`), 2020; 0–1, higher = more democratic |
| Gini | WB Gini index, latest year 2010–2020 |
| Fossil fuel assets, 1995 | oil + natural gas + coal subsoil assets (CWON), trillion real 2019 US$ |
| Land area | million km², 2020 |
| GDP per capita | current US$, 2020 (WB WDI) |

Fossil-fuel wealth is measured by subsoil assets rather than rents. 1995 rents (% of GDP) were dropped: they are noisy and move with fuel prices. They are still computed and saved in `output/data/kitchen_sink_inputs.csv`. A fuel missing from the assets data counts as zero when the country reports either of the other two. New Zealand has no WB Gini, so it uses the OECD figure (31.8). Earlier versions also included the MAC curve coefficient *a* and rents; dropping them adds seven countries to the Dolphin sample. Earlier versions also included population share and own CSCC together.

**Standardised coefficients (robust SE), full sample:**

| | Dolphin (2020): CSCC | Dolphin (2020): pop | OECD rate (2021): CSCC | OECD rate (2021): pop | EPS climate (2020): CSCC | EPS climate (2020): pop |
|---|---|---|---|---|---|---|
| CSCC, spec 2 | −0.13\*\* (0.06) | | −0.13\*\* (0.06) | | +0.14 (0.09) | |
| Population share | | +0.01 (0.03) | | −0.00 (0.06) | | +0.21\*\* (0.09) |
| Corruption | −0.10 (0.09) | −0.09 (0.09) | −0.36\*\*\* (0.12) | −0.33\*\*\* (0.12) | −0.01 (0.21) | −0.01 (0.22) |
| Democracy | +0.18\*\*\* (0.07) | +0.18\*\*\* (0.06) | +0.06 (0.10) | +0.09 (0.10) | −0.09 (0.18) | +0.05 (0.24) |
| Gini | −0.13\*\* (0.05) | −0.14\*\* (0.06) | −0.19\*\*\* (0.06) | −0.21\*\*\* (0.07) | −0.28\*\* (0.12) | −0.25\*\* (0.11) |
| Fossil fuel assets, 1995 | +0.03 (0.10) | +0.00 (0.09) | +0.10 (0.08) | +0.06 (0.10) | −0.05 (0.13) | +0.00 (0.11) |
| Land area | −0.03 (0.07) | −0.09 (0.08) | −0.26\*\*\* (0.10) | −0.29\*\*\* (0.09) | −0.21\*\* (0.10) | −0.19\* (0.10) |
| GDP per capita | +0.41\*\* (0.20) | +0.38\*\* (0.19) | +0.35\*\*\* (0.12) | +0.32\*\*\* (0.12) | +0.50\*\*\* (0.16) | +0.52\*\*\* (0.17) |
| n | 132 | 132 | 71 | 71 | 40 | 40 |
| R² | 0.43 | 0.42 | 0.73 | 0.72 | 0.49 | 0.50 |
| Outcome SD | $10.7/t | $10.7/t | €38.9/t | €38.9/t | 1.07 points | 1.07 points |

\* p < 0.1, \*\* p < 0.05, \*\*\* p < 0.01.

**Without the US, China and India** (n = 129, 68, 37), democracy (Dolphin), corruption (OECD), Gini, land area (OECD, EPS) and GDP per capita keep their signs and significance in both versions (Gini on EPS and GDP per capita on the Dolphin price with CSCC weaken to p < 0.1). The spec 2 CSCC coefficients on the two prices become insignificant (−0.05, +0.02), while the one on EPS turns significant (+0.34, p < 0.05). Population share stays insignificant for the prices (−0.00, −0.06) and positive for EPS (+0.34, p < 0.05).

**Positive carbon prices only.** The model is re-estimated on the two carbon prices after dropping countries with a zero price (samples `positive_price` and `positive_price_no_us_chn_ind`; EPS isn't filtered). This drops 90 of 132 countries from the Dolphin sample, leaving 42, mostly European plus a few large emitters such as Canada, China, Japan, Korea, Mexico, South Africa and the US. It drops 4 of 71 from the OECD sample.

| | Dolphin, price > 0: CSCC | Dolphin, price > 0: pop | OECD, price > 0: CSCC | OECD, price > 0: pop |
|---|---|---|---|---|
| CSCC, spec 2 | −0.66\*\* (0.27) | | −0.14\*\* (0.06) | |
| Population share | | −0.03 (0.14) | | −0.01 (0.06) |
| Corruption | −0.32\* (0.17) | −0.23 (0.17) | −0.36\*\*\* (0.13) | −0.32\*\*\* (0.12) |
| Democracy | +0.05 (0.10) | +0.02 (0.15) | +0.03 (0.10) | +0.05 (0.10) |
| Gini | −0.36\*\* (0.14) | −0.28\* (0.14) | −0.18\*\*\* (0.06) | −0.20\*\*\* (0.07) |
| Fossil fuel assets, 1995 | +0.64\*\* (0.33) | +0.25 (0.31) | +0.13\* (0.08) | +0.08 (0.10) |
| Land area | +0.04 (0.09) | −0.23 (0.20) | −0.30\*\*\* (0.10) | −0.33\*\*\* (0.09) |
| GDP per capita | +0.10 (0.17) | +0.11 (0.18) | +0.36\*\*\* (0.12) | +0.33\*\*\* (0.12) |
| n | 42 | 42 | 67 | 67 |
| R² | 0.38 | 0.28 | 0.72 | 0.71 |
| Outcome SD | $15.2/t | $15.2/t | €38.6/t | €38.6/t |

Without the US, China and India (n = 40, 64), the Dolphin positive-price CSCC coefficient becomes insignificant (−0.15) and population share turns significantly negative (−0.23, p < 0.05). Gini (−0.33 to −0.37, p < 0.05) and assets (+0.42 to +0.45, p < 0.05) are significant in both versions. The OECD results are unchanged.

**Findings:**
- **Income is the strongest predictor.** A 1 SD increase in GDP per capita goes with a 0.3–0.5 SD higher outcome (about $4/t, €13/t and 0.5 EPS points), with either size measure and with or without the US, China and India. Among countries with a positive Dolphin price, though, income doesn't predict the level (+0.10): it mainly predicts *whether* a country prices carbon (section 10b).
- **Inequality lowers carbon prices with income controlled.** Gini is significant on all three outcomes (−0.13 to −0.28 SD) and among positive prices, with either size measure and with or without the US, China and India.
- **Democracy and corruption split the institutional effect.** The two correlate −0.71. Democracy carries the Dolphin price (+0.18 SD, p < 0.01), where most of the variation is whether a country prices at all, and corruption becomes insignificant there (−0.09 to −0.10, down from −0.20 to −0.21 without democracy). Corruption carries the OECD rate (−0.33 to −0.36 SD, p < 0.01), a sample of mostly pricing countries where democracy adds nothing (+0.06 to +0.09). Neither predicts EPS.
- **Own CSCC is negative for both prices, but only because of the US, China and India.** Those three have the highest spec 2 CSCCs ($214, $80 and $47/t) and low or zero carbon prices. Without them, the CSCC coefficients on the prices are insignificant. This is consistent with section 5. On EPS, own CSCC is positive (+0.14, insignificant; +0.34, p < 0.05, without the three, on 37 observations).
- **Population doesn't predict carbon prices but does predict EPS.** Population share is ≈ 0 for both prices in the full sample and +0.21 to +0.34 SD (p < 0.05) for EPS. The EPS effect comes from non-price support, not the CO2 tax or ETS scores, and it appears only with the controls in (section 6a). Larger land area goes with a lower OECD rate and EPS score (−0.19 to −0.29 SD) in both versions.
- **1995 fossil-fuel assets don't predict carbon pricing or stringency.** The full-sample coefficients range from −0.05 to +0.10, all insignificant. The one significant result, +0.64 among positive Dolphin prices with CSCC (+0.25, insignificant, with population share), is Norway: it has large reserves and the highest Dolphin price ($66/t), and without it the coefficient falls to 0.17 (p = 0.42). The OECD positive-price coefficients (+0.13, p < 0.1, and +0.08, insignificant) turn negative without Russia.

**Sensitivity: interactions.** Spec `interactions` adds corruption × assets and Gini × assets (each the standardised product of the standardised terms, so main effects are at the mean of the terms they interact with). The most consistent interaction is Gini × assets for the full-sample Dolphin price: +0.08 (p < 0.1 or better) with CSCC, with or without the US, China and India, and +0.08 (p < 0.1) with population share only without them. That is a floor effect: 68% of the Dolphin sample prices at zero, including 86% of the more-unequal half, so assets have nothing to lower there. Among positive Dolphin prices no interaction is significant at p < 0.05 (corruption × assets is −0.27, p = 0.05, with CSCC without the US, China and India). For EPS, corruption × assets is −0.37 (p < 0.05) with CSCC and −0.51 (p < 0.01) with population share, only without the US, China and India (n = 37). For the OECD rate, corruption × assets is +0.14 to +0.15 (p < 0.05) with population share only. Adding the interactions leaves GDP per capita, democracy (Dolphin), corruption (OECD), Gini (both prices) and land area (OECD) with the same signs and significance. The spec 2 CSCC coefficients become insignificant everywhere except among positive Dolphin prices (−0.84, p < 0.01) and EPS without the US, China and India (+0.32, p < 0.05).

**Sensitivity: local air pollution stringency.** Spec `local_air` adds `eps_local_air` (section 6), the EPS score for NOx/SOx taxes and NOx/SOx/PM/diesel sulphur limits. These pollutants do their damage mostly at home, so a country gets all the benefit of controlling them. With the index as a control, the size and CSCC coefficients compare countries that are equally strict on local pollution, which holds fixed how willing a country is to regulate the environment in general. Climate policy should differ from local policy only through the free-riding problem. The index exists only for the 40 EPS countries, so the Dolphin and OECD samples shrink to 40 each (37 without the US, China and India). The main spec on those same countries is shown for comparison.

| | Dolphin: CSCC | Dolphin: pop | OECD rate: CSCC | OECD rate: pop | EPS climate: CSCC | EPS climate: pop |
|---|---|---|---|---|---|---|
| Local air stringency | +0.30\*\* (0.15) | +0.27\* (0.14) | +0.14 (0.11) | +0.13 (0.11) | +0.39\*\* (0.18) | +0.39\*\* (0.17) |
| CSCC, spec 2 / pop share | −0.25\*\* (0.12) | −0.10\* (0.06) | −0.20\*\*\* (0.07) | −0.23\*\*\* (0.07) | +0.06 (0.08) | +0.14\* (0.08) |
| *same, main spec, same sample* | −0.19\* | −0.06 | −0.17\*\* | −0.21\*\*\* | +0.14 | +0.21\*\* |
| Gini | −0.12 (0.10) | −0.18 (0.11) | −0.17\* (0.10) | −0.21\*\* (0.09) | −0.16 (0.11) | −0.15 (0.10) |
| *same, main spec, same sample* | −0.22\*\* | −0.25\*\* | −0.21\*\* | −0.25\*\*\* | −0.28\*\* | −0.25\*\* |
| GDP per capita | +0.14 (0.20) | +0.11 (0.18) | +0.36\*\* (0.15) | +0.33\*\* (0.14) | +0.56\*\*\* (0.16) | +0.57\*\*\* (0.16) |
| n | 40 | 40 | 40 | 40 | 40 | 40 |
| R² | 0.38 | 0.35 | 0.70 | 0.70 | 0.60 | 0.61 |

- **Local stringency predicts climate stringency, but not the OECD rate.** It is +0.27 to +0.39 SD on the Dolphin price and EPS climate (p < 0.1 or better), and a smaller, insignificant +0.13 to +0.14 on the OECD rate, whose sample is almost all carbon pricers.
- **The CSCC result doesn't come from general environmental preferences.** Holding local stringency fixed, own CSCC is if anything more negative for the two prices (Dolphin −0.19 → −0.25, OECD −0.17 → −0.20), and population share is significantly negative for both (−0.10 and −0.23, against −0.06 and −0.21 in the main spec). On EPS climate the positive size coefficients shrink (CSCC +0.14 → +0.06, population +0.21 → +0.14).
- **Part of the inequality effect is general stringency.** Gini loses a third to a half of its coefficient on the Dolphin price and on EPS climate and becomes insignificant there. It stays significant for the OECD rate. Income barely moves.
- **Without the US, China and India** (n = 37 each), local stringency is +0.28 to +0.32 on the Dolphin price (p < 0.1), +0.35 to +0.40 on EPS climate (p < 0.05) and +0.15 to +0.16 (insignificant) on the OECD rate. The CSCC coefficients are all insignificant (Dolphin −0.18, OECD −0.08, EPS +0.22, which was +0.34\*\* in the main spec on this sample). Population share stays positive for EPS (+0.31, p < 0.05). Democracy becomes significant on the Dolphin price (+0.33 to +0.45, p < 0.1 or better).
- **Positive carbon prices only** (Dolphin n = 33): local stringency is +0.28 (p < 0.1) with CSCC, and the CSCC coefficient is −0.89 (p < 0.01).
- **Caveat: the local index has little spread within the EU.** EU emission standards are harmonised, so 13 of the 40 countries score exactly 2.75, and most of the remaining variation comes from the 11 countries with NOx or SOx taxes. The index is correlated 0.52 with `eps_climate` and 0.78 with the headline EPS.

**Sensitivity: ambient air quality standards.** Spec `local_aqs` measures local environmental stringency a second way, by how strict each country's legal limits on outdoor concentrations are. `generate_local_air_standards.py` takes the WHO Air Quality Standards database (3rd edition, January 2026; one cross-section, 137 countries with at least one standard) and compares each standard with the WHO guideline for the same pollutant and averaging time, as ln(standard / guideline). A pollutant's gap is the mean over the averaging times the country sets. `aqs_local` is minus the mean gap over CO, NO2, PM10 and PM2.5, the pollutants whose damage is mostly at home, so 0 means at the WHO guidelines and higher is stricter. (`aqs_all` also includes O3 and SO2.) A missing standard is skipped, not counted as lax. Benzene and black carbon aren't in the database.

| | Dolphin: CSCC | Dolphin: pop | OECD rate: CSCC | OECD rate: pop | EPS climate: CSCC | EPS climate: pop |
|---|---|---|---|---|---|---|
| AQS stringency | +0.10 (0.12) | +0.11 (0.12) | −0.10 (0.07) | −0.07 (0.07) | −0.08 (0.18) | −0.09 (0.16) |
| CSCC, spec 2 / pop share | −0.12\*\* (0.06) | +0.02 (0.04) | −0.16\*\*\* (0.05) | −0.02 (0.06) | +0.11 (0.10) | +0.20\*\* (0.09) |
| *same, main spec, same sample* | −0.13\*\* | +0.01 | −0.14\*\* | −0.01 | +0.14 | +0.21\*\* |
| n | 102 | 102 | 65 | 65 | 40 | 40 |

- **The AQS index doesn't predict carbon pricing or climate stringency,** and adding it moves the size coefficients by at most 0.03. Without the US, China and India the result is the same.
- **Positive Dolphin prices** (n = 41): AQS stringency is +0.20 to +0.38 (insignificant), and the CSCC coefficient goes from −0.67\*\* in the main spec on the same countries to −0.40 (insignificant). Norway, which has both the strictest standards and the highest price, carries the positive AQS coefficient: without it, it falls to +0.03 to +0.12.
- **The standards measure something other than the EPS local index.** Across the 40 EPS countries, the two rank-correlate −0.36, and `aqs_local` is uncorrelated with `eps_climate` (0.01). Across the 102 Dolphin countries it is uncorrelated with GDP per capita, democracy and corruption (|ρ| ≤ 0.15). Norway, Israel and New Zealand are at or close to the WHO guidelines. Japan, Chile, Brazil, China and the US have the laxest standards in the EPS sample, even though Japan, Korea and the US score high on the EPS local index.
- **Caveats.** These are legal limits, not enforcement or air quality. EU members share one set of limit values (−0.71; 19 of the 40 EPS countries, Sweden is a little stricter). Missing standards are skipped, so countries that set few (Canada has two of the four pollutants) are scored on those only. The CO standards of India and Indonesia are stricter than the WHO guideline, which makes them look stricter overall than their PM and NO2 limits alone would.

**Sensitivity: trade openness.** Carbon leakage runs through trade: a country that prices carbon alone loses more output and emissions to unpriced competitors the more open it is, so openness should lower unilateral carbon prices. Spec `trade` adds `real_open`, *real openness* (Alcalá & Ciccone 2004): exports plus imports of goods and services in US$ as a % of GDP in PPP $, from the World Bank (`NE.TRD.GNFS.ZS` × `NY.GDP.MKTP.CD` / `NY.GDP.MKTP.PP.CD`), averaged over 2015–2019 because 2020 trade was distorted by COVID. Nominal trade/GDP overstates openness in poor countries, where non-traded goods are cheap, and deflating by PPP GDP removes that. India, Indonesia and Brazil are the least open (13–16%) and Luxembourg and Ireland the most (346%, 212%; median 57% in the EPS sample). Spec `trade_log` uses its log, which damps those two. Burundi, Jamaica, Jordan, Liberia and Nigeria have no 2015–2019 trade data, so the Dolphin sample falls from 132 to 127 and the OECD sample from 71 to 69. (Nominal trade/GDP, `trade_open`, is still saved in `kitchen_sink_inputs.csv`.)

| | Dolphin: CSCC | Dolphin: pop | OECD rate: CSCC | OECD rate: pop | EPS climate: CSCC | EPS climate: pop |
|---|---|---|---|---|---|---|
| Real openness | −0.31 | −0.23 | +0.12 | +0.18 | −0.35 | −0.35\* |
| CSCC, spec 2 / pop share | −0.19\*\* | −0.00 | −0.11 | +0.00 | +0.06 | +0.17\* |
| *same, main spec* | −0.13\*\* | +0.01 | −0.13\*\* | −0.00 | +0.14 | +0.21\*\* |
| GDP per capita | +0.67\*\* | +0.57\*\* | +0.22 | +0.15 | +0.84\*\*\* | +0.84\*\*\* |
| *same, main spec* | +0.41\*\* | +0.38\*\* | +0.35\*\*\* | +0.32\*\*\* | +0.50\*\*\* | +0.52\*\*\* |
| n | 127 | 127 | 69 | 69 | 40 | 40 |

- **Openness goes with lower climate stringency, not a lower OECD rate.** Real openness is −0.23 to −0.31 on the Dolphin price (insignificant) and −0.35 on EPS climate (p < 0.1 with population share only). On the OECD rate, a sample of mostly pricing countries, it is small, positive and insignificant (+0.12 to +0.18). Without the US, China and India the signs are the same and nothing is significant.
- **Among positive Dolphin prices it is large:** −0.53 to −0.65 (p < 0.1 or better), and −0.83 to −0.85 (p < 0.01) without the US, China and India, where population share also turns more negative (−0.23\*\* → −0.42\*\*\*).
- **The CSCC coefficient on the Dolphin price grows** (−0.13 → −0.19, p < 0.05; −0.66 → −0.77 among positive prices). On EPS climate the size coefficients shrink (CSCC +0.14 → +0.06, population +0.21\*\* → +0.17\*).
- **It works through income.** Real openness correlates 0.79 with GDP per capita in the EPS sample (rich countries have both high trade and high price levels), so adding it pushes the income coefficient up (EPS +0.50 → +0.84) and the two partly offset. On the OECD rate income loses significance. Gini, land area and corruption keep their signs and significance.
- **Caveat: Luxembourg and Ireland.** The level is heavy-tailed, and the positive-price results lean on them. Section 6b (B2) has the log version and a version without the two.

**Caveats:**
- **The EPS regression has 8 parameters on 40 observations** (10 with interactions), so its coefficients are imprecise.
- **The Dolphin price is zero for most countries,** so the full-sample OLS mixes whether a country prices carbon at all with how much. Section 10b models the two separately.
- GDP per capita, corruption, democracy and Gini are strongly correlated (corruption correlates −0.71 with GDP per capita and −0.71 with democracy in the Dolphin sample, and more strongly in the smaller OECD and EPS samples), so their separate coefficients are imprecise.
- Regressors are in levels, so heavy-tailed ones (land area, assets, population, GDP per capita) are driven by a few countries, as the Norway and Russia results show.

### 10b. Tobit vs double hurdle for the Dolphin price

Two thirds of countries have a zero Dolphin price, so `regress_dolphin_hurdle.py` fits two models built for zero-heavy outcomes on the kitchen-sink regressors (again once with own CSCC and once with population share), by maximum likelihood with robust (sandwich) SEs:

- **Tobit:** one latent price drives both margins, price = max(0, Xβ + ε). Each regressor has one coefficient for whether a country prices carbon and how high.
- **Cragg double hurdle:** a probit for whether the price is positive, plus a truncated normal regression for the price given that it is positive, with separate coefficients. Tobit is the special case in which the probit coefficients equal β/σ, so a likelihood-ratio test of Tobit against the hurdle (df = number of probit coefficients) tests whether one process drives both.

Regressors are standardised. The price is divided by its SD ($10.7/t) but not centred, so zero stays the censoring point. Effects are reported as average marginal effects (AMEs, delta-method SEs). The main spec has the seven main effects; as in section 10, a sensitivity spec adds the two interactions.

**Likelihood-ratio tests: Tobit is rejected in every spec.**

| Spec | Sample | n (positive) | LR, CSCC | p, CSCC | LR, pop | p, pop | df |
|---|---|---|---|---|---|---|---|
| Main effects | full | 132 (42) | 32.7 | 0.0001 | 29.3 | 0.0003 | 8 |
| Main effects | without US, China, India | 129 (40) | 19.0 | 0.015 | 19.3 | 0.013 | 8 |
| With interactions | full | 132 (42) | 44.6 | < 0.0001 | 41.7 | < 0.0001 | 10 |
| With interactions | without US, China, India | 129 (40) | 28.7 | 0.001 | 29.6 | 0.001 | 10 |

**Average marginal effects, main effects spec, full sample (robust SE):**

| | Tobit: E[price] (SD), CSCC | Tobit: pop | Hurdle: P(price > 0), CSCC | Hurdle: P(price > 0), pop | Hurdle: E[price \| price > 0] (SD), CSCC | Hurdle: E[price \| price > 0], pop |
|---|---|---|---|---|---|---|
| CSCC, spec 2 | −0.03 (0.04) | | +0.16\*\* (0.08) | | −0.84\*\* (0.42) | |
| Population share | | +0.08 (0.05) | | +0.04 (0.03) | | −2.32\*\* (1.02) |
| Corruption | −0.18\*\* (0.08) | −0.16\*\* (0.07) | −0.03 (0.03) | −0.04 (0.04) | −0.69 (0.64) | −0.74 (0.64) |
| Democracy | +0.23\*\* (0.10) | +0.27\*\*\* (0.09) | +0.13\*\*\* (0.04) | +0.12\*\*\* (0.03) | +1.11 (0.80) | +0.83 (0.74) |
| Gini | −0.13\*\* (0.06) | −0.13\*\* (0.06) | −0.03 (0.03) | −0.03 (0.03) | −0.54\*\* (0.24) | −0.45\* (0.25) |
| Fossil fuel assets, 1995 | +0.05 (0.07) | +0.05 (0.07) | −0.00 (0.03) | +0.00 (0.03) | +0.66\*\*\* (0.20) | +0.61\*\*\* (0.21) |
| Land area | +0.02 (0.06) | −0.04 (0.06) | −0.03 (0.05) | −0.00 (0.04) | +0.03 (0.09) | −0.04 (0.09) |
| GDP per capita | +0.10 (0.07) | +0.10 (0.07) | +0.10\* (0.05) | +0.11\*\* (0.05) | −0.03 (0.14) | −0.05 (0.14) |
| n | 132 | 132 | 132 | 132 | 42 | 42 |

The participation columns are the change in the probability of pricing carbon per 1 SD of the regressor (e.g. +0.13 = 13 percentage points). The other columns are in SDs of the price.

**Findings:**
- **Whether a country prices carbon and how much are different processes.** The LR test rejects Tobit at p < 0.02 in all eight specs, so a single latent price is the wrong model. Tobit's coefficients average two margins that respond to different things.
- **Participation is about democracy.** A 1 SD increase in democracy raises the probability of pricing carbon by 12–14 percentage points (p < 0.01), with either size measure and with or without the US, China and India. With democracy controlled, corruption has no participation effect (−0.02 to −0.04; it was −0.12, p < 0.01, without democracy). GDP per capita is weaker (+0.08 to +0.11; p < 0.05 with population share, insignificant or p < 0.1 with CSCC).
- **Own CSCC doesn't predict participation.** The spec 2 CSCC AME is +0.16 (p < 0.05), driven by the US and China, which have high CSCCs and (sub-national or national) carbon prices. Without the US, China and India it is +0.06 (insignificant). Population share has no participation effect (+0.03 to +0.04).
- **Nothing institutional predicts the price level among pricers.** Corruption (about −0.7 to −0.8 SD) and democracy (+0.8 to +1.1 SD) are both insignificant once they are in together, and Gini is negative (−0.45 to −0.60, p < 0.1 or better). The asset effect on the price level (+0.61 to +0.68, p < 0.01) is Norway again: without it, about −0.4 (p ≈ 0.75) in both versions.
- **The intensity stage is poorly identified.** It has 40–42 observations, and prices are very right-skewed (Norway, Sweden and Finland are above $55/t). The truncated model therefore fits them as the far tail of a latent price centred well below zero, which inflates its marginal effects. The size measures are significantly negative in the full sample (CSCC −0.84, population share −2.32 SD) but insignificant without the US, China and India (−0.07, −0.38). With so few observations this instability, like the positive-price OLS, shouldn't be read as evidence.
- **Sensitivity: interactions.** Adding the two interactions doesn't change this, and Tobit is still rejected (p ≤ 0.002).

## 11. Timing of carbon price adoption

Section 10b found that the clearest signal is in *whether* a country prices carbon. The cross-sections use one year, so a time-invariant regressor like own CSCC has one observation per country however many years are pooled. The timing of adoption adds information instead. `regress_carbon_price_adoption.py` models *when* countries first adopt a positive Dolphin price, using 35 years of timing variation → `output/regressions/carbon_price_adoption_hazard.csv`.

`generate_policy_panel.py` builds the country-year panel it uses → `output/data/policy_panel.csv`:
- the Dolphin price, annual 1989–2024;
- log GDP per capita (constant 2015 US$), V-Dem corruption and V-Dem electoral democracy;
- EU membership and EU ETS coverage (EU members from 2005; Norway, Iceland and Liechtenstein from 2008);
- the time-invariant kitchen-sink characteristics and own CSCC (all four specs).

**Method:**
- **Discrete-time hazard.** Each country is at risk from 1990 until its first year with a positive Dolphin price; that year is the event and later years are dropped.
- **Complementary log-log GLM.** This is the discrete-time analogue of a Cox proportional hazards model, so exp(coef) is a hazard ratio: the proportional change in the yearly adoption probability per 1 SD of the regressor. Standard errors are clustered by country.
- **Regressors.** Slim: one size measure, log GDP per capita (t−1), corruption (t−1) and democracy (t−1). Full adds Gini, 1995 fossil assets and land area. As in section 10, the size measure is either own CSCC (each of specs 1–4, size `cscc`) or population share (size `pop`), never both. All are standardised, and every model includes a cubic in calendar time (the baseline hazard) and an EU ETS coverage dummy.
- **Samples.** 19 of the 45 adoptions are EU members in 2005, which came with the EU ETS rather than a national decision. The non-EU samples drop ever-EU members (the UK included), leaving 19 adoptions: Norway 1991, Canada 2007, Switzerland and Iceland 2008, the US 2009, New Zealand 2010, Ukraine 2011, Japan and Australia 2012, China 2013, Kazakhstan and Mexico 2014, Korea 2015, Chile and Colombia 2017, Argentina 2018, Singapore and South Africa 2019, Uruguay 2022 and Indonesia 2023.

**Hazard ratios, size = own CSCC (spec 2):**

| | Slim: all | Slim: non-EU | Slim: non-EU, no US/CHN/IND | Full: all | Full: non-EU | Full: non-EU, no US/CHN/IND |
|---|---|---|---|---|---|---|
| CSCC, spec 2 | 1.09\* | 1.14\*\* | 1.21 | 1.06 | 1.11 | 1.16 |
| Log GDP per capita (t−1) | 4.38\*\*\* | 7.84\*\*\* | 8.96\*\*\* | 3.48\*\* | 6.34\*\*\* | 8.30\*\*\* |
| Corruption (t−1) | 1.19 | 1.77 | 2.12\* | 1.14 | 1.66 | 2.47\* |
| Democracy (t−1) | 2.86\*\*\* | 3.00\*\*\* | 4.13\*\*\* | 3.29\* | 3.03 | 6.26\*\*\* |
| Gini | | | | 0.53 | 0.61 | 0.58 |
| Fossil fuel assets, 1995 | | | | 1.11 | 1.07 | 1.45 |
| Land area | | | | 1.15 | 1.18 | 0.91 |
| Countries | 162 | 136 | 133 | 131 | 106 | 103 |
| Adoptions | 45 | 19 | 17 | 44 | 19 | 17 |

**Hazard ratios, size = population share:**

| | Slim: all | Slim: non-EU | Slim: non-EU, no US/CHN/IND | Full: all | Full: non-EU | Full: non-EU, no US/CHN/IND |
|---|---|---|---|---|---|---|
| Population share | 1.59\*\*\* | 1.94\*\*\* | 1.44\* | 1.41 | 1.78\*\* | 1.40\*\* |
| Log GDP per capita (t−1) | 5.53\*\*\* | 13.04\*\*\* | 10.13\*\*\* | 4.47\*\*\* | 10.52\*\*\* | 9.84\*\*\* |
| Corruption (t−1) | 1.21 | 2.07\* | 1.74 | 1.19 | 2.00 | 2.20 |
| Democracy (t−1) | 2.97\*\*\* | 3.42\*\*\* | 3.46\*\*\* | 3.18\* | 3.31\*\* | 5.56\*\*\* |
| Gini | | | | 0.58 | 0.69 | 0.58 |
| Fossil fuel assets, 1995 | | | | 1.07 | 1.09 | 1.42 |
| Land area | | | | 1.11 | 1.08 | 0.89 |
| Countries | 162 | 136 | 133 | 131 | 106 | 103 |
| Adoptions | 45 | 19 | 17 | 44 | 19 | 17 |

A hazard ratio above 1 means earlier adoption (e.g. 2.86 = the yearly adoption probability is 2.86× higher per 1 SD).

**Own CSCC hazard ratio, all four specs:**

| Covariates | Sample | Spec 1 | Spec 2 | Spec 3 | Spec 4 |
|---|---|---|---|---|---|
| Slim | all | 1.07 | 1.09\* | 0.96 | 1.30 |
| Slim | non-EU | 1.09 | 1.14\*\* | 0.96 | 1.50\* |
| Slim | non-EU, no US/CHN/IND | 0.72 | 1.21 | 0.73 | 0.90 |
| Full | all | 0.97 | 1.06 | 0.87 | 1.16 |
| Full | non-EU | 0.99 | 1.11 | 0.86 | 1.31 |
| Full | non-EU, no US/CHN/IND | 0.80 | 1.16 | 0.79 | 1.03 |

**Findings:**
- **Income drives adoption timing.** 1 SD higher GDP per capita multiplies the yearly adoption probability by 3.4–13 (p < 0.05) in every sample, size measure and covariate set. Rich countries adopt carbon pricing first. The ratios are larger than without democracy (2.8–5.7), because income and democracy pull in the same direction while corruption, which correlates negatively with both, now carries an HR above 1.
- **Democracies adopt earlier.** 1 SD higher democracy multiplies the yearly adoption probability by 2.9–6.3, significant (p < 0.1 or better) everywhere except the full CSCC model on non-EU countries (3.03, insignificant). This matches section 10b, where democracy is the only robust predictor of pricing at all.
- **Corruption no longer delays adoption.** It had HR 0.53 (p < 0.1) without democracy. With democracy controlled it is 1.1–2.5 and mostly insignificant (p < 0.1 in three of twelve models). Corruption's earlier effect was democracy's.
- **Own CSCC doesn't speed adoption.** Spec 2 (HR 1.06–1.21) is significant only in the slim model with the US and China included, both early large adopters with high spec 2 CSCCs. Across specs, the only other significant ratio is spec 4 in the slim non-EU model (1.50, p < 0.1). With population share out of the model, specs 1 and 3 no longer show higher-CSCC countries adopting *later* in the full model (0.79–0.99, insignificant): that earlier result came from including CSCC and population together.
- **More populous countries adopt earlier** (population share HR 1.4–1.9, p < 0.1 or better, in every sample and covariate set except the full model on all countries, 1.41, p = 0.11) once income is controlled. Land area is not significant (0.89–1.18). That is consistent with section 3's finding that larger countries have more climate policies, and the opposite of a free-rider story in which small countries hold back. 1995 fossil assets and Gini are insignificant.

**Caveats:**
- **Only 17–19 adoptions outside the EU,** with 4–7 regressors plus the time cubic, so the non-EU full models are thin.
- **Adoption is any positive Dolphin price,** including sub-national schemes (RGGI for the US, provincial schemes for Canada, pilot ETSs for China) and very low coverage. The adoption year therefore marks a country's first carbon price, however small.
- The Gini, land area and population share regressors are measured around 2020, after many adoptions.

## 12. Subsidies vs taxes

The subsidy / tax substitution mechanism makes two testable predictions, which an instrument-neutral collective action model does not:
1. **Larger countries tilt toward subsidies:** the subsidy share σ_i = s_i / (s_i + T_i) rises with size.
2. **Higher-damage countries subsidize more but don't tax more,** consistent with substitution T_i = γ_i − s_i.

`slides_subsidy_tax/make_slides.py` builds the deck's evidence frames (Pipeline): prediction 1, the damage gradients of subsidies (EPS) and taxes (Dolphin & Merkle price, all countries and those that price; EPS score as a check), and both gradients holding market size (log GDP) constant. The R&D-to-deployment shift by period (`regress_pred1_periods.py`) and the patent tilt are backup frames in `empirics_backup.tex`. `regress_subsidy_tax_split.py` splits prediction 1 by type of subsidy (section 12b); `regress_pred1_controls.py` adds EU, trade and export carbon controls (12d, 12e).

**Measurement.** The 40 OECD EPS countries, 2020 (section 6).
- s_i: the EPS non-price score `eps_nonprice` (0–6): renewable trading schemes, low-carbon public R&D, solar and wind support.
- T_i: the EPS carbon price score `eps_carbon_price` (0–6): CO2 tax and CO2 trading.
- Size: log population. Damages γ_i: own-country SCC spec 2 (BHM long run, SSP2, RCP6.0), the one spec positive for every EPS country.
- Controls: GDP per capita, Gini, V-Dem corruption, V-Dem democracy, 1995 fossil assets *per capita* and *population density*. These differ from the section 10 kitchen sink, where fossil assets and land area enter in levels: levels scale with country size, the regressor of interest in prediction 1, and absorb part of it.

Standardised OLS coefficients (SD of outcome per SD of regressor), HC1 SEs.

### 12a. Main results (slides)

**Prediction 1.** σ_i has a rank correlation of 0.54 with population (p < 0.001, N = 39; Russia scores 0 on both, so its share is undefined). Coefficient on log population:

| | Raw | Controls | Controls, no US/CHN/IND |
|---|---|---|---|
| Subsidy share σ_i | +0.53\*\*\* (39) | +0.41\*\* (39) | +0.43\*\* (36) |

**Prediction 2.** With controls (N = 40), own damages (spec 2) raise subsidies (+0.29\*\*\*) and lower taxes (−0.17\*\*\*).

**Robustness across size and damages measures.** Prediction 1 uses log population (population share as a check). Prediction 2 uses population share, since damages are linear in population, and own CSCC specs 1–4:

| Outcome | Controls | Log pop. | Pop. share | Spec 1 | Spec 2 | Spec 3 | Spec 4 |
|---|---|---|---|---|---|---|---|
| Subsidy share σ_i | none | +0.53\*\*\* | +0.38\*\*\* | +0.45\*\*\* | +0.33\*\*\* | +0.39\*\*\* | +0.41\*\*\* |
| | controls | +0.41\*\* | +0.07 | +0.23 | +0.26\*\*\* | +0.17 | +0.12 |
| | controls, no US/CHN/IND | +0.43\*\* | +0.64\*\*\* | +0.47\*\* | +0.33\* | +0.42\* | +0.27 |
| Subsidies s_i | none | – | +0.13 | +0.22\*\* | +0.24\*\*\* | +0.22\*\*\* | +0.21\* |
| | controls | – | +0.28 | +0.32\*\*\* | +0.29\*\*\* | +0.31\*\*\* | +0.26\*\* |
| | controls, no US/CHN/IND | – | +0.32\* | +0.08 | +0.20 | +0.05 | +0.19 |
| Taxes T_i | none | – | −0.34\*\*\* | −0.37\*\*\* | −0.27\*\* | −0.31\*\*\* | −0.25 |
| | controls | – | +0.04 | −0.09 | −0.17\*\*\* | −0.05 | +0.02 |
| | controls, no US/CHN/IND | – | −0.11 | −0.17 | −0.06 | −0.16 | −0.01 |

- **Prediction 1 holds** in log population with and without controls and without the three largest countries. In population share it holds without controls and without the big three, but not with controls on the full sample (+0.07).
- **Prediction 2 holds with spec 2** (subsidies up, taxes down, both p < 0.01 with controls). Subsidies rise with own damages in every spec on the full sample; the tax side is negative everywhere without controls but significant with controls only for spec 2. Without the US, China and India, neither side is significant for the damages specs.

### 12b. R&D vs deployment

The non-price score mixes deployment support, which mostly subsidises installing existing technology, with low-carbon public R&D, the closest EPS instrument to true innovation. If the mechanism is right, the size tilt should be stronger for R&D. `regress_subsidy_tax_split.py` reruns prediction 1 with s_i replaced by one piece at a time, keeping T_i, controls and log population as in 12a → `output/regressions/subsidy_tax_split.csv`:
- **R&D:** `RD_SUB` (0–6).
- **Feed-in:** mean of `FIT_SOLAR` and `FIT_WIND`.
- **Deployment:** feed-in plus renewable trading schemes (`TRADESCH_RENEW`), with `eps_nonprice`'s relative weights.

The share is undefined where a country scores 0 on both pieces, which drops India, Indonesia, Israel and Russia from the R&D share and Brazil and Russia from the deployment shares.

**Coefficient on log population, 2020 (N in brackets):**

| Subsidy measure | Outcome | Raw | Controls | Controls, no US/CHN/IND |
|---|---|---|---|---|
| All non-price (12a) | share | +0.53\*\*\* (39) | +0.41\*\* (39) | +0.43\*\* (36) |
| | level | +0.13 (40) | +0.57\*\*\* (40) | +0.49\*\* (37) |
| R&D | share | +0.24 (36) | **+0.71\*\*\*** (36) | **+0.72\*\*\*** (34) |
| | level | −0.20 (40) | +0.41\*\* (40) | +0.47\*\* (37) |
| Feed-in | share | +0.33\*\* (38) | +0.16 (38) | +0.21 (35) |
| | level | +0.12 (40) | +0.07 (40) | +0.11 (37) |
| Deployment | share | +0.43\*\*\* (38) | +0.22 (38) | +0.22 (35) |
| | level | +0.24 (40) | +0.43\*\* (40) | +0.34 (37) |
| Carbon price T_i | level | −0.53\*\*\* (40) | −0.03 (40) | +0.05 (37) |

**2015–2020 means** (`eps_stringency_2015_2020_mean.csv`): R&D share +0.12 raw, +0.57\*\* with controls (+0.57\*\* without the big three); R&D level −0.30\* raw, +0.23 with controls. Feed-in and deployment shares are insignificant with controls (+0.11 to +0.17).

**IEA RD&D spending.** `RD_SUB` is a 0–6 score. As a continuous check, the script uses IEA low-carbon public energy RD&D (total minus fossil fuels) as % of GDP (section 9). It isn't on the 0–6 scale, so the share is replaced by a **tilt** z(RD&D) − z(T_i), z-scored within the RD&D sample. The EPS measures are rerun on the same countries to separate the measure from the sample. 2020, N = 29:

| Outcome | Raw | Controls |
|---|---|---|
| Low-carbon RD&D, % GDP | −0.04 | +0.43\*\* |
| log low-carbon RD&D, % GDP | −0.05 | +0.48\*\*\* |
| Tilt z(RD&D) − z(T_i) | +0.44\*\*\* | +0.46\*\* |
| Tilt z(log RD&D) − z(T_i) | +0.40\*\* | +0.47\*\* |
| EPS R&D share, same sample | +0.50\*\*\* | +0.64\*\*\* |
| EPS subsidy share σ_i, same sample | +0.53\*\*\* | +0.29 |
| Carbon price T_i, same sample | −0.44\*\*\* | +0.01 |

With RD&D pooled over 2015–2020 (N = 30, adding the US through its 2015 budget), the log RD&D level is +0.41\*\* with controls and the log tilt +0.54\*\*. Without the US they fall to +0.37\*\* and +0.37 (insignificant).

**Findings:**
- **With controls, R&D carries the size tilt.** The R&D share rises +0.71 SD per SD of log population, against +0.41 for the full non-price share and +0.16 to +0.22 (insignificant) for feed-in and deployment. It survives dropping the US, China and India (+0.72) and the 2015–2020 average (+0.57). This is the pattern the mechanism predicts.
- **Without controls, deployment carries it.** The raw R&D share is +0.24 (insignificant), and the R&D level is slightly negative. R&D moves with carbon pricing across countries (correlation 0.56): rich small European countries do both, large middle-income countries do neither. The controls separate the two jointly; no single control does it alone.
- **The R&D result is a log-size effect.** With population share in place of log population, the R&D level coefficient is +0.03 to +0.06 under either control set (insignificant). That is why section 6a, which uses population share and the raw-level controls, finds the non-price effect in deployment rather than R&D. The R&D gradient is between small and mid-sized countries, not driven by the largest.
- **IEA spending confirms it on the IEA sample.** The tilt is +0.44\*\*\* raw and +0.46\*\* with controls. On the same 29 countries, the EPS R&D share keeps its controlled effect (+0.64\*\*\*) while the full subsidy share loses it (+0.29). But this isn't an independent source: RD&D % GDP correlates 0.97 with `RD_SUB`, which the OECD scores from these IEA budgets. It is a continuous version of the same measure.

**Caveats:**
- **The IEA sample misses the largest non-OECD countries.** China, India, Indonesia, Russia and South Africa aren't IEA members, and the US has no RD&D after 2015 (section 9). The largest countries left are Japan, Germany and Brazil.
- **The R&D share loses India and Indonesia,** two of the largest countries in the sample, because they score 0 on both R&D and carbon prices.
- 29–40 countries, mostly OECD, with up to 8 parameters. EPS scores are ordinal policy-design scores, not spending or effective prices.
- Cross-country associations, not causal estimates.

### 12c. Which subsidy drives which result

The subsidy instrument behind each result depends on the prediction, the controls and the size measure:

| Result | Driven by | Numbers |
|---|---|---|
| Prediction 1, subsidy share, no controls | Deployment | deployment share +0.43\*\*\*, R&D share +0.24 |
| Prediction 1, subsidy share, with controls (12a) | R&D | R&D share +0.71\*\*\*, deployment share +0.22 |
| Prediction 2, own damages (spec 2), with controls | Deployment | non-price score +0.29\*\*\*, `RD_SUB` +0.08 |
| Size as population share, not log population (section 6a) | Deployment | R&D level ≈ 0 |
| Size gradient in subsidy levels by 5-year period, with controls (`regress_pred1_periods.py`) | R&D early, deployment late | R&D +0.59\*\*\* in 1991–95, ≈ +0.2 after 2001; deployment rising to +0.56\*\*\* |
| Within deployment | Certificate schemes (`TRADESCH_RENEW`) | feed-in support has no size gradient in any period |

- **Prediction 2 is a deployment result.** Own damages raise certificate schemes and feed-in support, not R&D.
- **Prediction 1 flips with controls.** R&D moves with carbon pricing across countries (correlation 0.56): rich small European countries do both. Once income and the other controls separate them, larger countries do more R&D than their carbon prices predict.
- **The R&D effect is a log-size effect,** a gradient between small and mid-sized countries. In population share the giants dominate, and deployment shows the effect.
- Taken together: larger countries tilt toward R&D relative to carbon pricing once income is held fixed, most strongly in the 1990s. Their deployment lead, mostly certificate quotas, is more recent and is what links subsidies to damages in prediction 2. Since the two predictions rest on different instruments, the slides should show both splits.

### 12d. EU membership

Prediction 1 with an EU dummy added (`regress_pred1_controls.py`). Two versions: EU-27 in 2020 (20 of the 40 EPS countries; the UK left in January 2020) and EU ETS participants (EU-27 + UK, Norway, Iceland; 23 countries). Coefficient on log population, EPS 2020 (dummy's own coefficient in brackets):

| Outcome | Raw | + EU | + ETS | Controls | Controls + EU | Controls + ETS |
|---|---|---|---|---|---|---|
| Subsidy share σ_i | +0.53\*\*\* | +0.44\*\*\* [−0.21] | +0.39\*\* [−0.25] | +0.41\*\* | +0.36\* [−0.20] | +0.33\* [−0.25] |
| R&D share | +0.24 | +0.23 | +0.20 | +0.71\*\*\* | +0.68\*\*\* | +0.63\*\*\* |
| Deployment share | +0.43\*\*\* | +0.39\*\*\* | +0.36\*\* | +0.22 | +0.21 | +0.20 |
| Subsidies s_i | +0.13 | +0.17 | +0.31 | +0.57\*\*\* | +0.58\*\*\* | +0.62\*\*\* |
| Carbon price T_i | −0.53\*\*\* | −0.41\*\*\* [+0.26] | −0.27 [+0.45\*\*] | −0.03 | +0.03 | +0.07 |

Without the US, China and India: subsidy share +0.32\* to +0.40\* with a dummy (with or without controls), R&D share +0.65\*\*\* to +0.70\*\*\* with controls. Counting the UK as EU gives results between the EU and ETS columns (scratch check).

**Within groups**, the gradient is outside the EU:

| Subsidy share on log pop. | Raw | Controls |
|---|---|---|
| EU only (N = 20) | +0.07 | −0.19 |
| Non-EU (N = 19) | +0.56\*\*\* | +0.52 |

- **The subsidy share survives at 10%** (+0.33 to +0.38 with controls); the dummies are negative but insignificant. **The R&D share is robust** (+0.63 to +0.71, p < 0.01).
- **The ETS dummy takes over the raw carbon-price gradient** (+0.45\*\*, size −0.53 → −0.27): without controls, part of why small countries price carbon is that most are in the ETS. With controls the carbon-price gradient is already ≈ 0.
- **2015–2020 means are weaker:** subsidy share +0.33 with controls before any dummy, +0.26 to +0.31 with one (insignificant); R&D share +0.50\*\* to +0.57\*\*.
- **No size gradient within the EU.** EU members are smaller (correlation with log population −0.44) and have a lower subsidy share (0.39 vs 0.63 in 2020). Carbon pricing is set jointly through the ETS and renewables policy by the 2020 targets and state-aid rules, leaving less room for country-by-country instrument choice. The result rests on non-EU countries and the EU-vs-rest contrast. The controlled non-EU estimate has 19 countries and 7 controls.

### 12e. Trade openness and carbon intensity of exports

Two more controls, each added to the 12a controls (`regress_pred1_controls.py`):
- **Trade openness:** exports + imports, % of GDP (`trade_open`), and real openness in US$ over PPP GDP (`real_open`, section 10), 2015–2019 means.
- **Carbon intensity of exports** (`export_ci`): GHG embodied in gross exports over the value of exports, kg CO2e per US$, 2015–2020 mean, logs. Embodied emissions need a multi-regional input-output model, since a country's exports carry emissions from every upstream sector (electricity, steel, chemicals). The OECD's GHG Footprints, built on its ICIO tables, cover all 40 EPS countries (`fetch_export_carbon.py`). Cleanest: Switzerland 0.11, Luxembourg 0.14, Ireland 0.16. Dirtiest: South Africa 1.83, Russia 1.54, Brazil 1.20, India 1.17.
- **Carbon exposure through exports** (`export_ghg_gdp`): the same embodied GHG over GDP, logs. This is roughly intensity × openness.

Coefficient on log population, EPS 2020, controls + the extra control (its own coefficient in brackets):

| Outcome | Controls (12a) | + trade open | + real open | + export CI | + export GHG / GDP | + export CI + trade open |
|---|---|---|---|---|---|---|
| Subsidy share σ_i | +0.41\*\* | +0.24 [−0.25] | +0.22 [−0.36] | +0.41\*\* [−0.09] | +0.04 [−0.45\*\*\*] | +0.23 |
| R&D share | +0.71\*\*\* | +0.56\* | +0.52 | +0.75\*\*\* | +0.51\* | +0.63\*\* |
| Deployment share | +0.22 | +0.07 | +0.03 | +0.22 | −0.15 | +0.04 |
| Subsidies s_i | +0.57\*\*\* | +0.64\*\*\* | +0.65\*\*\* | +0.57\*\*\* [−0.30] | +0.41 | +0.61\*\* |
| Carbon price T_i | −0.03 | −0.08 | −0.02 | −0.03 [−0.42\*] | −0.15 | −0.14 |

Without the US, China and India the pattern is the same (subsidy share +0.32 with trade openness, +0.43\* with export CI, +0.15 with export GHG / GDP; R&D share +0.59\*\* to +0.79\*\*\*).

- **Export carbon intensity doesn't touch prediction 1.** Given the controls it is uncorrelated with log population (partial correlation −0.01): its raw correlation with size (+0.44) runs through GDP per capita (−0.77). On its own it lowers both subsidies and carbon prices (−0.56\*\*\* and −0.38\*\*\* without controls): dirty exporters do less of everything, not a different mix.
- **Openness absorbs the subsidy share, but can't be separated from size.** Given the controls, trade openness has a partial correlation of −0.61 with log population, and export GHG / GDP −0.64 (it is mostly openness once GDP per capita absorbs intensity). Openness's own coefficient is insignificant, so the drop reflects collinearity rather than openness explaining the mix. Export GHG / GDP's significant −0.45 rests on South Africa (σ = 0, highest exposure) and Russia; without them it is −0.23 (p = 0.17), but log population doesn't recover (+0.12).
- **The R&D share and subsidy level hold up best.** The R&D share stays +0.51 to +0.75 (significant except with real openness, +0.52), the subsidy level +0.41 to +0.65 (significant except with export GHG / GDP). The deployment share is insignificant throughout.
- **Openness may be part of the mechanism, not a confounder.** Small economies are open because they are small, and an open economy captures less of the domestic industry and learning that subsidies buy. Controlling for it then removes part of the size effect by construction.

## 13. Total vs per capita damages

Do total climate damages predict climate policy, and do per capita damages predict it once population is netted out? `regress_damages_total_vs_pc.py` → `output/regressions/damages_total_vs_pc.csv` (one row per regression) and `..._diagnostics.csv` (samples, zeros, dropped countries, residual variation in x).

- x = own-country SCC, spec 2 (Ricke et al.; BHM long run, SSP2, RCP6.0), US$/tCO2, levels. Per capita damages a = x / pop (2020 population), so x = a · pop.
- (1) total: y = β_T x + γ'C. (2) per capita: y = β_a x + f(pop) + γ'C, with f = natural cubic spline in log pop (patsy `cr`, df 5, knots at sample quantiles) plus pop in levels. x stays in levels in both; neither x nor y is logged.
- C: GDP per capita, Gini, V-Dem corruption, V-Dem democracy, 1995 fossil assets per capita, population density (the section 12 controls).
- All inputs are one cross-section (damages and controls have no time dimension), so OLS with HC1 SEs, no fixed effects. (1) and (2) use the same sample for each outcome.

| y | Measure | Units, years | Source | N | Zeros |
|---|---|---|---|---|---|
| y1 | Emissions-weighted carbon price, taxes + ETS (`ecp_all_jurCO2_usd_k`) | 2021 US$/tCO2 (per the ECP README; the column suffixes are undocumented), 2020; data run 1990–2024 | Dolphin & Merkle ECP (`input/carbon_pricing/carbon_pricing_dolphin.csv`), the extension of the Dolphin, Pollitt & Newbery (2020) data | 132 | 68% |
| y2 | EPS climate support score (`eps_nonprice`) | 0–6, 2020 | OECD EPS (section 6) | 40 | 7.5% |
| y3 | Low-carbon public energy RD&D (total minus fossil) | % of GDP (PPP), mean of 2015–2020 (adds the US through 2015) | IEA RD&D budgets (section 9) | 31 | 0% |
| y4 | Climate-mitigation (CCM) patents | % of all patent families filed in 2+ offices, 2015–2019, fractional inventor counts | OECD patents (`fetch_patents.py`) | 129 | 14% |

**Main results** (β per US$/tCO2 of x; effect of 1 SD of x, same SD in both columns):

| y | SD x | (1) β_T | 1 SD | (2) β_a | 1 SD | R² (1) / (2) |
|---|---|---|---|---|---|---|
| y1 carbon price | 20.3 | −0.095\*\*\* (0.034) | −$1.9 | −0.116\*\*\* (0.043) | −$2.4 | 0.46 / 0.50 |
| y2 support score | 35.5 | +0.011\*\*\* (0.003) | +0.39 | +0.005 (0.006) | +0.19 | 0.33 / 0.47 |
| y3 RD&D % GDP | 37.8 | +0.00004 (0.00006) | +0.002 | −0.0004 (0.0003) | −0.017 | 0.42 / 0.58 |
| y4 CCM patent share | 20.6 | −0.018 (0.018) | −0.36 pp | +0.015 (0.029) | +0.30 pp | 0.03 / 0.04 |

**Residual variation in x in (2)** (on f(pop), C and a constant): SD falls from 20.3 to 14.2 (y1), 35.5 to 17.9 (y2), 37.8 to 5.8 (y3, R² of x on the controls 0.98) and 20.6 to 14.3 (y4). The top 1% of observations (⌈0.01N⌉ countries) carry 71% (y1) and 70% (y4) of the residual variance (US, Indonesia), 35% for y2 (US) and 36% for y3 (Brazil).

**Robustness** (β_T / β_a):

| | y1 | y2 | y3 | y4 |
|---|---|---|---|---|
| Spline df 3 | −0.095\*\*\* / −0.139\*\*\* | +0.011\*\*\* / +0.009\* | +0.00004 / +0.00005 | −0.018 / +0.012 |
| Spline df 8 | / −0.123\*\*\* | / −0.004 | / +0.0009 | / +0.025 |
| 20 pop bins, own log-pop slopes | / −0.115\*\* | not identified (48 parameters) | not identified | / −0.002 |
| Drop 5 most populous | −0.24 / −0.69 | +0.042 / −0.100 | +0.0005 / +0.0041\*\*\* | −0.079 / +0.197 |
| Drop top 1% by x | −0.12 / −0.67 | +0.018 / −0.091\* | +0.0008\* / +0.0026\* | −0.065 / +0.159 |
| y1 tax only, 2020 | −0.060\*\* / −0.088\*\* | | | |
| y1 total, 2024 | −0.189\*\*\* / −0.255\*\*\* | | | |
| y2 ordered logit (score rounded to integers; log-odds) | | +0.019\*\* / +0.012 | | |

**Findings:**
- **(A) Total damages:** carbon prices fall with total damages and the support score rises with them. Both results rest on the largest countries: dropping the five most populous, or the top 1% by x (the US alone in the EPS sample; the US and China in the Dolphin sample), makes them insignificant. Total damages predict neither green RD&D intensity nor the patent share.
- **(B) Per capita damages, population netted out:** nothing is robust. The negative carbon price coefficient survives the spline variants and population bins, but it is identified from the US and Indonesia (70% of the residual variance in x) and disappears without the largest countries. The support score coefficient is insignificant with df 5 and df 8, significant only at 10% with df 3, and flips sign once the US is dropped. The RD&D coefficient turns positive and significant only once the largest countries are dropped, in a 26-country sample with 14 parameters.
- **There is little per capita variation to identify from.** Once f(pop) and C are partialled out, x keeps 2–50% of its variance, mostly in one or two countries.

**Caveats:** the EPS (40) and IEA (31) samples are mostly OECD and carry up to 17 parameters; 35–36 countries in the Dolphin and patent samples lack a control (mostly Gini or 1995 fossil assets; the diagnostics file lists them); countries with an outcome but no Ricke damages (e.g. Malta, Singapore, Taiwan) never enter. The patent share is noisy for countries with few filings.

## 14. Does the carbon price rise with population?

`plot_carbon_price_population.py` regresses the Dolphin & Merkle emissions-weighted carbon price on a quadratic in log population by OLS (HC1 SEs), with the Lind–Mehlum test for an inverted U → `output/regressions/carbon_price_population.csv`, the slide figure `slides_subsidy_tax/figures/carbon_price_population.pdf` (main specification) and the robustness table `slides_subsidy_tax/figures/carbon_price_population_table.tex`.

- **Price:** `ecp_all_jurCO2_usd_k`, 2021 US$/tCO2, averaged over 2020–24 (the last five years of the data). Taxes **and** emissions trading, so EU ETS membership counts; sub-national schemes count toward their country (the US through RGGI and California, China through its national ETS). Levels, not logs.
- **Three countries recoded from the World Bank.** Comparing Dolphin's national tax coverage with the World Bank Carbon Pricing Dashboard (share of jurisdiction GHG covered, via the CC-BY mirror at datahub.io/climate-and-environment/carbon-pricing) flags three; the rest of Dolphin's national taxes agree with it to about ±20%.
  - **Uruguay:** Dolphin codes the 2022 CO2 tax, which is on gasoline only, as covering 80% of CO2 (16.8% of GHG); the World Bank has 4.5% of GHG. Its price is scaled by 4.5/16.8, keeping Dolphin's rate: the 2020–24 average goes from $81 to $22.
  - **Albania:** a carbon tax since 2008 (US$13/t, 73% of GHG) that Dolphin misses: $9.6.
  - **Liechtenstein:** applies the Swiss CO2 levy (CHF 96/t in 2020–21, 120 from 2022; 72% of GHG) and is in the EU ETS through the EEA; Dolphin has no price: $88.
  - For Albania and Liechtenstein the price is the World Bank rate × GHG coverage, a lower bound on a CO2-weighted price.
- **Sample:** every national jurisdiction in the Dolphin data with World Bank population (2024): 195 countries (Taiwan and the Vatican have no population), 49 with a positive price.
- **Controls:** the section 12 set, 2024 or latest: GDP per capita, V-Dem corruption and democracy, Gini (latest year 2014–24; OECD figure for New Zealand), 1995 fossil assets per person and population density. They enter linearly, standardised; 127 countries have all of them. The figure plots the price net of them (at the sample-mean controls).
- **ETS membership** (robustness control): any ETS price in 2020–24, national, EU or sub-national.

**Main specification: all countries, with controls** (N = 127): Lind–Mehlum p = **0.032**, peak at 18.4 million (95% CI 6.0–57), 70 countries below and 57 above.

**Robustness.** "Slope at top" is the t-statistic of the fitted slope at the most populous country (negative: the price is falling with population there).

| Specification | N | Inverted U, p | Peak, millions (95% CI) | Slope at top, t |
|---|---|---|---|---|
| **Main: all countries, controls** | 127 | **0.032** | 18.4 (6.0–57) | −1.9 |
| Price in 2024 only | 127 | 0.065 | 17.4 (4.5–67) | −1.5 |
| Price weighted by all GHG | 127 | **0.039** | 20.0 (6.0–67) | −1.8 |
| Control for ETS membership | 127 | **0.012** | 10.0 (4.4–23) | −2.4 |
| Positive prices only | 45 | 0.059 | 18.8 (4.3–82) | −1.6 |
| Positive prices only, ETS control | 45 | **0.038** | 15.3 (3.9–60) | −1.9 |
| No controls | 195 | 0.063 | 2.8 (0.5–16) | −2.1 |
| No controls, positive prices only | 49 | 0.72 | — (falling throughout) | −1.6 |
| OECD + BRIICS, controls | 44 | **0.047** | 21.0 (4.1–107) | −2.1 |
| Dolphin prices as published | 127 | **0.035** | 17.1 (5.3–56) | −1.8 |

**Findings:**
- **The carbon price does not rise with population.** In every specification the fitted slope at the most populous country is negative (t between −1.5 and −2.4), and no specification has a U shape.
- **The interior peak is borderline.** With controls it is significant at 5% in most specifications (p = 0.012–0.047), and at about 6% with the 2024 price or positive prices only. It peaks at 10–21 million. Without controls it is p = 0.063 across all countries, and among countries that price carbon the price simply falls with size.
- **Controlling for ETS membership strengthens it** (p = 0.012, peak 10 million): it absorbs the uniform EU ETS price that lifts small and large EU members alike.
- **Fragility (not in the table):** without controls the rising side is mostly microstates that don't price carbon, and with controls it leans on Iceland, which sits well below the fit. Above about 500,000 people the hump is not significant (with controls p = 0.097). The falling side at the top doesn't depend on these.

## 15. Do subsidies rise with population? Spending measures

`regress_subsidy_population.py` regresses every subsidy measure on log population (2020) by OLS with HC1 SEs, without controls and with the slides' six controls (GDP per capita, Gini, V-Dem corruption and democracy, 1995 fossil assets per person, population density; standardised) → `output/regressions/subsidy_population.csv` (one row per outcome × sample × controls, with the countries used). Coefficients are standardised: SDs of the measure per SD of log population.

| Measure | Definition | Countries |
|---|---|---|
| OECD EPS non-price score | Benchmark: the score in section 14's companion figure (0–6, 2020) | 40 |
| OECD EPS R&D score | `RD_SUB`: low-carbon public R&D scored by its size relative to GDP (0–6, 2020) | 40 |
| IEA RD&D | Low-carbon public RD&D, % GDP, mean of 2015 and 2020, logged (`generate_green_spending.py`) | 30 |
| CPL RD&D | Climate Policy Lab low-carbon RD&D, % GDP (PPP), 2015–20 mean, logged: the IEA budgets extended to China, India and South Africa | 33 |
| CAPMF feed-in tariffs | `LEV3_FIT` (0–10), 2015–20 mean, scored from the OECD tariff data. No US or Brazil | 38 |
| IEA spending tracker | Clean energy investment support committed 2020 to Sept 2024, % of 2023 GDP, in levels and log(1 + x). Budget commitments, not outlays | 39 (74 in all) |
| Composites | Mean of the z-scored R&D measure and z-scored log(1 + tracker). Tracker records with R&D-type titles (about 3% of tracker money; 43% of Japan's, 34% of Brazil's) are dropped first so nothing is counted twice | 30–39 |

The IRENA (2020) subsidy estimates cover only the EU-28 as a block, the US, China, Japan and India, so they are not used.

**R&D samples** (`subsidy_population_rd_samples.csv`, `subsidy_population_rd_sample_summary.csv`). The three are nested: IEA (30) ⊂ CPL (33) ⊂ EPS (40).
- CPL adds China, India and South Africa to the IEA countries; the IEA has none of the three in 2015–20 except via CPL.
- EPS adds Greece, Indonesia, Iceland, Israel, Luxembourg, Russia and Slovenia, which have no RD&D budget data in either.
- Where they overlap the measures agree: rank correlation 0.96 between IEA and CPL, 0.95 between the EPS score and IEA, and 0.79 between the EPS score and CPL (lower because China, India and South Africa score 0 on the EPS R&D score but rank in the middle or upper half of CPL RD&D relative to GDP).
- The US is in all three; China and India are only in the EPS and CPL.

**Results, with controls** (standardised coefficient, p, N; full table in the CSV):

| Measure | EPS sample | Without US/China/India | The 30 countries with all three R&D measures |
|---|---|---|---|
| EPS non-price score | +0.57 (0.000, 40) | +0.49 (0.013, 37) | +0.42 (0.012, 30) |
| EPS R&D score | +0.41 (0.029, 40) | +0.47 (0.010, 37) | +0.48 (0.015, 30) |
| IEA RD&D | +0.42 (0.009, 30) | +0.39 (0.021, 29) | +0.42 (0.009, 30) |
| CPL RD&D | +0.29 (0.16, 33) | +0.23 (0.25, 30) | +0.32 (0.073, 30) |
| CAPMF feed-in tariffs | +0.40 (0.10, 38) | +0.31 (0.15, 36) | +0.06 (0.82, 28) |
| Tracker, log(1 + x) | +0.40 (0.012, 39) | +0.43 (0.027, 36) | +0.31 (0.14, 30) |
| Tracker, log(1 + x), all tracker countries | +0.28 (0.007, 66) | +0.22 (0.072, 63) | |
| EPS R&D + tracker | +0.51 (0.005, 39) | +0.57 (0.002, 36) | +0.50 (0.001, 30) |
| IEA RD&D + tracker | +0.42 (0.016, 30) | +0.39 (0.047, 29) | +0.42 (0.016, 30) |
| CPL RD&D + tracker | +0.27 (0.13, 33) | +0.24 (0.21, 30) | +0.38 (0.026, 30) |

**Findings:**
- **Every subsidy measure rises with population once the controls are in** (+0.2 to +0.6 SD), and none changes sign without the US, China and India. Without controls they are all flat or slightly negative (−0.28 to +0.23, none significant at 5%).
- **The R&D result is the same on the OECD and IEA measures,** and holds on their common sample. CPL is weaker even on the same 30 countries (+0.32 against +0.42 for the IEA, despite a rank correlation of 0.96), so most of the gap comes from differences in its values (PPP 2024 dollars, its own GDP denominator); adding China, India and South Africa only takes it from +0.32 to +0.29.
- **The tracker result depends on the countries without RD&D budgets.** On the 30 IEA countries it falls to +0.31 (p = 0.14).
- **The EPS R&D + tracker composite is the strongest and most robust result:** +0.50 to +0.57, p ≤ 0.005, on all three samples.

### 15a. Robustness: the price / non-price split on CAPMF

The EPS covers 40 countries and ends in 2020. The OECD's Climate Actions and Policies Measurement Framework (CAPMF) scores more instruments, by sector, for 131 areas up to 2025, but every US and Brazil value is suppressed and its RD&D score covers only 31 countries. `regress_capmf_price_split.py` rebuilds each half of the EPS split from CAPMF instruments → `output/data/capmf_price_split.csv`, and regresses each on log population as in section 15 (OLS, HC1 SEs, with and without the six controls; linear and the Lind–Mehlum hump test) → `output/regressions/capmf_price_split.csv`.

| CAPMF measure | Built as | EPS counterpart | Countries (2020) | Rank correlation with EPS |
|---|---|---|---|---|
| `price` | Mean of carbon tax and ETS, each averaged over electricity, industry, buildings and transport | Carbon price half (CO2 tax and trading) | 130 | 0.78 (n = 38) |
| `price_broad` | `price` plus fossil fuel excise taxes (averaged over the sectors scored), equal thirds | Carbon price half | 102 | 0.63 (n = 34) |
| `nonprice` | EPS weights: ½ renewable certificates, ¼ RD&D, ¼ max(feed-in tariff, auction) | Non-price half | 30 | 0.70 (n = 28) |
| `deploy` | `nonprice` without RD&D: ½ certificates, ½ max(feed-in tariff, auction) | Deployment support (certificates, solar and wind) | 128 | 0.55 (n = 38) |
| `nonprice_broad` | Equal weights on certificates, max(feed-in tariff, auction) and financial support for renewables in electricity, buildings and transport | Non-price half | 107 | 0.49 (n = 34) |

Auctions stand in for the EPS's solar and wind support alongside feed-in tariffs, since most countries had moved from feed-in tariffs to auctions by 2020. "EPS, CAPMF countries" re-runs the EPS measure on exactly the countries the CAPMF measure covers, so the two differ only in the measure.

**Standardised coefficient on log population, 2020** (p, N):

| Measure | Sample | No controls | Six controls |
|---|---|---|---|
| EPS carbon price | EPS (40) | −0.53 (0.000, 40) | −0.03 (0.88, 40) |
| | EPS, CAPMF countries | −0.49 (0.000, 38) | +0.11 (0.58, 38) |
| CAPMF `price` | EPS countries | −0.37 (0.008, 38) | +0.18 (0.41, 38) |
| | All CAPMF | −0.02 (0.82, 122) | **+0.20 (0.009, 106)** |
| CAPMF `price_broad` | All CAPMF | +0.03 (0.75, 95) | **+0.18 (0.028, 83)** |
| EPS non-price | EPS (40) | +0.13 (0.41, 40) | **+0.57 (0.000, 40)** |
| | EPS, CAPMF countries | +0.15 (0.39, 28) | +0.35 (0.085, 28) |
| CAPMF `nonprice` | EPS countries (= all CAPMF with RD&D, but two) | +0.22 (0.14, 28) | **+0.38 (0.035, 28)** |
| EPS deployment | EPS (40) | +0.24 (0.14, 40) | **+0.43 (0.024, 40)** |
| | EPS, CAPMF countries | +0.26 (0.12, 38) | +0.39 (0.095, 38) |
| CAPMF `deploy` | EPS countries | **+0.30 (0.020, 38)** | **+0.46 (0.005, 38)** |
| | All CAPMF | **+0.32 (0.001, 120)** | **+0.38 (0.000, 105)** |
| CAPMF `nonprice_broad` | All CAPMF | **+0.21 (0.027, 104)** | **+0.36 (0.000, 94)** |

Bold: p < 0.05. Without China and India (the US is never in a CAPMF sample) every non-price coefficient with controls stays positive (+0.26 to +0.41, p ≤ 0.035, except `nonprice_broad` on the EPS countries, +0.15), and the all-CAPMF price coefficient is +0.15 (p = 0.024). The 2023 scores give the same signs; the non-price ones are larger (`nonprice` +0.51, `deploy` +0.71 on the EPS countries with controls).

**Findings:**
- **Non-price support rising with population replicates, and is stronger on CAPMF.** On the same countries CAPMF gives slightly larger coefficients than the EPS (`nonprice` +0.38 against +0.35; `deploy` +0.46 against +0.39), and on all CAPMF countries deployment support rises with population with or without controls (+0.32 and +0.38, p ≤ 0.001, N = 105–120).
- **Carbon prices: no fall with population once controls are in, and a slight rise in the wide sample.** On the EPS countries the CAPMF price behaves like the EPS one: negative without controls (−0.37 against −0.49), roughly zero with them. Across all CAPMF countries it is flat without controls and slightly positive with them (+0.20, p = 0.009).
- **No hump in prices on CAPMF.** The Lind–Mehlum test is not significant for any price measure or sample (p ≥ 0.21), unlike the Dolphin price of section 14 (p = 0.032 with controls). One possible reason, not checked: most countries in the wide sample score zero, and a 0–10 score compresses differences in rates among those that do price carbon, which is where the Dolphin price falls among large countries.
- **Limits:** no published US or Brazil scores (imputed below), and the version with R&D covers only 28 of the EPS countries, without China or India. So this is a robustness check on the EPS split, not a replacement for it.

**Carbon prices: whether vs how much.** `price_entry` is 1[CAPMF price > 0] (linear probability model); the `_positive` samples keep only countries with a positive price. 2020, standardised coefficient on log population (p, N):

| | Sample | No controls | Six controls |
|---|---|---|---|
| Prices at all (entry) | EPS countries | −0.39 (0.023, 38) | −0.07 (0.81, 38) |
| | All CAPMF | +0.03 (0.77, 122) | **+0.22 (0.003, 106)** |
| How much, given positive | EPS countries | −0.18 (0.19, 32) | +0.36 (0.11, 32) |
| | All CAPMF | −0.15 (0.22, 41) | +0.30 (0.090, 41) |
| | All CAPMF, US imputed | −0.17 (0.15, 42) | +0.14 (0.49, 42) |

- In the wide sample, the positive price coefficient with controls comes from **entry**: more populous countries are more likely to price carbon at all, as with the Dolphin price (section 14's world sample) and the adoption hazard (section 11).
- **Given a positive price,** the level is unrelated to population: slightly negative without controls, positive but not significant with them, and adding the imputed US halves it (+0.30 to +0.14). No hump in any of these (Lind–Mehlum p ≥ 0.28 with controls).

**Imputing the US and Brazil** (`output/regressions/capmf_us_bra_imputed.csv`; 2020 only, since the EPS ends then). Both are in the EPS, so their CAPMF scores are predicted from their EPS scores:
- **Carbon price, a hurdle.** All 6 countries with an EPS carbon price of 0 also score 0 on CAPMF, so Brazil gets 0. CAPMF counts sub-national and pilot schemes (China's pilot ETS scores 5, Tokyo/Saitama 3.5, Canada's provinces), so the US's RGGI and California should score; the US is mapped by OLS among the 32 countries positive on both (R² 0.40, leave-one-out error 1.05 on a 0–10 scale): **1.8**.
- **Non-price measures, by OLS on the EPS counterpart:** R² 0.34–0.56, leave-one-out errors 1.4–1.7 against standard deviations of about 2. The EPS doesn't see auctions or all certificate schemes (Mexico: 0 on EPS deployment, 2.5 on CAPMF; China: 0 and 7 on certificates), and Brazil, which runs large auctions, scores 0 on EPS deployment. So these imputations are noisy, and the `_bound_low` / `_bound_high` samples instead put both countries at the lowest and highest score observed (Brazil's carbon price stays at 0).

| Measure (six controls) | Sample | Published | US and Brazil imputed | Bounds (low, high) |
|---|---|---|---|---|
| `price` | EPS countries | +0.18 (0.41, 38) | +0.06 (0.75, 40) | −0.05 (0.85) to +0.31 (0.13) |
| | All CAPMF | +0.20 (0.009, 106) | +0.16 (0.039, 108) | +0.13 (0.16) to +0.22 (0.006) |
| `nonprice` | EPS countries | +0.38 (0.035, 28) | +0.41 (0.004, 30) | +0.19 (0.38) to +0.54 (0.001) |
| `deploy` | EPS countries | +0.46 (0.005, 38) | +0.43 (0.001, 40) | +0.27 (0.17) to +0.64 (0.001) |
| | All CAPMF | +0.38 (0.000, 105) | +0.37 (0.000, 107) | +0.32 (0.001) to +0.46 (0.000) |
| `nonprice_broad` | All CAPMF | +0.36 (0.000, 94) | +0.36 (0.000, 96) | +0.26 (0.025) to +0.41 (0.000) |

- **Non-price support:** the imputed results match the published ones. In the wide sample even the worst case for the two countries leaves the coefficient positive and significant. On the 30–40 EPS countries the low bound loses significance: there two countries are a much larger share of the sample, and both are among its most populous.
- **Carbon prices:** the imputed US makes the price coefficient smaller (+0.20 to +0.16 in the wide sample, about zero on the EPS countries). The wide-sample result stays positive and significant, from entry.

# Known issues

- **No EU aggregate in the RICE data,** and the CSCC `eu` row lacks policy counts, stringency levels and carbon prices.
- **Policy counterfactuals end in 2022,** so there is no true 2025 comparison.
- **`input/lobbymap/` and `input/policy_stringency/` aren't in `.gitignore`,** unlike the other downloaded inputs (the EPS file is 4.6MB).

# TODO

- Run with maxiso3 and the latest RICE50x version rather than the 2021 results
- Integrate empirical emissions
- RICE50x run with the EU as a coalition
