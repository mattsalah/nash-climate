"""Data (section 4) and results (section 5) of the paper, in one script.

Everything is built from the files in input/ next to this script: run fetch_data.py first (data_inputs.md lists
every input and the one that must be added by hand). It depends on no other script. Run from anywhere:

    python paper_results/run_results.py

It writes CSVs to csv/ next to this script (described in RESULTS.md):

    data_country.csv         one row per country and window: population, controls and every measure
    data_measures.csv        one row per measure: definition, source, years, coverage
    data_controls.csv        how many countries each control drops from each measure's sample
    imputed_us_bra.csv       CAPMF scores imputed for the US and Brazil, with the fit of each map
    measure_correlations.csv rank correlations among the subsidy measures and among the tax measures
    regressions.csv          every cross-section regression on log population (long format)
    h1_ratio.csv             H1 rows of regressions.csv: subsidy / tax ratios
    h2_subsidies.csv         H2 rows: subsidy levels
    h3_taxes.csv             H3 rows: tax levels, plus whether a country prices at all and how much
    controls_leave_one_out.csv  main-spec coefficient for each measure with each non-GDP control dropped
    dynamics_periods.csv     the population gradient of R&D vs deployment support by 5-year period
    dynamics_trend.csv       pooled test that the gradient shifts from R&D to deployment over time
    rd_workforce.csv         elasticity of the number of R&D researchers and technicians with respect to population
    dynamics_controls.csv    size and controls by country and period, with the source of each Gini

Conventions (all regressions)
    windows   one rule: each outcome is averaged over the 5 years ending at its latest data year E, using whichever
              of those years it has, and population and controls are averaged over the same 5 years. E = 2024 for
              CAPMF, Dolphin, IEA and CPL R&D; 2020 for the EPS (ends 2020); 2023 for the OECD effective carbon
              rate (outcome: mean of 2021 and 2023, the only years); the spending tracker is one Sept 2024
              snapshot (E = 2024). A measure built from several sources takes the earliest E of its parts. The
              dynamics section applies the same rule to each 5-year period: log population and every control are
              period means
    size      log of mean population over the window (World Bank)
    controls  GDP per capita (current US$), Gini (World Bank; mean of whichever window years exist, else the latest
              value in the 10 years before, else the nearest later value; New Zealand, which has no World Bank Gini,
              gets the OECD 2020 value, 31.8, everywhere; Jordan keeps its 2010 value where nothing else applies), V-Dem political corruption and electoral democracy, fossil fuel
              subsoil assets (1995, the first year of the World Bank CWON data) per person, population density (land
              area: window mean, else the country's mean over all years);
              window means but assets. Assets and land enter per person so the controls don't themselves scale
              with size. Standardised, entered linearly
    specs     none, gdppc (GDP per capita only), all (main: all six), drop_<c> (all but control c; drop_vdem
              drops corruption and democracy together, since V-Dem is missing for both at once)
    estimate  OLS, HC1 SEs. std_coef = SDs of the outcome per SD of log population. The quadratic adds
              log population squared, with the Lind & Mehlum (2010) test for an inverted U (p_inverted_u)
    samples   all (every country with the measure and the spec's controls), no_big3 (without the US,
              China and India), eps40 (the 40 OECD EPS countries, so every measure can be compared on them);
              for prices also positive (countries with a positive price only)
    H1        main measure: tilt z(subsidy) - z(tax), like for like only (spending vs dollar prices, CAPMF
              scores vs CAPMF price, EPS scores vs EPS price). Robustness: share s / (s + T) on one scale, on the EPS-40
              only (in the wide CAPMF sample most countries have no carbon price, so the share is 1 or undefined)
"""
import json
import os
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy.stats import t as tdist

HERE = Path(__file__).resolve().parent
os.chdir(HERE)  # every input is read from input/ (fetch_data.py, data_inputs.md); results go to csv/
OUT = Path('csv')
OUT.mkdir(parents=True, exist_ok=True)
warnings.simplefilter('ignore', category=FutureWarning)

# Windows. Each outcome is averaged over the 5 years ending at its latest data year E (2024 at the latest: later years
# are provisional), using whichever years it has, and population and controls are averaged over the same 5 years.
# The EPS ends in 2020 (E = 2020: outcome and controls 2016-20); the OECD effective carbon rate has only 2021 and
# 2023 (E = 2023: outcome the mean of the two, controls 2019-23); the IEA spending tracker is one Sept 2024
# snapshot (E = 2024). A measure built from several sources (composites, tilts) takes the earliest E of its parts;
# a part with no data in that window (the tracker, the OECD rate) enters as is
LATEST = 2024
window = lambda E: list(range(E - 4, E + 1))
BIG3 = ['usa', 'chn', 'ind']
CONTROLS = ['gdppc', 'gini', 'vdem_corruption', 'vdem_democracy', 'ff_assets_pc', 'pop_density']
NON_GDP = [c for c in CONTROLS if c != 'gdppc']
VDEM = ['vdem_corruption', 'vdem_democracy']  # always missing together, so also dropped as a pair
DROPS = {c: [c] for c in NON_GDP} | {'vdem': VDEM}
SPECS = {'none': [], 'gdppc': ['gdppc'], 'all': CONTROLS,
         **{f'drop_{c}': [k for k in CONTROLS if k not in cs] for c, cs in DROPS.items()}}

standardise = lambda x: (x - x.mean()) / x.std()
iso = lambda s: s.str.lower()

########################################################################################################
# 4. DATA
########################################################################################################

###### POPULATION AND CONTROLS #######

wb = pd.read_csv('input/wb_wdi.csv')  # World Bank WDI, long: n, year, indicator, value
wb_ind = lambda code: wb[wb['indicator'] == code]
wbc = wb[wb['indicator'].isin(['SP.POP.TOTL', 'NY.GDP.PCAP.CD'])].pivot_table(
    index=['n', 'year'], columns='indicator', values='value').reset_index()
gdp_musd = (wbc['SP.POP.TOTL'] * wbc['NY.GDP.PCAP.CD'] / 1e6).set_axis(pd.MultiIndex.from_frame(wbc[['n', 'year']]))
vdem = {name: pd.read_csv(f'input/{name}.csv') for name in ['vdem_corruption', 'vdem_democracy']}
mean_over = lambda d, years, col='value': d[d['year'].isin(years)].groupby('n')[col].mean()

# fossil fuel subsoil assets: oil + gas + coal, real chained 2019 US$, 1995 (CWON starts in 1995)
cwon = pd.read_csv('input/cwon_subsoil_1995.csv')  # n, asset (SAOI oil, SAGA gas, SACO coal), year, usd_2019
assert set(cwon['asset']) == {'WB_CWON_SAOI', 'WB_CWON_SAGA', 'WB_CWON_SACO'} and (cwon['year'] == 1995).all()
assets = cwon.pivot_table(index='n', columns='asset', values='usd_2019').sum(axis=1, min_count=1)
del cwon

def build_base(years):
    """Population and controls, each the mean over `years` of whatever years exist. Gini: the mean over `years`,
    else the latest value in the 10 years before, else the nearest later value (gini_src and gini_year record which).
    GDP per capita is current US$ (the dynamics use constant US$ instead, gdppc_period)"""
    w = wbc[wbc['year'].isin(years)]
    b = pd.DataFrame({'pop': w.groupby('n')['SP.POP.TOTL'].mean(),
                      'gdppc': w.groupby('n')['NY.GDP.PCAP.CD'].mean()}).dropna(subset=['pop'])
    b['log_pop'] = np.log(b['pop'])
    for name, v in vdem.items():
        b[name] = mean_over(v, years, name)
    g = wb_ind('SI.POV.GINI')
    lo, hi = min(years), max(years)
    within = mean_over(g, years)
    before = g[g['year'].between(lo - 10, lo - 1)].sort_values('year').groupby('n')[['value', 'year']].last()
    after = g[g['year'] > hi].sort_values('year').groupby('n')[['value', 'year']].first()
    src = pd.concat([pd.DataFrame({'gini': within, 'gini_src': 'window', 'gini_year': np.nan}),
                     before.rename(columns={'value': 'gini', 'year': 'gini_year'}).assign(gini_src='earlier'),
                     after.rename(columns={'value': 'gini', 'year': 'gini_year'}).assign(gini_src='later'),
                     # NZL: no World Bank Gini in any year; OECD Income Distribution Database, 2020, in every window
                     pd.DataFrame({'gini': [31.8], 'gini_src': ['oecd_nzl_2020'], 'gini_year': [2020]}, index=['nzl']),
                     # JOR: World Bank Gini ends in 2010 (no later survey published), so where nothing else applies
                     # (2021-25) it keeps its 2010 value, beyond the 10-year limit
                     g[(g['n'] == 'jor') & (g['year'] <= hi)].sort_values('year').groupby('n')[['value', 'year']].last()
                     .rename(columns={'value': 'gini', 'year': 'gini_year'}).assign(gini_src='jor_last')])
    src = src[src['gini'].notna()]
    src = src[~src.index.duplicated(keep='first')]  # priority: window, earlier, later, NZL, JOR
    b = b.join(src)
    # people per sq. km. Land area barely changes, so where the window has none it is the country's mean over every
    # year in the file (1990-2024)
    land = wb_ind('AG.LND.TOTL.K2')
    b['pop_density'] = b['pop'] / mean_over(land, years).combine_first(land.groupby('n')['value'].mean())
    b['ff_assets_pc'] = assets / b['pop']  # US$ per person
    return b


M = {}  # measure -> metadata (filled as measures are built)
def meta(name, kind, family, label, source, years, units, role, end):
    M[name] = dict(measure=name, kind=kind, family=family, label=label, source=source, years=years, units=units,
                   role=role, window_end=end)

###### SUBSIDY SOURCES (panels; averaged over a window below) #######

# OECD EPS (0-6), ends 2020. Rebuilt from the instruments as in generate_eps_stringency.py:
#   carbon price = mean(TAXCO2, TRADESCH_CO2); non-price = mean(TRADESCH_RENEW, techsup), techsup =
#   (2 RD_SUB + FIT_SOLAR + FIT_WIND) / 4; deployment = mean(TRADESCH_RENEW, mean(FIT_SOLAR, FIT_WIND))
eps_raw = pd.read_csv('input/oecd_eps.csv', usecols=['REF_AREA', 'CLIM_POL', 'TIME_PERIOD', 'OBS_VALUE'])
eps_panel = eps_raw.pivot_table(index=['REF_AREA', 'TIME_PERIOD'], columns='CLIM_POL', values='OBS_VALUE').reset_index()
eps_panel = eps_panel.rename(columns={'REF_AREA': 'n', 'TIME_PERIOD': 'year'})
eps_panel['n'] = iso(eps_panel['n'])
eps_panel['eps_carbon_price'] = (eps_panel['TAXCO2'] + eps_panel['TRADESCH_CO2']) / 2
eps_panel['eps_nonprice'] = (eps_panel['TRADESCH_RENEW']
                             + (2 * eps_panel['RD_SUB'] + eps_panel['FIT_SOLAR'] + eps_panel['FIT_WIND']) / 4) / 2
eps_panel['eps_rd'] = eps_panel['RD_SUB']
eps_panel['eps_deploy'] = (eps_panel['TRADESCH_RENEW'] + (eps_panel['FIT_SOLAR'] + eps_panel['FIT_WIND']) / 2) / 2
# sensitivity, "no standards" (_nostd): without the renewable energy trading scheme (tradable certificates under a
# quota, i.e. an RPS), the one standard-type instrument in the subsidy scores; the remaining parts keep their
# relative weights. Non-price = techsup; deployment = solar and wind support (FITs and auctions)
eps_panel['eps_nonprice_nostd'] = (2 * eps_panel['RD_SUB'] + eps_panel['FIT_SOLAR'] + eps_panel['FIT_WIND']) / 4
eps_panel['eps_deploy_nostd'] = (eps_panel['FIT_SOLAR'] + eps_panel['FIT_WIND']) / 2
EPS_COLS = ['eps_carbon_price', 'eps_nonprice', 'eps_rd', 'eps_deploy', 'eps_nonprice_nostd', 'eps_deploy_nostd']
EPS_END = int(eps_panel['year'].max())
assert EPS_END == 2020
EPS40 = sorted(eps_panel.loc[eps_panel['year'] == EPS_END, 'n'])
assert len(EPS40) == 40
eps_mean = lambda years: eps_panel[eps_panel['year'].isin(years) & eps_panel['n'].isin(EPS40)].groupby('n')[EPS_COLS].mean()

# IEA Energy Technology RD&D budgets: low-carbon (total minus fossil) public RD&D, % of GDP (PPP, GDP backed
# out of the IEA's own RD&D per thousand GDP), averaged over the window, logged
rdd = pd.read_csv('input/iea_rdd_public.csv')
rdd = rdd.pivot_table(index=['country', 'year'], columns='technology_code', values='value').reset_index()
rdd = rdd[rdd['TOTAL'] > 0].merge(pd.read_csv('input/iea_rdd_gdp.csv'), on=['country', 'year'], how='left')
rdd['n'] = rdd['country'].map(json.load(open('input/iea_to_iso3.json')))
assert rdd['n'].notna().all()
gdp_ppp_iea = (rdd['TOTAL'] / (rdd['rdd_per_thousand_gdp'] / 1000)).where(rdd['rdd_per_thousand_gdp'] > 0)
rdd['iea_rdd'] = 100 * (rdd['TOTAL'] - rdd['B'].fillna(0)) / gdp_ppp_iea
iea_rdd_panel = rdd[['n', 'year', 'iea_rdd']].dropna()
iea_rdd_mean = lambda years: iea_rdd_panel[iea_rdd_panel['year'].isin(years)].groupby('n')['iea_rdd'].mean()

# Climate Policy Lab RD&D: the IEA budgets extended to China, India and South Africa; % of GDP (PPP), each
# technology group's window mean summed over the low-carbon groups, logged (a robustness check). China's energy
# efficiency RD&D jumps ~7x in some years (2015, 2017, 2018, 2023) and those years are dropped; China reports no
# renewables RD&D after 2019
CPL_TO_ISO3 = {
    'AUSTRALIA': 'aus', 'AUSTRIA': 'aut', 'BELGIUM': 'bel', 'BRAZIL': 'bra', 'CANADA': 'can', 'CHILE': 'chl',
    'CZECH REPUBLIC': 'cze', 'DENMARK': 'dnk', 'ESTONIA': 'est', 'FINLAND': 'fin', 'FRANCE': 'fra',
    'GERMANY': 'deu', 'GREECE': 'grc', 'HUNGARY': 'hun', 'IRELAND': 'irl', 'ITALY': 'ita', 'JAPAN': 'jpn',
    'KOREA': 'kor', 'LITHUANIA': 'ltu', 'LUXEMBOURG': 'lux', 'MEXICO': 'mex', 'NETHERLANDS': 'nld',
    'NEW ZEALAND': 'nzl', 'NORWAY': 'nor', 'POLAND': 'pol', 'PORTUGAL': 'prt', 'SLOVAK REPUBLIC': 'svk',
    'SPAIN': 'esp', 'SWEDEN': 'swe', 'SWITZERLAND': 'che', 'TURKEY': 'tur', 'UNITED KINGDOM': 'gbr',
    'UNITED STATES': 'usa', 'RUSSIA': 'rus', 'INDIA': 'ind', 'CHINA': 'chn', 'SOUTH AFRICA': 'zaf',
    'UNITED ARAB EMIRATES': 'are', 'SAUDI ARABIA': 'sau', 'LATVIA': 'lva',
}
gdp_ppp = wb_ind('NY.GDP.MKTP.PP.CD').rename(columns={'value': 'gdp_ppp'})[['n', 'year', 'gdp_ppp']]
cpl = pd.read_excel('input/cpl_rdd.xlsx', sheet_name='RDD_PPP2024$', na_values='..')
cpl = cpl[cpl['COUNTRY'].isin(CPL_TO_ISO3) & cpl['FLOW'].str.startswith('GROUP')]
cpl = cpl.melt(id_vars=['COUNTRY', 'FLOW'], value_vars=[c for c in cpl.columns if isinstance(c, int)],
               var_name='year', value_name='rdd').dropna(subset=['rdd'])
cpl['n'] = cpl['COUNTRY'].map(CPL_TO_ISO3)
cpl['group'] = cpl['FLOW'].str[:7]
cpl = cpl[cpl['group'] != 'GROUP 2']  # GROUP 2 = fossil fuels
china_ee = (cpl['n'] == 'chn') & (cpl['group'] == 'GROUP 1')
bad = china_ee & (cpl['rdd'] > 4 * cpl.loc[china_ee, 'rdd'].median())
assert set(cpl.loc[bad, 'year']) == {2015, 2017, 2018, 2023}, sorted(cpl.loc[bad, 'year'])
cpl = cpl[~bad].merge(gdp_ppp, on=['n', 'year'], how='left')
cpl['pct_gdp'] = 100 * cpl['rdd'] * 1e6 / cpl['gdp_ppp']
cpl_mean = lambda years: (cpl[cpl['year'].isin(years)].groupby(['n', 'group'])['pct_gdp'].mean()
                          .groupby('n').sum(min_count=1))

# IEA Government Energy Spending Tracker: clean energy investment support (all but consumer affordability)
# committed since 2020 as of the Sept 2024 snapshot, every program (including tranches starting after 2024), as
# % of 2023 GDP: one cross-section of total effort, used as is in every window. Budget commitments, not outlays.
# gest_non_rd drops records with R&D-type titles, so the composite doesn't count R&D twice
RD_TITLE = r'\bR&D\b|RD&D|R&I|\bresearch|innovat|demonstrat|\bpilot|Horizon|ARPA|laborator'
rec = pd.DataFrame(json.load(open('input/iea_spending_tracker.json'))[1:])
rec = rec[rec['startYear'].notna() & rec['tech'].notna() & rec['budgetUSD'].notna() & (rec['fundingType'] == 'Government')]
rec['n'] = rec['country'].map(json.load(open('input/iea_to_iso3.json')))
assert rec['n'].notna().all()
rec['clean'] = rec['budgetUSD'].where(rec['tech'] != 'Energy affordability', 0)
rec['clean_non_rd'] = rec['clean'].where(~rec['title'].str.contains(RD_TITLE, case=False, na=False), 0)
gest = rec.groupby('n')[['clean', 'clean_non_rd']].sum()  # billion US$
gest_gdp = gest.index.map(lambda n: gdp_musd.get((n, 2023)))
gest['gest'] = 100 * 1000 * gest['clean'] / gest_gdp
gest['gest_non_rd'] = 100 * 1000 * gest['clean_non_rd'] / gest_gdp
gest = gest.drop(index='eu', errors='ignore')

###### OECD CAPMF (0-10 scores; every US and Brazil value is suppressed) #######

SECTORS = ['E', 'I', 'B', 'T']
capmf_raw = pd.read_csv('input/oecd_capmf.csv', usecols=['REF_AREA', 'CLIM_ACT_POL', 'TIME_PERIOD', 'OBS_VALUE'])
capmf_raw = capmf_raw[capmf_raw['REF_AREA'] != 'EU27_2020']
capmf_raw['n'] = iso(capmf_raw['REF_AREA'])
inst = capmf_raw.pivot_table(index=['n', 'TIME_PERIOD'], columns='CLIM_ACT_POL', values='OBS_VALUE')
inst.index.names = ['n', 'year']
inst = inst[inst.notna().any(axis=1)]
assert not {'usa', 'bra'} & set(inst.index.get_level_values('n')), 'CAPMF now publishes the US or Brazil'

def capmf_measures(inst):
    sector_mean = lambda prefix: inst[[f'LEV3_{prefix}_{s}' for s in SECTORS]].mean(axis=1, skipna=False)
    c = pd.DataFrame(index=inst.index)
    support = inst[['LEV3_FIT', 'LEV3_AUCTION']].max(axis=1, skipna=False)  # renewable electricity support
    c['capmf_price'] = (sector_mean('CARBONTAX') + sector_mean('ETS')) / 2
    c['capmf_nonprice'] = inst['LEV3_RECS'] / 2 + inst['LEV3_RDD'] / 4 + support / 4  # EPS weights
    c['capmf_deploy'] = (inst['LEV3_RECS'] + support) / 2
    c['capmf_nonprice_broad'] = pd.concat([inst['LEV3_RECS'], support, inst[['LEV3_FSR_E', 'LEV3_FSR_B', 'LEV3_FSR_T']]],
                                          axis=1).mean(axis=1, skipna=False)
    c['capmf_rd'] = inst['LEV3_RDD']
    # sensitivity, "no standards" (_nostd): without renewable energy certificates (RPS / quota obligations), the one
    # standard-type instrument; the remaining parts keep their relative weights
    c['capmf_nonprice_nostd'] = inst['LEV3_RDD'] / 2 + support / 2
    c['capmf_deploy_nostd'] = support
    c['capmf_nonprice_broad_nostd'] = pd.concat([support, inst[['LEV3_FSR_E', 'LEV3_FSR_B', 'LEV3_FSR_T']]],
                                                axis=1).mean(axis=1, skipna=False)
    return c
capmf_panel = capmf_measures(inst).reset_index()
capmf_mean = lambda years: capmf_panel[capmf_panel['year'].isin(years)].groupby('n').mean().drop(columns='year')

# US and Brazil imputed from their EPS scores (both are in the EPS; their latest EPS window, 2016-20, predicts the
# CAPMF window mean). Carbon price is a hurdle: Brazil has no explicit carbon price through 2024 and an EPS carbon
# price of 0, so it gets 0; the US (RGGI, California) by OLS among countries positive on both. Non-price measures
# by OLS on the EPS counterpart. All clipped to 0-10
PAIRS = {'capmf_price': 'eps_carbon_price', 'capmf_nonprice': 'eps_nonprice', 'capmf_deploy': 'eps_deploy',
         'capmf_nonprice_broad': 'eps_nonprice', 'capmf_nonprice_nostd': 'eps_nonprice_nostd',
         'capmf_deploy_nostd': 'eps_deploy_nostd', 'capmf_nonprice_broad_nostd': 'eps_nonprice_nostd'}
eps_latest = eps_mean(window(EPS_END))
assert eps_latest.loc['bra', 'eps_carbon_price'] == 0

def impute_us_bra(cap, E):
    both = eps_latest.join(cap, how='inner')
    rows_ = []
    for m, e in PAIRS.items():
        d = both[[m, e]].dropna()
        if m == 'capmf_price':
            d = d[(d[e] > 0) & (d[m] > 0)]
        X = sm.add_constant(d[e])
        r = sm.OLS(d[m], X).fit()
        loo = [d[m].iloc[i] - sm.OLS(d[m].drop(d.index[i]), X.drop(d.index[i])).fit().predict(X.iloc[[i]]).iloc[0]
               for i in range(len(d))]
        for n in ['usa', 'bra']:
            x = eps_latest.loc[n, e]
            pred = 0.0 if (m == 'capmf_price' and x == 0) else float(np.clip(r.params['const'] + r.params[e] * x, 0, 10))
            rows_.append(dict(window_end=E, n=n, capmf_measure=m, eps_measure=e, eps_value=x, imputed=pred,
                              fit_n=len(d), fit_r2=r.rsquared, loo_rmse=np.sqrt(np.mean(np.square(loo))),
                              capmf_sd=d[m].std()))
    imp = pd.DataFrame(rows_)
    out = cap.reindex(cap.index.union(['usa', 'bra']))
    for _, r in imp.iterrows():
        out.loc[r['n'], r['capmf_measure']] = r['imputed']
    return out, imp

###### TAXES #######

# Dolphin & Merkle emissions-weighted carbon price (taxes and ETS, incl. sub-national schemes), CO2 weights,
# 2021 US$/tCO2, annual, averaged over the window. Corrected for three countries where Dolphin's coverage
# disagrees with the World Bank Carbon Pricing Dashboard (README section 14): Uruguay's 2022 tax covers 4.5% of
# GHG, not 16.8%; Albania (tax since 2008, US$13.11 x 73% of GHG) and Liechtenstein (Swiss CO2 levy x 72% of
# GHG, plus the EU ETS) are missing. The Swiss levy was CHF 84 in 2014-17, 96 in 2018-21 and 120 from 2022
# (CHF 120 = US$132.12). Lower bounds on a CO2-weighted price
dol_iso = json.load(open('input/dolphin_to_iso3.json'))
dol = pd.read_csv('input/dolphin_ecp_co2.csv')
dol = dol[dol['jurisdiction'].isin(dol_iso)]
dol['n'] = iso(dol['jurisdiction'].map(dol_iso))
dol_pub = dol.pivot_table(index='year', columns='n', values='ecp_all_jurCO2_usd_k')
assert dol_pub.loc[2016:LATEST].notna().all().all()
assert (dol_pub.loc[2008:LATEST, ['alb', 'lie']] == 0).all().all()
dol_fix = dol_pub.copy()
dol_fix['ury'] *= 4.5 / 16.78
dol_fix.loc[2008:, 'alb'] = 0.73 * 13.11
levy = pd.Series({y: 84 if y <= 2017 else 96 if y <= 2021 else 120 for y in range(2014, LATEST + 1)})
dol_fix.loc[2014:LATEST, 'lie'] = 0.72 * 132.12 * levy / 120
dol_mean = lambda tbl, years: tbl.loc[years].mean()

# OECD effective carbon rate: carbon taxes, ETS permit prices AND fuel excise taxes, EUR/tCO2e (constant prices),
# emissions-weighted, mean of 2021 and 2023 (the only two years published; E = 2023)
ecr_raw = pd.read_csv('input/oecd_necr.csv')
ecr_raw = ecr_raw[ecr_raw['MEASURE'] == 'ECRATE'].assign(n=lambda d: iso(d['REF_AREA']))
ECR_END = int(ecr_raw['TIME_PERIOD'].max())
assert ECR_END == 2023
# snapshot with the US (the current OECD release marks US values missing; data_inputs.md). Restricted to the window
# in case a newer file with 2018 is dropped in
ecr_raw = ecr_raw[ecr_raw['TIME_PERIOD'].isin(window(ECR_END))]
assert 'usa' in set(ecr_raw['n']), 'oecd_necr.csv has no US: use the snapshot (data_inputs.md)'
assert set(ecr_raw['TIME_PERIOD']) == {2021, 2023}
ecr = ecr_raw.groupby('n')['OBS_VALUE'].mean()

###### MEASURES, BY WINDOW #######

S, T = 'subsidy', 'tax'
CAP = 'CAPMF (OECD)'
W = lambda E: f'{E - 4}-{E}'
meta('log_iea_rdd', S, 'spending', 'IEA low-carbon public RD&D, % GDP (log)', 'IEA RD&D budgets', W(LATEST), 'log %', 'main', LATEST)
meta('log_cpl_rdd', S, 'spending', 'CPL low-carbon RD&D, % GDP (log)', 'Climate Policy Lab', W(LATEST), 'log %', 'main', LATEST)
meta('log1p_gest', S, 'spending', 'IEA spending tracker, clean energy support committed, % GDP, log(1+x)', 'IEA Government Energy Spending Tracker', 'Sept 2024 snapshot', 'log(1+%)', 'main', LATEST)
meta('rd_index', S, 'spending', 'R&D index: mean of z(IEA RD&D), z(CPL RD&D)', 'IEA + CPL', W(LATEST), 'z', 'main', LATEST)
meta('comp_spending', S, 'spending', 'Composite: mean of z(R&D index), z(tracker excl. R&D)', 'IEA + CPL', f'{W(LATEST)}; tracker Sept 2024', 'z', 'main', LATEST)
meta('capmf_nonprice_broad', S, 'score', 'CAPMF non-price (certificates, FIT/auctions, financial support), US+BRA imputed', CAP, W(LATEST), '0-10', 'main', LATEST)
meta('capmf_deploy', S, 'score', 'CAPMF deployment (certificates, FIT/auctions), US+BRA imputed', CAP, W(LATEST), '0-10', 'main', LATEST)
meta('capmf_nonprice', S, 'score', 'CAPMF non-price, EPS weights (incl. RD&D), US+BRA imputed', CAP, W(LATEST), '0-10', 'main', LATEST)
meta('capmf_nonprice_broad_pub', S, 'score', 'CAPMF non-price broad, published (no US/BRA)', CAP, W(LATEST), '0-10', 'robustness', LATEST)
meta('capmf_deploy_pub', S, 'score', 'CAPMF deployment, published (no US/BRA)', CAP, W(LATEST), '0-10', 'robustness', LATEST)
meta('capmf_nonprice_pub', S, 'score', 'CAPMF non-price EPS weights, published (no US/BRA)', CAP, W(LATEST), '0-10', 'robustness', LATEST)
meta('eps_nonprice', S, 'score', 'OECD EPS non-price score', 'OECD EPS', W(EPS_END), '0-6', 'robustness', EPS_END)
# sensitivity: the same scores without renewable certificates / RPS (role 'no_standards')
NS = 'no_standards'
meta('capmf_nonprice_broad_nostd', S, 'score', 'CAPMF non-price broad without certificates (FIT/auctions, financial support), US+BRA imputed', CAP, W(LATEST), '0-10', NS, LATEST)
meta('capmf_deploy_nostd', S, 'score', 'CAPMF deployment without certificates (FIT/auctions), US+BRA imputed', CAP, W(LATEST), '0-10', NS, LATEST)
meta('capmf_nonprice_nostd', S, 'score', 'CAPMF non-price EPS weights without certificates (RD&D, FIT/auctions), US+BRA imputed', CAP, W(LATEST), '0-10', NS, LATEST)
meta('capmf_nonprice_broad_nostd_pub', S, 'score', 'CAPMF non-price broad without certificates, published', CAP, W(LATEST), '0-10', NS, LATEST)
meta('capmf_deploy_nostd_pub', S, 'score', 'CAPMF deployment without certificates, published', CAP, W(LATEST), '0-10', NS, LATEST)
meta('capmf_nonprice_nostd_pub', S, 'score', 'CAPMF non-price EPS weights without certificates, published', CAP, W(LATEST), '0-10', NS, LATEST)
meta('eps_nonprice_nostd', S, 'score', 'OECD EPS non-price without the renewable trading scheme (R&D, solar and wind support)', 'OECD EPS', W(EPS_END), '0-6', NS, EPS_END)
meta('dolphin', T, 'price', 'Dolphin & Merkle carbon price, corrected (URY, ALB, LIE)', 'Dolphin & Merkle ECP', W(LATEST), 'US$/tCO2', 'main', LATEST)
meta('dolphin_pub', T, 'price', 'Dolphin & Merkle carbon price, as published', 'Dolphin & Merkle ECP', W(LATEST), 'US$/tCO2', 'robustness', LATEST)
meta('oecd_ecr', T, 'price', 'OECD effective carbon rate (carbon taxes + ETS + fuel excise)', 'OECD NECR', '2021, 2023', 'EUR/tCO2e', 'robustness', ECR_END)
meta('capmf_price', T, 'score', 'CAPMF carbon price (carbon tax and ETS by sector), US+BRA imputed', CAP, W(LATEST), '0-10', 'main', LATEST)
meta('capmf_price_pub', T, 'score', 'CAPMF carbon price, published (no US/BRA)', CAP, W(LATEST), '0-10', 'robustness', LATEST)
meta('eps_carbon_price', T, 'score', 'OECD EPS carbon price score (CO2 tax, CO2 trading)', 'OECD EPS', W(EPS_END), '0-6', 'robustness', EPS_END)
# subsidy shares s / (s + T), on one scale, robustness only and only on the EPS-40 countries: in the wide CAPMF
# sample most countries have no carbon price, so the share is 1 (or undefined) for most of it and measures
# whether a country prices at all rather than its tilt
for k, lbl, E in [('share_eps', 'EPS non-price / (non-price + carbon price)', EPS_END),
                  ('share_capmf', 'CAPMF non-price broad / (+ price), US+BRA imputed, EPS-40', LATEST),
                  ('share_capmf_deploy', 'CAPMF deployment / (+ price), US+BRA imputed, EPS-40', LATEST),
                  ('share_capmf_nonprice', 'CAPMF non-price EPS weights / (+ price), US+BRA imputed, EPS-40', LATEST)]:
    meta(k, 'ratio', 'share', lbl, 'OECD', W(E), '0-1', 'robustness', E)
    meta(k + '_nostd', 'ratio', 'share', lbl + ', without certificates / RPS', 'OECD', W(E), '0-1', NS, E)

SUBSIDIES = [m for m, v in M.items() if v['kind'] == S]
TAXES = [m for m, v in M.items() if v['kind'] == T]
DOLLAR_PRICES = ['dolphin', 'dolphin_pub', 'oecd_ecr']

# tilts z(s) - z(T), the main H1 measure, like for like only: spending (% GDP) against dollar carbon prices
# (entered as log(1 + price)); CAPMF policy scores against the CAPMF carbon-price score (published with published,
# imputed with imputed); EPS non-price against the EPS carbon-price score. z-scored on the countries with both, in
# the window of the pair (the earlier of the two)
def comparable(s_m, t_m):
    if M[s_m]['family'] == 'spending':
        return t_m in DOLLAR_PRICES
    src = lambda m: m.split('_')[0]
    return (M[t_m]['family'] == 'score' and src(s_m) == src(t_m)
            and s_m.endswith('_pub') == t_m.endswith('_pub'))
TILTS = {}
for s_m in SUBSIDIES:
    for t_m in TAXES:
        if not comparable(s_m, t_m):
            continue
        name = f'tilt__{s_m}__{t_m}'
        TILTS[name] = (s_m, t_m)
        E = min(M[s_m]['window_end'], M[t_m]['window_end'])
        main = M[s_m]['role'] == 'main' and M[t_m]['role'] == 'main'
        role = NS if M[s_m]['role'] == NS else 'main' if main else 'robustness'
        meta(name, 'ratio', 'tilt', f'z({s_m}) - z({t_m})', '', W(E), 'z', role, E)
RATIOS = [m for m, v in M.items() if v['kind'] == 'ratio']
ENDS = sorted({v['window_end'] for v in M.values()})

def build_frame(E):
    """Every measure averaged over the 5 years to E, with population and controls averaged over the same years"""
    years = window(E)
    df = build_base(years)
    if E == EPS_END:
        df = df.join(eps_mean(years))
    cap = capmf_mean(years)
    cap_imp, imp = impute_us_bra(cap, E)
    df = df.join(cap.add_suffix('_pub')).join(cap_imp)
    iea, cplr = iea_rdd_mean(years), cpl_mean(years)
    df['log_iea_rdd'] = np.log(iea.where(iea > 0))
    df['log_cpl_rdd'] = np.log(cplr.where(cplr > 0))
    df['log1p_gest'] = np.log1p(gest['gest'])
    df['log1p_gest_non_rd'] = np.log1p(gest['gest_non_rd'])
    df['dolphin'] = dol_mean(dol_fix, years)
    df['dolphin_pub'] = dol_mean(dol_pub, years)
    df['oecd_ecr'] = ecr
    df = df[df.index.isin(set(EPS40) | set(cap_imp.index) | set(dol_pub.columns) | set(ecr.index)
                          | set(gest.index) | set(iea.index) | set(cplr.index))]
    # spending composites (2020-24 in the main results): R&D index = mean of the z-scored IEA and CPL RD&D (% GDP, logged), whichever
    # exist, each z-scored on the countries that have it; composite = mean of the z-scored R&D index and z-scored
    # log(1 + tracker without R&D-titled records), z-scored on the countries with both
    # built in every window: the tilts against the EPS carbon price use the 2016-20 version
    rd_index = pd.concat([standardise(df['log_iea_rdd']), standardise(df['log_cpl_rdd'])], axis=1).mean(axis=1)
    df['rd_index'] = rd_index
    ok = rd_index.notna() & df['log1p_gest_non_rd'].notna()
    df['comp_spending'] = ((standardise(rd_index[ok]) + standardise(df.loc[ok, 'log1p_gest_non_rd'])) / 2).reindex(df.index)
    if E == EPS_END:
        df['share_eps'] = share(df['eps_nonprice'], df['eps_carbon_price'])
    eps40 = df.index.isin(EPS40)
    df['share_capmf'] = share(df['capmf_nonprice_broad'], df['capmf_price']).where(eps40)
    df['share_capmf_deploy'] = share(df['capmf_deploy'], df['capmf_price']).where(eps40)
    df['share_capmf_nonprice'] = share(df['capmf_nonprice'], df['capmf_price']).where(eps40)
    if E == EPS_END:
        df['share_eps_nostd'] = share(df['eps_nonprice_nostd'], df['eps_carbon_price'])
    df['share_capmf_nostd'] = share(df['capmf_nonprice_broad_nostd'], df['capmf_price']).where(eps40)
    df['share_capmf_deploy_nostd'] = share(df['capmf_deploy_nostd'], df['capmf_price']).where(eps40)
    df['share_capmf_nonprice_nostd'] = share(df['capmf_nonprice_nostd'], df['capmf_price']).where(eps40)
    tilts = {}
    for name, (s_m, t_m) in TILTS.items():
        if M[name]['window_end'] != E:
            continue
        tv = np.log1p(df[t_m]) if t_m in DOLLAR_PRICES else df[t_m]
        ok = df[s_m].notna() & tv.notna()
        tilts[name] = (standardise(df.loc[ok, s_m]) - standardise(tv[ok])).reindex(df.index)
    df = pd.concat([df, pd.DataFrame(tilts, index=df.index)], axis=1)
    df.index.name = 'n'
    return df, imp

share = lambda s, T: (s / (s + T)).where((s + T) > 0)
FRAMES, imps = {}, []
for E in ENDS:
    FRAMES[E], imp = build_frame(E)
    imps.append(imp)
imputed = pd.concat(imps, ignore_index=True)
frame_of = lambda m: FRAMES[M[m]['window_end']]

pd.concat([f.assign(window=W(E)) for E, f in FRAMES.items()]).reset_index().to_csv(OUT / 'data_country.csv', index=False)
imputed.to_csv(OUT / 'imputed_us_bra.csv', index=False)

###### COVERAGE AND CONTROLS #######

cov_rows, ctrl_rows = [], []
for m, v in M.items():
    if v['family'] == 'tilt':
        continue
    df = frame_of(m)
    has_all = df[CONTROLS].notna().all(axis=1)
    has = df[m].notna() & df['log_pop'].notna()
    cov_rows.append(dict(**v, n_countries=int(has.sum()), n_with_controls=int((has & has_all).sum()),
                         big3_in=' '.join(c for c in BIG3 if has.get(c, False)),
                         countries=' '.join(sorted(df.index[has]))))
    for c, cs in ({'gdppc': ['gdppc']} | DROPS).items():
        others = df[[k for k in CONTROLS if k not in cs]].notna().all(axis=1)
        dropped = df.index[has & others & df[cs].isna().any(axis=1)]
        ctrl_rows.append(dict(measure=m, kind=v['kind'], role=v['role'], control=c,
                              n_without_this_control=int((has & others).sum()), n_all_controls=int((has & has_all).sum()),
                              n_dropped_by_control=len(dropped), dropped=' '.join(sorted(dropped))))
coverage = pd.DataFrame(cov_rows)
coverage.to_csv(OUT / 'data_measures.csv', index=False)
ctrl = pd.DataFrame(ctrl_rows)
ctrl.to_csv(OUT / 'data_controls.csv', index=False)

corr_rows = []
for group in [SUBSIDIES, TAXES]:
    for i, a in enumerate(group):
        for b in group[i + 1:]:
            d = FRAMES[min(M[a]['window_end'], M[b]['window_end'])].reindex(columns=[a, b]).dropna()
            if len(d) >= 10:
                corr_rows.append(dict(a=a, b=b, n=len(d), spearman=d[a].corr(d[b], method='spearman'),
                                      pearson=d[a].corr(d[b])))
pd.DataFrame(corr_rows).to_csv(OUT / 'measure_correlations.csv', index=False)

########################################################################################################
# 5. RESULTS: CROSS-SECTION REGRESSIONS ON LOG POPULATION
########################################################################################################

def design(d, cols, quadratic):
    X = d[['log_pop'] + cols].copy()
    if cols:
        X[cols] = standardise(X[cols])
    if quadratic:
        X.insert(1, 'log_pop2', d['log_pop'] ** 2)
    return sm.add_constant(X)

def fit(d, y, cols):
    """Linear and quadratic fits of y on log population (+ controls); Lind-Mehlum inverted-U test"""
    d = d[['pop', 'log_pop', y] + cols].dropna()
    if len(d) < len(cols) + 8 or d[y].std() == 0:
        return None
    lin = sm.OLS(d[y], design(d, cols, False)).fit(cov_type='HC1')
    quad = sm.OLS(d[y], design(d, cols, True)).fit(cov_type='HC1')
    b1, b2 = quad.params['log_pop'], quad.params['log_pop2']
    V = quad.cov_params().loc[['log_pop', 'log_pop2'], ['log_pop', 'log_pop2']].values
    def t_at(x0):
        g = np.array([1, 2 * x0])
        return (b1 + 2 * b2 * x0) / np.sqrt(g @ V @ g)
    xl, xh = d['log_pop'].min(), d['log_pop'].max()
    t_min, t_max = t_at(xl), t_at(xh)
    tp = -b1 / (2 * b2)
    g = np.array([-1 / (2 * b2), b1 / (2 * b2 ** 2)])
    tp_se = np.sqrt(g @ V @ g)
    in_range = bool(b2 < 0 and xl < tp < xh)
    scale = d['log_pop'].std() / d[y].std()
    return dict(n_obs=int(lin.nobs), std_coef=lin.params['log_pop'] * scale, std_se=lin.bse['log_pop'] * scale,
                p=lin.pvalues['log_pop'], coef=lin.params['log_pop'], r2=lin.rsquared,
                b_logpop2=b2, p_logpop2=quad.pvalues['log_pop2'], slope_t_at_min=t_min, slope_t_at_max=t_max,
                p_inverted_u=max(tdist.sf(t_min, quad.df_resid), tdist.cdf(t_max, quad.df_resid)),
                peak_pop_m=np.exp(tp) / 1e6 if in_range else np.nan,
                peak_lo_m=np.exp(tp - 1.96 * tp_se) / 1e6 if in_range else np.nan,
                peak_hi_m=np.exp(tp + 1.96 * tp_se) / 1e6 if in_range else np.nan,
                n_above_peak=int((d['log_pop'] > tp).sum()) if in_range else np.nan)

rows = []
for m in SUBSIDIES + TAXES + RATIOS:
    v = M[m]
    df = frame_of(m)
    samples = {'all': df, 'no_big3': df[~df.index.isin(BIG3)], 'eps40': df[df.index.isin(EPS40)]}
    if m in DOLLAR_PRICES or m.startswith('capmf_price') or m == 'eps_carbon_price':
        samples['positive'] = df[df[m] > 0]
        samples['positive_no_big3'] = samples['positive'][~samples['positive'].index.isin(BIG3)]
    specs = SPECS if v['role'] == 'main' or v['family'] != 'tilt' else {k: SPECS[k] for k in ['none', 'all']}
    for sample, d in samples.items():
        for spec, cols in specs.items():
            if sample != 'all' and spec.startswith('drop_'):
                continue
            r = fit(d, m, cols)
            if r:
                rows.append(dict(hypothesis={S: 'H2', T: 'H3', 'ratio': 'H1'}[v['kind']], measure=m, kind=v['kind'],
                                 family=v['family'], role=v['role'], window=v['years'], sample=sample, spec=spec, **r))
# whether a country prices carbon at all (linear probability) and how much given it does (log price)
for m in ['dolphin', 'oecd_ecr', 'capmf_price']:
    df = frame_of(m)
    d = df.assign(**{f'{m}_entry': (df[m] > 0).astype(float).where(df[m].notna()),
                     f'log_{m}': np.log(df[m].where(df[m] > 0))})
    for y, fam in [(f'{m}_entry', 'entry'), (f'log_{m}', 'intensive')]:
        for sample, dd in {'all': d, 'no_big3': d[~d.index.isin(BIG3)], 'eps40': d[d.index.isin(EPS40)]}.items():
            for spec in ['none', 'gdppc', 'all']:
                r = fit(dd, y, SPECS[spec])
                if r:
                    rows.append(dict(hypothesis='H3', measure=y, kind=T, family=fam, role='margin',
                                     window=M[m]['years'], sample=sample, spec=spec, **r))
reg = pd.DataFrame(rows)
reg.to_csv(OUT / 'regressions.csv', index=False)
for h, f in [('H1', 'h1_ratio'), ('H2', 'h2_subsidies'), ('H3', 'h3_taxes')]:
    reg[reg['hypothesis'] == h].to_csv(OUT / f'{f}.csv', index=False)

# leave-one-control-out: main-spec coefficient against each control dropped (sample 'all')
a = reg[reg['sample'] == 'all']
main = a[a['spec'] == 'all'].set_index('measure')
loo_rows = []
for m in main.index:
    r0 = main.loc[m]
    for c in DROPS:
        rr = a[(a['measure'] == m) & (a['spec'] == f'drop_{c}')]
        if rr.empty:
            continue
        rr = rr.iloc[0]
        loo_rows.append(dict(hypothesis=r0['hypothesis'], measure=m, role=r0['role'], family=r0['family'],
                             dropped_control=c, n_main=r0['n_obs'], n_drop=rr['n_obs'], n_gained=rr['n_obs'] - r0['n_obs'],
                             std_coef_main=r0['std_coef'], p_main=r0['p'], std_coef_drop=rr['std_coef'], p_drop=rr['p'],
                             p_inverted_u_main=r0['p_inverted_u'], p_inverted_u_drop=rr['p_inverted_u'],
                             sign_flip=np.sign(rr['std_coef']) != np.sign(r0['std_coef']),
                             sig_change=(r0['p'] < 0.05) != (rr['p'] < 0.05)))
pd.DataFrame(loo_rows).to_csv(OUT / 'controls_leave_one_out.csv', index=False)

########################################################################################################
# 5. RESULTS: DYNAMICS (R&D VS DEPLOYMENT, BY 5-YEAR PERIOD)
########################################################################################################

# Each measure is averaged over a period and regressed on log population averaged over the same period (World
# Bank, 1990-2025), without controls and with the six controls, each its period mean (GDP per capita in constant
# US$; Gini, else the latest value in the 10 years before; fossil assets = 1995 stock / period population). Trend: pooled country x period OLS with
# period FE, controls x period, and log pop x period index; SEs clustered by country
PERIODS = {'1991-95': (1991, 1995), '1996-00': (1996, 2000), '2001-05': (2001, 2005), '2006-10': (2006, 2010),
           '2011-15': (2011, 2015), '2016-20': (2016, 2020), '2021-25': (2021, 2025)}
def period_of(y):
    for p, (a_, b_) in PERIODS.items():
        if a_ <= y <= b_:
            return p
gdppc_k = wb_ind('NY.GDP.PCAP.KD')[['n', 'year', 'value']].rename(columns={'value': 'gdppc_period'})

def period_panel(panel, cols):
    p = panel[['n', 'year'] + cols].copy()
    p['period'] = p['year'].map(period_of)
    p = p.dropna(subset=['period']).merge(gdppc_k, on=['n', 'year'], how='left')
    return p.groupby(['n', 'period'])[cols + ['gdppc_period']].mean().reset_index()

iea_rdd_panel['log_iea_rdd'] = np.log(iea_rdd_panel['iea_rdd'].where(iea_rdd_panel['iea_rdd'] > 0))
DYN = {  # source: (panel, {measure: R&D or deployment})
    'eps': (eps_panel[eps_panel['n'].isin(EPS40)],
            {'eps_rd': 'rd', 'eps_deploy': 'deploy', 'eps_nonprice': 'total', 'eps_carbon_price': 'tax',
             'eps_deploy_nostd': 'deploy_nostd', 'eps_nonprice_nostd': 'total_nostd'}),
    'capmf': (capmf_panel, {'capmf_rd': 'rd', 'capmf_deploy': 'deploy', 'capmf_price': 'tax',
                            'capmf_deploy_nostd': 'deploy_nostd'}),
    'iea': (iea_rdd_panel, {'log_iea_rdd': 'rd'}),
}
pp = {}
for src, (panel, ms) in DYN.items():
    pp[src] = period_panel(panel, list(ms))

# size and controls by period, built exactly as in the cross-section: each the mean over whichever of the period's
# years have data (Gini: else the latest value in the 10 years before); fossil assets = 1995 stock / period population
period_ctrl_full = pd.concat([build_base(list(range(a_, b_ + 1))).assign(period=p_)
                              for p_, (a_, b_) in PERIODS.items()]).rename_axis('n').reset_index()
period_ctrl = period_ctrl_full[['n', 'period', 'log_pop'] + NON_GDP]
period_ctrl_full.to_csv(OUT / 'dynamics_controls.csv', index=False)
DYN_CONTROLS = {'none': [], 'all': NON_GDP + ['gdppc_period']}
dyn_rows, trend_rows = [], []
for src, (_, ms) in DYN.items():
    p = pp[src].merge(period_ctrl, on=['n', 'period'], how='inner')
    p['t'] = p['period'].map({k: i for i, k in enumerate(PERIODS)})
    for y, role in ms.items():
        for sample, keep in {'all': p['n'].notna(), 'no_big3': ~p['n'].isin(BIG3), 'eps40': p['n'].isin(EPS40)}.items():
            if src == 'eps' and sample == 'eps40':
                continue
            for spec, cols in DYN_CONTROLS.items():
                pooled = []
                for period in PERIODS:
                    d = p[(p['period'] == period) & keep][['n', 't', 'log_pop', y] + cols].dropna()
                    row = dict(source=src, measure=y, role=role, sample=sample, spec=spec, period=period,
                               n_obs=len(d), y_mean=d[y].mean() if len(d) else np.nan)
                    if len(d) >= len(cols) + 8 and d[y].std() > 0:
                        X = sm.add_constant(standardise(d[['log_pop'] + cols]))
                        r = sm.OLS(standardise(d[y]), X).fit(cov_type='HC1')
                        rs = sm.OLS(d[y], X).fit(cov_type='HC1')
                        row.update(std_coef=r.params['log_pop'], std_se=r.bse['log_pop'], p=r.pvalues['log_pop'],
                                   slope_per_sd=rs.params['log_pop'])
                        pooled.append(d)
                    dyn_rows.append(row)
                if len(pooled) >= 3:
                    d = pd.concat(pooled)
                    d[['log_pop'] + cols] = standardise(d[['log_pop'] + cols])
                    d['y_std'] = d[y] / d[y].std()  # trend in SDs of the pooled outcome per period
                    terms = ' + '.join(['log_pop + log_pop:t'] + [f'{c} * C(t)' for c in cols])
                    m_ = smf.ols(f'y_std ~ C(t) + {terms}', data=d).fit(cov_type='cluster', cov_kwds={'groups': d['n']})
                    trend_rows.append(dict(source=src, measure=y, role=role, sample=sample, spec=spec,
                                           periods=f"{d['t'].min()}-{d['t'].max()}", n_obs=int(m_.nobs),
                                           n_countries=d['n'].nunique(), trend_per_period=m_.params['log_pop:t'],
                                           trend_se=m_.bse['log_pop:t'], trend_p=m_.pvalues['log_pop:t']))
pd.DataFrame(dyn_rows).to_csv(OUT / 'dynamics_periods.csv', index=False)
pd.DataFrame(trend_rows).to_csv(OUT / 'dynamics_trend.csv', index=False)

########################################################################################################
# 5. RESULTS: R&D WORKFORCE AND COUNTRY SIZE
########################################################################################################

# Does the number of R&D workers (all fields, not just energy) scale one for one with population, given income?
# log(workers) = a + b log(pop) + c log(GDP per capita) [+ the five other controls, standardised]; b = 1 means a
# fixed share of the population works in R&D. Workers = UNESCO full-time equivalents per million people x
# population. Same timing rule: researchers end 2024 (2020-24, and 2016-20 as a check); technicians end 2018
# (2014-18). Outcome, population and controls are means over the window. HC1 SEs; p_b_eq_1 tests b = 1
wbn = pd.read_csv('input/wb_countries.csv')
WB_COUNTRIES = set(wbn.loc[wbn['region'].str.strip() != 'Aggregates', 'n'])
RDW = {'researchers': 'SP.POP.SCIE.RD.P6', 'technicians': 'SP.POP.TECH.RD.P6'}
RDW_WINDOWS = [('researchers', 2024), ('researchers', 2020), ('technicians', 2018)]
rdw_rows = []
for who, E in RDW_WINDOWS:
    yrs = window(E)
    base = build_base(yrs)
    per_m = mean_over(wb_ind(RDW[who]), yrs)
    d = base.join(per_m.rename('per_million'), how='inner').dropna(subset=['per_million', 'gdppc'])
    d = d[d.index.isin(WB_COUNTRIES)]
    d['log_workers'] = np.log(d['per_million'] * d['pop'] / 1e6)
    d['log_gdppc'] = np.log(d['gdppc'])
    for c in NON_GDP:
        d['z_' + c] = (d[c] - d[c].mean()) / d[c].std()
    specs = {'pop_only': ['log_pop'], 'gdppc': ['log_pop', 'log_gdppc'],
             'all': ['log_pop', 'log_gdppc'] + ['z_' + c for c in NON_GDP]}
    for sample, ds in [('all', d), ('no_big3', d[~d.index.isin(BIG3)])]:
        for spec, cols in specs.items():
            x = ds.dropna(subset=cols)
            m = sm.OLS(x['log_workers'], sm.add_constant(x[cols])).fit(cov_type='HC1')
            b, se = m.params['log_pop'], m.bse['log_pop']
            rdw_rows.append(dict(workers=who, window=W(E), sample=sample, spec=spec, n_obs=int(m.nobs),
                                 b_log_pop=b, se=se, ci_lo=b - 1.96 * se, ci_hi=b + 1.96 * se,
                                 p_b_eq_0=m.pvalues['log_pop'], p_b_eq_1=float(m.t_test('log_pop = 1').pvalue),
                                 b_log_gdppc=m.params.get('log_gdppc', np.nan), r2=m.rsquared,
                                 big3_in=','.join(sorted(set(BIG3) & set(x.index)))))
rdw = pd.DataFrame(rdw_rows)
rdw.to_csv(OUT / 'rd_workforce.csv', index=False)

########################################################################################################
# CONSOLE SUMMARY
########################################################################################################

pd.set_option('display.width', 250, 'display.max_rows', 500, 'display.max_colwidth', 70)
star = lambda p: '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
cell = lambda r: f"{r['std_coef']:+.2f}{star(r['p'])} ({int(r['n_obs'])})"
print('Coverage\n', coverage[['measure', 'role', 'years', 'n_countries', 'n_with_controls', 'big3_in']].to_string(index=False))
print('\nCountries dropped by each control (main measures, all-controls sample)')
print(ctrl[ctrl['role'] == 'main'].pivot_table(index='measure', columns='control', values='n_dropped_by_control').to_string())
for h in ['H1', 'H2', 'H3']:
    r = reg[(reg['hypothesis'] == h) & (reg['family'] != 'tilt') | (reg['hypothesis'] == h) & (reg['role'] == 'main')]
    r = r[r['spec'].isin(['none', 'gdppc', 'all'])].assign(cell=lambda x: x.apply(cell, axis=1))
    print(f'\n{h}: standardised coefficient on log population (N)')
    print(r.pivot_table(index='measure', columns=['sample', 'spec'], values='cell', aggfunc='first', sort=False).to_string())
print('\nH3 hump tests (sample all)')
r = reg[(reg['hypothesis'] == 'H3') & (reg['sample'].isin(['all', 'positive'])) & reg['spec'].isin(['none', 'all'])]
print(r[['measure', 'sample', 'spec', 'n_obs', 'b_logpop2', 'p_inverted_u', 'peak_pop_m', 'slope_t_at_max']].round(3).to_string(index=False))
dyn = pd.DataFrame(dyn_rows)
dyn = dyn[dyn['std_coef'].notna()].assign(cell=lambda x: x.apply(cell, axis=1))
print('\nDynamics, standardised coefficient by period')
print(dyn.pivot_table(index=['source', 'measure', 'sample', 'spec'], columns='period', values='cell', aggfunc='first').to_string())
print('\nTrend\n', pd.DataFrame(trend_rows).round(3).to_string(index=False))
print('\nR&D workforce: elasticity of R&D workers with respect to population\n',
      rdw[['workers', 'window', 'sample', 'spec', 'n_obs', 'b_log_pop', 'ci_lo', 'ci_hi', 'p_b_eq_1', 'b_log_gdppc']]
      .round(3).to_string(index=False))
print(f'\nWrote {len(list(OUT.glob("*.csv")))} CSVs to {OUT}/')
