import json
import numpy as np
import pandas as pd
import statsmodels.api as sm

# Do subsidies rise with population, on every subsidy measure we have? The companion to
# regress_population_hump.py (whose subsidy outcomes are policy scores) for spending measures.
# Size = log population (2020). Each outcome is regressed on it by OLS, HC1 SEs, without controls and with the
# slides' six controls (GDP per capita, Gini, V-Dem corruption and democracy, 1995 fossil assets per person,
# population density; standardised); the coefficient is standardised (SDs of outcome per SD of log population)
#
# Outcomes
#   benchmark   eps_nonprice    OECD EPS non-price score (0-6, 2020)
#   rd          eps_rd          OECD EPS low-carbon R&D score (RD_SUB, 0-6, 2020): public R&D scored by size vs GDP
#               log_iea_rdd     IEA low-carbon public RD&D, % GDP, mean of 2015 and 2020, logged
#                               (generate_green_spending.py)
#               log_cpl_rdd     Climate Policy Lab low-carbon RD&D, % GDP (PPP), 2015-20 mean, logged; the IEA
#                               budgets extended to more countries (as in regress_population_hump.py)
#   deployment  capmf_fit       OECD CAPMF feed-in tariff score (LEV3_FIT, 0-10), 2015-20 mean. Successor of the
#                               withdrawn OECD mean FIT dataset (ENV/EPOC/WPCID(2018)15). No US or Brazil
#   spending    gest            IEA Government Energy Spending Tracker: clean energy investment support committed
#                               2020 to Sept 2024, % of 2023 GDP (generate_green_spending.py)
#               log1p_gest      log(1 + gest); 11 of 74 tracker countries are zero, and it is right-skewed
#   composite   comp_<rd>_gest  equal-weight mean of z-scored R&D (eps_rd, log_iea_rdd or log_cpl_rdd) and
#                               z-scored log(1 + tracker). Tracker records with R&D-type titles are dropped first
#                               so nothing is counted twice (about 3% of tracker money; 43% of Japan's, 34% of
#                               Brazil's). z-scores use the EPS sample
#
# Samples
#   eps                 the 40 OECD + BRIICS EPS countries (each outcome on the countries that have it)
#   rd_common           countries with all three R&D measures, so the R&D measures can be compared on one sample
#   gest_all            every spending tracker country with population (tracker outcomes only)
#   each also without the US, China and India (_no_big3)
#
# Sample comparison of the three R&D datasets: country-level membership and values, and a summary of each
# dataset's sample (size, population, income, overlap, rank correlations with the other two)
#
# Run from the repo root after generate_eps_stringency.py, regress_kitchen_sink.py, generate_green_spending.py
# and fetch_cpl_rdd.py, with input/capmf/capmf_instruments.csv downloaded (README):
#   poetry run python regress_subsidy_population.py
# Writes output/regressions/subsidy_population.csv (regressions), subsidy_population_rd_samples.csv (one row per
# country) and subsidy_population_rd_sample_summary.csv (one row per R&D dataset)

results_filename = 'output/regressions/subsidy_population.csv'
samples_filename = 'output/regressions/subsidy_population_rd_samples.csv'
summary_filename = 'output/regressions/subsidy_population_rd_sample_summary.csv'

RAW_CONTROLS = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_1995', 'land_area', 'gdppc']
KITCHEN_SINK = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density', 'gdppc']
CONTROLS = {'none': [], 'kitchen_sink': KITCHEN_SINK}
BIG3 = ['usa', 'chn', 'ind']
RDD_YEARS = range(2015, 2021)
FIT_YEARS = range(2015, 2021)  # FITs were mostly replaced by auctions by 2020, so average over 2015-20
RD_TITLE = r'\bR&D\b|RD&D|R&I|\bresearch|innovat|demonstrat|\bpilot|Horizon|ARPA|laborator'
RD_MEASURES = {'eps_rd': 'OECD EPS R&D score', 'log_iea_rdd': 'IEA RD&D', 'log_cpl_rdd': 'CPL RD&D'}

# CPL mapping, groups and cleaning as in regress_population_hump.py / regress_subsidy_tax_innovation.py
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
GROUPS = {'GROUP 1': 'efficiency', 'GROUP 2': 'fossil', 'GROUP 3': 'renewables', 'GROUP 4': 'nuclear',
          'GROUP 5': 'hydrogen', 'GROUP 6': 'power_storage', 'GROUP 7': 'cross_cutting', 'GROUP 8': 'unallocated'}
LOW_CARBON = [g for g in GROUPS.values() if g != 'fossil']

standardise = lambda x: (x - x.mean()) / x.std()

###### DATA #######

base = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')[['n', 'pop']]
controls = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n'] + RAW_CONTROLS]
gs = pd.read_csv('output/data/green_spending.csv')

# CPL low-carbon RD&D, % of GDP (PPP), each group's mean over 2015-2020 summed across groups
wb = pd.read_csv('input/kitchen_sink/wb_indicators.csv')
gdp_ppp = wb[wb['indicator'] == 'NY.GDP.MKTP.PP.CD'].rename(columns={'value': 'gdp_ppp'})[['n', 'year', 'gdp_ppp']]
cpl = pd.read_excel('input/cpl_rdd/cpl_rdd.xlsx', sheet_name='RDD_PPP2024$', na_values='..')
cpl = cpl[cpl['COUNTRY'].isin(CPL_TO_ISO3) & cpl['FLOW'].str[:7].isin(GROUPS)]
cpl = cpl.melt(id_vars=['COUNTRY', 'FLOW'], value_vars=[c for c in cpl.columns if isinstance(c, int)],
               var_name='year', value_name='rdd').dropna(subset=['rdd'])
cpl['n'] = cpl['COUNTRY'].map(CPL_TO_ISO3)
cpl['group'] = cpl['FLOW'].str[:7].map(GROUPS)
cpl = cpl[cpl['year'].isin(RDD_YEARS)].merge(gdp_ppp, on=['n', 'year'], how='left')
china_ee = (cpl['n'] == 'chn') & (cpl['group'] == 'efficiency')
bad = china_ee & cpl['year'].isin([2015, 2017, 2018])  # ~8x jumps, see regress_subsidy_tax_innovation.py
assert (cpl.loc[bad, 'rdd'] > 5 * cpl.loc[china_ee & ~bad, 'rdd'].max()).all(), "China's efficiency jumps have changed"
cpl = cpl[~bad]
cpl['pct_gdp'] = 100 * cpl['rdd'] * 1e6 / cpl['gdp_ppp']
cpl_rdd = (cpl.groupby(['n', 'group'])['pct_gdp'].mean().unstack()[LOW_CARBON].sum(axis=1, min_count=1)
           .rename('cpl_rdd').reset_index())

# IEA low-carbon public RD&D, % GDP, mean of 2015 and 2020
iea_rdd = (gs[(gs['measure'] == 'rdd_low_carbon_pct_gdp') & gs['year'].isin([2015, 2020])].groupby('n')['value']
           .mean().rename('iea_rdd').reset_index())

# OECD CAPMF feed-in tariff score
fit = pd.read_csv('input/capmf/capmf_instruments.csv')
fit = fit[(fit['CLIM_ACT_POL'] == 'LEV3_FIT') & fit['TIME_PERIOD'].isin(FIT_YEARS)]
fit = fit.assign(n=fit['REF_AREA'].str.lower()).groupby('n')['OBS_VALUE'].mean().rename('capmf_fit').reset_index()

# IEA spending tracker, clean energy commitments 2020 to Sept 2024, % of 2023 GDP; and the same without
# R&D-titled records (same record filter as generate_green_spending.py)
gest = gs[(gs['measure'] == 'gest_clean_pct_gdp') & (gs['year'] == 2024)][['n', 'value']].rename(columns={'value': 'gest'})
rec = pd.DataFrame(json.load(open('input/iea_spending_tracker/policies.json'))[1:])
rec = rec[rec['startYear'].notna() & rec['tech'].notna() & rec['budgetUSD'].notna()
          & (rec['fundingType'] == 'Government') & (rec['tech'] != 'Energy affordability')]
rec['n'] = rec['country'].map(json.load(open('input/iea_to_iso3.json')))
rec['non_rd'] = rec['budgetUSD'].where(~rec['title'].str.contains(RD_TITLE, case=False, na=False), 0)
share = rec.groupby('n')[['non_rd', 'budgetUSD']].sum()
gest['gest_non_rd'] = gest['gest'] * gest['n'].map(share['non_rd'] / share['budgetUSD']).fillna(1)
gest['log1p_gest'] = np.log1p(gest['gest'])

def prep(df):
    df = df.merge(base, on='n', how='inner').merge(controls, on='n', how='left')
    df['log_pop'] = np.log(df['pop'])
    df['ff_assets_pc'] = df['ff_assets_1995'] * 1e12 / df['pop']  # US$ per person
    df['pop_density'] = df['pop'] / (df['land_area'] * 1e6)  # people per sq. km
    return df

eps = pd.read_csv('output/data/eps_stringency_2020.csv')[['n', 'eps_nonprice', 'RD_SUB']].rename(columns={'RD_SUB': 'eps_rd'})
eps = prep(eps.merge(iea_rdd, on='n', how='left').merge(cpl_rdd, on='n', how='left')
           .merge(fit, on='n', how='left').merge(gest, on='n', how='left'))
assert len(eps) == 40
eps['log_iea_rdd'] = np.log(eps['iea_rdd'])
eps['log_cpl_rdd'] = np.log(eps['cpl_rdd'])
z_gest = standardise(np.log1p(eps['gest_non_rd']))
for rd in RD_MEASURES:
    eps[f'comp_{rd}_gest'] = (standardise(eps[rd]) + z_gest) / 2

gest_all = prep(gest)
rd_common = eps.dropna(subset=list(RD_MEASURES))

OUTCOMES = {  # outcome: kind
    'eps_nonprice': 'benchmark', 'eps_rd': 'rd', 'log_iea_rdd': 'rd', 'log_cpl_rdd': 'rd', 'capmf_fit': 'deployment',
    'gest': 'spending', 'log1p_gest': 'spending',
    'comp_eps_rd_gest': 'composite', 'comp_log_iea_rdd_gest': 'composite', 'comp_log_cpl_rdd_gest': 'composite',
}
SAMPLES = {'eps': (eps, list(OUTCOMES)), 'rd_common': (rd_common, list(OUTCOMES)),
           'gest_all': (gest_all, ['gest', 'log1p_gest'])}
for name, (df, ys) in list(SAMPLES.items()):
    SAMPLES[f'{name}_no_big3'] = (df[~df['n'].isin(BIG3)], ys)

###### REGRESSIONS #######

rows = []
for sample, (df, ys) in SAMPLES.items():
    for y in ys:
        for controls_name, cols in CONTROLS.items():
            d = df[['n', 'log_pop', y] + cols].dropna()
            X = d[['log_pop'] + cols].copy()
            if cols:
                X[cols] = standardise(X[cols])
            r = sm.OLS(d[y], sm.add_constant(X)).fit(cov_type='HC1')
            scale = d['log_pop'].std() / d[y].std()
            rows.append(dict(outcome=y, kind=OUTCOMES[y], sample=sample, controls=controls_name, n_obs=int(r.nobs),
                             std_coef=r.params['log_pop'] * scale, std_se=r.bse['log_pop'] * scale,
                             p=r.pvalues['log_pop'], coef=r.params['log_pop'], r2=r.rsquared,
                             countries=' '.join(sorted(d['n']))))
out = pd.DataFrame(rows)

###### R&D SAMPLE COMPARISON #######

# one row per EPS country: which R&D datasets cover it, and the values
samples = eps[['n', 'pop', 'gdppc', 'eps_rd', 'iea_rdd', 'cpl_rdd']].copy()
for rd, col in [('eps_rd', 'in_eps_rd'), ('iea_rdd', 'in_iea'), ('cpl_rdd', 'in_cpl')]:
    samples[col] = samples[rd].notna()
samples['has_controls'] = eps[KITCHEN_SINK].notna().all(axis=1)
samples = samples.sort_values(['in_iea', 'in_cpl', 'n'], ascending=[True, True, True])

summary_rows = []
for rd, label in RD_MEASURES.items():
    has = eps[rd].notna()
    others = [o for o in RD_MEASURES if o != rd]
    row = dict(measure=rd, label=label, n_countries=int(has.sum()),
               n_with_controls=int((has & eps[KITCHEN_SINK].notna().all(axis=1)).sum()),
               big3_in=' '.join(c for c in BIG3 if c in set(eps.loc[has, 'n'])),
               median_pop_m=eps.loc[has, 'pop'].median() / 1e6, median_gdppc=eps.loc[has, 'gdppc'].median(),
               only_here=' '.join(sorted(eps.loc[has & eps[others].isna().all(axis=1), 'n'])),
               missing_from_eps40=' '.join(sorted(eps.loc[~has, 'n'])))
    for o in others:
        both = eps[[rd, o]].dropna()
        row[f'n_overlap_{o}'] = len(both)
        row[f'spearman_{o}'] = both[rd].corr(both[o], method='spearman')
    summary_rows.append(row)
summary = pd.DataFrame(summary_rows)

###### OUTPUT #######

out.to_csv(results_filename, index=False)
samples.to_csv(samples_filename, index=False)
summary.to_csv(summary_filename, index=False)

pd.set_option('display.width', 250)
pd.set_option('display.max_colwidth', 60)
print('R&D samples')
print(summary.drop(columns=['label']).round(2).to_string(index=False))
print('\nCoverage of the 40 EPS countries')
print(samples[['n', 'in_eps_rd', 'in_iea', 'in_cpl']][~(samples['in_iea'] & samples['in_cpl'])].to_string(index=False))
cell = out['std_coef'].map('{:+.2f}'.format) + ' (' + out['p'].map('{:.3f}'.format) + ', ' + out['n_obs'].astype(str) + ')'
table = out.assign(cell=cell).pivot_table(index='outcome', columns=['sample', 'controls'], values='cell',
                                          aggfunc='first').reindex(list(OUTCOMES))
print('\nStandardised coefficient on log population (p, N)')
print(table.to_string())
print(f'\nWrote {results_filename}, {samples_filename}, {summary_filename}')
