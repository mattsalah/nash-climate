import numpy as np
import pandas as pd
import statsmodels.api as sm

# Extends section 12b (regress_subsidy_tax_split.py) with two wider datasets:
#   1. Climate Policy Lab public energy RD&D (fetch_cpl_rdd.py), which adds the US after 2015,
#      China, India and South Africa to the IEA members. Prediction 1 with R&D spending in place of
#      the EPS R&D score, as a tilt z(log RD&D) - z(T)
#   2. OECD patents (fetch_patents.py) as an outcome: climate change mitigation (CCM) patents, as a
#      share of all patents (specialisation, size-neutral) and per person
# Same setup as section 12: T = EPS carbon price score, size = log population (2020), the slides'
# kitchen sink, standardised coefficients, HC1 SEs
#
# Run after generate_eps_stringency.py, regress_kitchen_sink.py, fetch_cpl_rdd.py, fetch_patents.py

output_filename = 'output/regressions/subsidy_tax_innovation.csv'

RAW_CONTROLS = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_1995', 'land_area', 'gdppc']
KITCHEN_SINK = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density', 'gdppc']
CONTROLS = {'none': [], 'kitchen_sink': KITCHEN_SINK}
# China, India and South Africa come from national sources of different scope (China's are R&D
# expenditure by industry from the S&T yearbook); the rest are IEA budgets or, for the US, DOE budgets
SAMPLES = {'full': [], 'no_us_chn_ind': ['usa', 'chn', 'ind'], 'no_national_sources': ['chn', 'ind', 'zaf']}
EPS_PERIODS = {'2020': 'output/data/eps_stringency_2020.csv',
               '2015_2020': 'output/data/eps_stringency_2015_2020_mean.csv'}
RDD_YEARS = range(2015, 2021)
PATENT_YEARS = range(2015, 2020)  # priority years after 2019 are truncated by publication lags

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

###### DATA #######

base = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')[['n', 'pop']]
controls = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n'] + RAW_CONTROLS]
wb = pd.read_csv('input/kitchen_sink/wb_indicators.csv')
gdp_ppp = wb[wb['indicator'] == 'NY.GDP.MKTP.PP.CD'].rename(columns={'value': 'gdp_ppp'})[['n', 'year', 'gdp_ppp']]

# CPL RD&D, million USD (2024 prices, PPP), long by country, year and technology group
cpl = pd.read_excel('input/cpl_rdd/cpl_rdd.xlsx', sheet_name='RDD_PPP2024$', na_values='..')
cpl = cpl[cpl['COUNTRY'].isin(CPL_TO_ISO3) & cpl['FLOW'].str[:7].isin(GROUPS)]
cpl = cpl.melt(id_vars=['COUNTRY', 'FLOW'], value_vars=[c for c in cpl.columns if isinstance(c, int)],
               var_name='year', value_name='rdd').dropna(subset=['rdd'])
cpl['n'] = cpl['COUNTRY'].map(CPL_TO_ISO3)
cpl['group'] = cpl['FLOW'].str[:7].map(GROUPS)
cpl = cpl[cpl['year'].isin(RDD_YEARS)].merge(gdp_ppp, on=['n', 'year'], how='left')
# China's energy efficiency budget is ~8x its usual level in 2015, 2017, 2018 and 2023 (32-36bn vs
# 4-5bn in the years between), which looks like a data error: drop those years
china_ee = (cpl['n'] == 'chn') & (cpl['group'] == 'efficiency')
bad = china_ee & cpl['year'].isin([2015, 2017, 2018])
assert (cpl.loc[bad, 'rdd'] > 5 * cpl.loc[china_ee & ~bad, 'rdd'].max()).all(), "China's efficiency jumps have changed"
cpl = cpl[~bad]
# each group's mean share of GDP over the years it reports (China has no renewables after 2019),
# summed across groups
cpl['pct_gdp'] = 100 * cpl['rdd'] * 1e6 / cpl['gdp_ppp']
group_pct = cpl.groupby(['n', 'group'])['pct_gdp'].mean().unstack()
LOW_CARBON = [g for g in GROUPS.values() if g != 'fossil']  # the IEA convention, as in section 9
EX_NUCLEAR = ['efficiency', 'renewables', 'hydrogen', 'power_storage', 'cross_cutting']
rdd = pd.DataFrame({'cpl_rdd': group_pct[LOW_CARBON].sum(axis=1, min_count=1),
                    'cpl_rdd_ex_nuc': group_pct[EX_NUCLEAR].sum(axis=1, min_count=1),
                    'cpl_nuclear_share': group_pct['nuclear'] / group_pct[LOW_CARBON].sum(axis=1)}).reset_index()

# OECD patents, fractional counts by inventor country
pat = pd.read_csv('input/patents/oecd_env_patents.csv')
pat = pat[pat['SIZE'] == 'TWO']
pat['n'] = pat['REF_AREA'].str.lower()
period_sum = lambda years: pat[pat['TIME_PERIOD'].isin(years)].pivot_table(
    index='n', columns='TECH', values='OBS_VALUE', aggfunc='sum')
recent = period_sum(PATENT_YEARS)
patents = pd.DataFrame({'ccm_share': 100 * recent['CCM'] / recent['TOT'],
                        'ene_share': 100 * recent['ENE'] / recent['TOT'],
                        'ccm': recent['CCM'] / len(PATENT_YEARS)}).reset_index()

###### REGRESSIONS #######

standardise = lambda x: (x - x.mean()) / x.std()

def outcomes(df):
    T = df['eps_carbon_price']
    def tilt(a):
        has = a.notna()
        return (standardise(a[has]) - standardise(T[has])).reindex(df.index)
    out = {
        'carbon_price': T,
        'nonprice_share': df['eps_nonprice'] / (df['eps_nonprice'] + T),
        'rd_share': df['RD_SUB'] / (df['RD_SUB'] + T),
        'rd_level': df['RD_SUB'],
    }
    for k in ['cpl_rdd', 'cpl_rdd_ex_nuc']:
        out[f'log_{k}'] = np.log(df[k])
        out[f'log_{k}_tilt'] = tilt(np.log(df[k]))
    out['ccm_share'] = df['ccm_share']
    out['ene_share'] = df['ene_share']
    out['log_ccm_pc'] = np.log(df['ccm'] / df['pop'])
    out['log_ccm_pc_tilt'] = tilt(np.log(df['ccm'] / df['pop']))
    out['ccm_share_tilt'] = tilt(df['ccm_share'])
    return out

rows = []
for period, eps_file in EPS_PERIODS.items():
    df = (pd.read_csv(eps_file).merge(base, on='n', how='left').merge(controls, on='n', how='left')
          .merge(rdd, on='n', how='left').merge(patents, on='n', how='left'))
    df['log_pop'] = np.log(df['pop'])
    df['ff_assets_pc'] = df['ff_assets_1995'] * 1e12 / df['pop']
    df['pop_density'] = df['pop'] / (df['land_area'] * 1e6)
    if period == '2020':
        print(f"\nCPL RD&D for {df['cpl_rdd'].notna().sum()} of {len(df)} EPS countries; missing "
              f"{df.loc[df['cpl_rdd'].isna(), 'n'].tolist()}. Patents for {df['ccm_share'].notna().sum()}")
        print(df.loc[df['n'].isin(['usa', 'chn', 'ind', 'zaf', 'jpn', 'deu', 'fra', 'nor']),
                     ['n', 'cpl_rdd', 'cpl_rdd_ex_nuc', 'cpl_nuclear_share', 'ccm_share']]
              .round(3).to_string(index=False))
    for outcome, y in outcomes(df).items():
        for controls_name, control_cols in CONTROLS.items():
            for sample, excluded in SAMPLES.items():
                d = df.assign(y=y)[~df['n'].isin(excluded)][['n', 'y', 'log_pop'] + control_cols].dropna()
                X = standardise(d[['log_pop'] + control_cols])
                m = sm.OLS(standardise(d['y']), sm.add_constant(X)).fit(cov_type='HC1')
                row = {'period': period, 'outcome': outcome, 'controls': controls_name, 'sample': sample,
                       'coef': m.params['log_pop'], 'se': m.bse['log_pop'], 'pval': m.pvalues['log_pop'],
                       'n_obs': int(m.nobs)}
                rows.append(row)

###### SAVE ################

out = pd.DataFrame(rows)
out.to_csv(output_filename, index=False)
star = lambda p: '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
out['cell'] = out.apply(lambda r: f"{r['coef']:+.2f}{star(r['pval'])} ({r['n_obs']})", axis=1)
pd.set_option('display.width', 250)
for period in EPS_PERIODS:
    for sample in SAMPLES:
        print(f"\nCoefficient on log population, EPS {period}, sample {sample} (N in brackets)")
        print(out[(out['period'] == period) & (out['sample'] == sample)].pivot_table(
            index='outcome', columns='controls', values='cell', aggfunc='first', sort=False).to_string())
print(f"\nSaved to {output_filename}")
