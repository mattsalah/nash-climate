# Data inputs

`run_results.py` reads every input from `input/` in this folder. Most are downloaded by one command:

```
python fetch_data.py            # every automated source not yet in input/
python fetch_data.py --force    # re-download everything
python fetch_data.py oecd wb    # only some sources
```

**What isn't downloaded:**
- **Two snapshots shipped with the package:** the Dolphin & Merkle carbon prices (no longer downloadable) and the
  OECD effective carbon rates (the current release drops the US). Both are explained below.
- **The two country-name mappings:** part of the package, not downloaded.

Sources revise their data, so a fresh download can move the results. The copies used for `RESULTS.md` were
downloaded on **15 December 2026**, except the two snapshots (file dates 20 August 2026).

## Files

| File in `input/` | Source | How to get it | Used for |
|---|---|---|---|
| `wb_wdi.csv` | World Bank World Development Indicators | `fetch_data.py wb` (WB API) | Population, GDP per capita (current and constant US$), GDP (PPP), Gini, land area, R&D researchers and technicians |
| `wb_countries.csv` | World Bank country list | `fetch_data.py wb` (WB API) | Telling countries from regional and income aggregates (R&D workforce section) |
| `cwon_subsoil_1995.csv` | World Bank Changing Wealth of Nations | `fetch_data.py cwon` (Data360 API) | Fossil fuel assets |
| `vdem_corruption.csv`, `vdem_democracy.csv` | V-Dem via Our World in Data | `fetch_data.py vdem` | Corruption and democracy controls |
| `oecd_eps.csv` | OECD Environmental Policy Stringency | `fetch_data.py oecd` (SDMX API) | EPS scores; US and Brazil imputation |
| `oecd_capmf.csv` | OECD Climate Actions and Policies Measurement Framework | `fetch_data.py oecd` | CAPMF scores |
| `oecd_necr.csv` | OECD Net Effective Carbon Rates | **Snapshot, included** (see below); `fetch_data.py necr_latest` saves the current release separately | OECD effective carbon rate |
| `iea_rdd_public.csv`, `iea_rdd_gdp.csv` | IEA Energy Technology RD&D Budgets | `fetch_data.py iea_rdd` (IEA explorer API) | IEA R&D |
| `iea_spending_tracker.json` | IEA Government Energy Spending Tracker | `fetch_data.py iea_tracker` | Spending tracker |
| `cpl_rdd.xlsx` | Climate Policy Lab RD&D database | `fetch_data.py cpl` | CPL R&D |
| `dolphin_ecp_co2.csv` | Dolphin & Merkle Emissions-weighted Carbon Price | **Snapshot, included** (see below) | Dolphin carbon price |
| `iea_to_iso3.json`, `dolphin_to_iso3.json` | This package | Included | Country names → ISO3 codes |

## Details by source

### World Bank WDI (`wb_wdi.csv`)
- **API:** `https://api.worldbank.org/v2/country/all/indicator/{code}?format=json&date=1990:2025`.
- **Indicators:** `SP.POP.TOTL`, `NY.GDP.PCAP.CD`, `NY.GDP.PCAP.KD`, `NY.GDP.MKTP.PP.CD`, `SI.POV.GINI`,
  `AG.LND.TOTL.K2`, `SP.POP.SCIE.RD.P6`, `SP.POP.TECH.RD.P6`. The last two (researchers and technicians in R&D per
  million people) are UNESCO Institute for Statistics data, used only in the R&D workforce section.
- **Country list:** `https://api.worldbank.org/v2/country?format=json&per_page=1000`, saved as `wb_countries.csv`
  (`n`, `name`, `region`). Region `Aggregates` marks regional and income groups.
- **Format:** long, with columns `n` (lowercase ISO3), `year`, `indicator`, `value`. It includes the World Bank's
  regional aggregates; they never match a measure, so they drop out.
- **Gini cleaning** (`run_results.py`):
  - New Zealand has no World Bank Gini, so it gets the OECD Income Distribution Database 2020 value, 31.8.
  - Jordan's series ends in 2010, so it keeps its 2010 value (33.7) in 2021–25.
  - `RESULTS.md` section 4.3 lists every other fill.
- **License:** CC BY 4.0.

### World Bank Changing Wealth of Nations (`cwon_subsoil_1995.csv`)
- **Data360 API:** `https://data360api.worldbank.org/data360/data`, with `DATABASE_ID=WB_CWON`,
  `INDICATOR=WB_CWON_NW_NCA_NREN` (nonrenewable natural capital), `COMP_BREAKDOWN_1=WB_CWON_TO` (total),
  `COMP_BREAKDOWN_2` in `WB_CWON_SAOI` / `WB_CWON_SAGA` / `WB_CWON_SACO` (oil, gas, coal),
  `COMP_BREAKDOWN_3=WB_CWON_2019` (real chained 2019 US$) and `TIME_PERIOD=1995`. Results are paged with `skip`.
- **Checked:** these values match the full CSV from the
  [dataset page](https://data360.worldbank.org/en/dataset/WB_CWON) to within 1e-11. To use that file instead,
  download it as CSV and filter it the same way.
- **License:** CC BY 4.0.

### V-Dem via Our World in Data (`vdem_*.csv`)
- **Graphers:** `political-corruption-index` (`v2x_corr`, column `corruption_vdem__estimate_best`) and
  `electoral-democracy-index` (`v2x_polyarchy`, column `electdem_vdem__estimate_best`), fetched as
  `https://ourworldindata.org/grapher/{grapher}.csv?v=1&csvType=full&useColumnShortNames=true`.
- **Browser user agent:** OWID refuses the default Python one, so the script sends a browser user agent.
- **Cleaning:** OWID aggregates (`OWID_*` codes) are removed.
- **Cite:** V-Dem (Coppedge et al.) and Our World in Data.

### OECD (`oecd_eps.csv`, `oecd_capmf.csv`, `oecd_necr.csv`)
- **SDMX API:** `https://sdmx.oecd.org/public/rest/data/{dataflow}/{key}?dimensionAtObservation=AllDimensions&format=csvfilewithlabels`.

| File | Dataflow | Key |
|---|---|---|
| `oecd_eps.csv` | `OECD.ECO.MAD,DSD_EPS@DF_EPS,` | `.A..` (everything) |
| `oecd_capmf.csv` | `OECD.ENV.EPI,DSD_CAPMF@DF_CAPMF,` | `.A.POL_STRINGENCY.<instruments>.`: carbon tax and ETS by sector (E, I, B, T), FIT, AUCTION, RECS, FSR (E, B, T), RDD |
| `oecd_necr.csv` (snapshot) | `OECD.CTP.TPS,DSD_NECR@DF_NECRS,` | `._T._T.ECRATE+NETECR..EUR_TCO2E.MEANW.Q.A` |

- **EPS:** ends in 2020.
- **CAPMF:** suppresses every US and Brazil value; `run_results.py` imputes them.
- **Effective carbon rate: we use a snapshot, not the current release.**
  - **Why:** the current release marks every US value missing (status `O`), as CAPMF does. The US is a key case for
    the paper: a very large country with a low carbon price. Dropping it changes the result (size coefficient
    −0.16, p < 0.05, with the US; −0.11, p < 0.1, without).
  - **The snapshot:** downloaded with the same query by August 2026 (file date 20 Aug 2026), MD5
    `e7c3fd49182fd59cd9e31b8f2fe7f533`, 2021 and 2023, `ECRATE` and `NETECR`. US effective rate: 13.7 (2021),
    16.0 (2023) EUR/tCO2e.
  - **The current release** also adds 2018 and revises a few countries slightly (e.g. Canada, Peru).
    `python fetch_data.py necr_latest` saves it as `oecd_necr_latest.csv` for comparison; `run_results.py` refuses
    a file without the US.
- **License:** OECD terms allow reuse with attribution.

### IEA Energy Technology RD&D Budgets (`iea_rdd_*.csv`)
- **API:** the one behind the
  [data explorer](https://www.iea.org/data-and-statistics/data-tools/energy-technology-rdd-budgets-data-explorer),
  `https://api.iea.org/rdd`. The zipped database needs an IEA login; the API doesn't.
- **What it fetches:** public RD&D in million USD (y−1 prices and PPP) by country, year and level-1 technology
  group, plus the IEA's RD&D-per-thousand-GDP ratio, which is used to back out GDP.
- **Retries:** the API returns occasional transient errors, so the script retries.
- **US coverage:** the API serves US data only to 2015.
- **Use:** IEA terms of use apply. Check them before redistributing the raw files.

### IEA Government Energy Spending Tracker (`iea_spending_tracker.json`)
- **Raw file:** [policies.json](https://iea.blob.core.windows.net/scripts/tsr-tracker/data/policies.json), the
  snapshot of 26 Sept 2024 behind the
  [policy database](https://www.iea.org/data-and-statistics/data-tools/government-energy-spending-tracker-policy-database).
  The tracker was archived in January 2025.
- **Checked:** the file downloaded on 15 Dec 2026 is byte-identical to the one used earlier.
- **If the link disappears:** look for an archived copy, e.g. on the Wayback Machine.

### Climate Policy Lab RD&D (`cpl_rdd.xlsx`)
- **Source:** the "Global Public Energy RD&D Expenditures Database", Spring 2026 release, from
  [climatepolicylab.org/rdd-database-data](https://www.climatepolicylab.org/rdd-database-data).
- **The file name changes with each release.** If the URL in `fetch_data.py` (`CPL_URL`) fails, download the
  current xlsx from that page and save it as `input/cpl_rdd.xlsx`.
- **Sheet used:** `RDD_PPP2024$`. China's 2015, 2017, 2018 and 2023 energy-efficiency spikes are dropped in
  `run_results.py`, and an assert checks they are the ones dropped.
- **Cite:** Chi, K. H., Myslikova, Z., Gallagher, K. S., Zhang, F., Narassimhan, E., & Oh, S. (2026). "Global
  Public Energy RD&D Expenditures Database." Climate Policy Lab, The Fletcher School, Tufts University.

### Dolphin & Merkle carbon prices (`dolphin_ecp_co2.csv`): snapshot

**This file can't be downloaded automatically any more, so the package includes a snapshot.**

- **What it is:** the economy-wide CO2 file, `ecp_CO2.csv`, with one row per jurisdiction and year. The analysis
  uses `ecp_all_jurCO2_usd_k`, the emissions-weighted price from taxes plus ETS, in 2021 US$/tCO2.
- **The snapshot:** downloaded in August 2026 from
  `github.com/g-dolphin/ECP/blob/main/_output/_dataset/v2025.0/ecp/ipcc/ecp_economy/ecp_CO2.csv`. Its MD5 is
  `0e4d01b3786e65cf1f322f480258bef1`. It covers 1989–2024 (9,598 rows).
- **Since May 2026,** the ECP repository no longer distributes data. The data now live at
  [worldcarbonpricing.org/developers](https://worldcarbonpricing.org/developers), a JavaScript app with no
  documented direct download.
  - **To update:** download the economy-wide CO2 ECP series there and save it as `input/dolphin_ecp_co2.csv`, with
    the same columns (`jurisdiction`, `year`, `ecp_all_jurCO2_usd_k`, ...).
  - **New country names** must be added to `dolphin_to_iso3.json`.
- **The tagged GitHub release is not the same data.**
  - **Where:** release `v2025.0.0` is still fetchable at
    `https://raw.githubusercontent.com/g-dolphin/ECP/v2025.0.0/_dataset/ecp/ipcc/ecp_economy/ecp_CO2.csv`.
  - **How it differs:** it predates the snapshot and differs in 358 of the country-years we use (e.g. Austria
    2020: 9.4 against 12.1).
- **Corrections:** `run_results.py` corrects Uruguay, Albania and Liechtenstein from the World Bank Carbon Pricing
  Dashboard (`RESULTS.md` section 4.2).
- **License:** CC BY-NC-ND 4.0, which allows sharing unmodified copies with attribution for non-commercial use.
- **Cite:** Dolphin, G., Merkle, M. (2024). "Emissions-weighted Carbon Price: Source and Methods." *Scientific
  Data*.

### Country-name mappings (included)
- **`iea_to_iso3.json`:** IEA country names (RD&D budgets and spending tracker) → lowercase ISO3.
- **`dolphin_to_iso3.json`:** Dolphin jurisdiction names → ISO3. Only national jurisdictions are mapped.
- **The CPL mapping:** in `run_results.py` (`CPL_TO_ISO3`).
