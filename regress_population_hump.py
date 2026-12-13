import json
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import t as tdist

# The model with constant per capita damages (slides_subsidy_tax/empirical_results.md) predicts, in
# population: taxes hump-shaped (with a fixed cost of taxing, size predicts whether a country prices
# carbon but not how much), subsidies rising with no hump, and a subsidy / tax ratio rising with size.
# Size = log population (2020). For each outcome:
#   linear     standardised coefficient on log population
#   quadratic  log population and its square, with the Lind & Mehlum (2010) test for an inverted U on
#              [min, max] of the sample's log population: slope > 0 at the min and < 0 at the max; p is the
#              larger of the two one-sided p-values (t with the residual df). Peak = exp(-b1 / 2 b2), millions
# each raw and with the slides' controls (GDP per capita, Gini, corruption, democracy, fossil assets per
# capita, population density; standardised), HC1 SEs.
# Outcomes, EPS sample (40 OECD + BRIICS countries, 2020; also without the US, China and India):
#   subsidies  EPS non-price score and its R&D and deployment pieces, log low-carbon public RD&D % GDP
#              (Climate Policy Lab, 2015-2020 mean), CCM share of patents filed in 2+ offices (2015-19)
#   taxes      EPS carbon price score, Dolphin & Merkle price (ecp_all_jurGHG_usd_k, 2020)
#   ratios     EPS share s/(s+T); z(s) - z(T) with T = EPS score, Dolphin price, log(1 + Dolphin price),
#              and the rank version (ranks z-scored)
# World sample (every Dolphin jurisdiction with population and own damages): the Dolphin price, whether it
# is positive (linear probability; also a probit, average marginal effect) and log price given positive.
# Also: the subsidy coefficient with each control added on its own, to see which one turns it positive
#
# Run from the repo root after generate_eps_stringency.py, regress_kitchen_sink.py, fetch_cpl_rdd.py and
# fetch_patents.py:
#   poetry run python regress_population_hump.py
# Writes output/regressions/population_hump.csv, population_hump_probit.csv and
# population_hump_one_control.csv

output_filename = 'output/regressions/population_hump.csv'
probit_filename = 'output/regressions/population_hump_probit.csv'
one_control_filename = 'output/regressions/population_hump_one_control.csv'

RAW_CONTROLS = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_1995', 'land_area', 'gdppc']
KITCHEN_SINK = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density', 'gdppc']
CONTROLS = {'none': [], 'kitchen_sink': KITCHEN_SINK}
BIG3 = ['usa', 'chn', 'ind']
RDD_YEARS = range(2015, 2021)
PATENT_YEARS = range(2015, 2020)  # priority years after 2019 are truncated by publication lags

# same mapping, groups and cleaning as regress_subsidy_tax_innovation.py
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

###### DATA #######

base = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')[['n', 'pop', 'scc_mid_spec2']]
controls = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n'] + RAW_CONTROLS]
wb = pd.read_csv('input/kitchen_sink/wb_indicators.csv')
gdp_ppp = wb[wb['indicator'] == 'NY.GDP.MKTP.PP.CD'].rename(columns={'value': 'gdp_ppp'})[['n', 'year', 'gdp_ppp']]

# Dolphin & Merkle, all GHG, national jurisdictions, 2020
iso = json.load(open('input/dolphin_to_iso3.json'))
dol = pd.read_csv('input/carbon_pricing/carbon_pricing_dolphin.csv')
dol = dol[dol['jurisdiction'].isin(iso) & (dol['year'] == 2020)]
dol['n'] = dol['jurisdiction'].map(iso).str.lower()
dol = dol[['n', 'ecp_all_jurGHG_usd_k']].rename(columns={'ecp_all_jurGHG_usd_k': 'dolphin'})

# CPL low-carbon RD&D, % of GDP (PPP), each group's mean over 2015-2020 summed across groups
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
rdd = (cpl.groupby(['n', 'group'])['pct_gdp'].mean().unstack()[LOW_CARBON].sum(axis=1, min_count=1)
       .rename('cpl_rdd').reset_index())

# OECD patents, fractional counts by inventor country
pat = pd.read_csv('input/patents/oecd_env_patents.csv')
pat = pat[(pat['SIZE'] == 'TWO') & pat['TIME_PERIOD'].isin(PATENT_YEARS)]
pat['n'] = pat['REF_AREA'].str.lower()
recent = pat.pivot_table(index='n', columns='TECH', values='OBS_VALUE', aggfunc='sum')
patents = (100 * recent['CCM'] / recent['TOT']).rename('ccm_share').reset_index()

def prep(df):
    df = df.copy()
    df['log_pop'] = np.log(df['pop'])
    df['ff_assets_pc'] = df['ff_assets_1995'] * 1e12 / df['pop']  # US$ per person
    df['pop_density'] = df['pop'] / (df['land_area'] * 1e6)  # people per sq. km
    return df

standardise = lambda x: (x - x.mean()) / x.std()

eps = prep(pd.read_csv('output/data/eps_stringency_2020.csv')
           .merge(base, on='n', how='left').merge(controls, on='n', how='left').merge(rdd, on='n', how='left')
           .merge(patents, on='n', how='left').merge(dol, on='n', how='left'))
assert len(eps) == 40 and eps[['pop', 'dolphin']].notna().all().all()
eps['deploy'] = (eps['TRADESCH_RENEW'] + (eps['FIT_SOLAR'] + eps['FIT_WIND']) / 2) / 2
eps['log_cpl_rdd'] = np.log(eps['cpl_rdd'])

# world: every Dolphin jurisdiction with population and own damages (the slides' Dolphin sample)
world = prep(dol.merge(base.dropna(subset=['scc_mid_spec2']), on='n').merge(controls, on='n', how='left'))
world['dolphin_pos'] = (world['dolphin'] > 0).astype(float)
world['log_dolphin'] = np.log(world['dolphin'].where(world['dolphin'] > 0))

def add_ratios(df):
    # tilts are z-scored within the sample they're estimated on
    df = df.copy()
    s, T = df['eps_nonprice'], df['eps_carbon_price']
    df['share_eps'] = s / (s + T)  # undefined for Russia (0 on both)
    df['tilt_eps'] = standardise(s) - standardise(T)
    df['tilt_dolphin'] = standardise(s) - standardise(df['dolphin'])
    df['tilt_dolphin_log1p'] = standardise(s) - standardise(np.log1p(df['dolphin']))
    df['tilt_dolphin_rank'] = standardise(s.rank()) - standardise(df['dolphin'].rank())
    return df

SAMPLES = {'eps': add_ratios(eps), 'eps_no_big3': add_ratios(eps[~eps['n'].isin(BIG3)]), 'world': world}
OUTCOMES = {
    'eps': {
        'eps_nonprice': 'subsidy', 'RD_SUB': 'subsidy', 'deploy': 'subsidy', 'log_cpl_rdd': 'subsidy',
        'ccm_share': 'subsidy', 'eps_carbon_price': 'tax', 'dolphin': 'tax', 'share_eps': 'ratio',
        'tilt_eps': 'ratio', 'tilt_dolphin': 'ratio', 'tilt_dolphin_log1p': 'ratio', 'tilt_dolphin_rank': 'ratio',
    },
    'world': {'dolphin': 'tax', 'dolphin_pos': 'tax_entry', 'log_dolphin': 'tax_magnitude'},
}
OUTCOMES['eps_no_big3'] = OUTCOMES['eps']

###### REGRESSIONS #######

def design(d, control_cols, quadratic):
    X = d[['log_pop'] + control_cols].copy()
    if control_cols:
        X[control_cols] = standardise(X[control_cols])
    if quadratic:
        X.insert(1, 'log_pop2', d['log_pop'] ** 2)
    return sm.add_constant(X)

def hump(r, d):
    b1, b2 = r.params['log_pop'], r.params['log_pop2']
    V = r.cov_params().loc[['log_pop', 'log_pop2'], ['log_pop', 'log_pop2']].values
    def t_at(x0):
        g = np.array([1, 2 * x0])
        return (b1 + 2 * b2 * x0) / np.sqrt(g @ V @ g)
    t_min, t_max = t_at(d['log_pop'].min()), t_at(d['log_pop'].max())
    p_inverted_u = max(tdist.sf(t_min, r.df_resid), tdist.cdf(t_max, r.df_resid))
    peak = np.exp(-b1 / (2 * b2)) / 1e6 if b2 < 0 else np.nan
    in_range = d['pop'].min() / 1e6 < peak < d['pop'].max() / 1e6
    return dict(b_logpop2=b2, se_logpop2=r.bse['log_pop2'], p_logpop2=r.pvalues['log_pop2'],
                slope_t_at_min=t_min, slope_t_at_max=t_max, p_inverted_u=p_inverted_u,
                peak_pop_m=peak if in_range else np.nan, n_above_peak=int((d['pop'] / 1e6 > peak).sum()) if in_range else np.nan)

rows = []
for sample, df in SAMPLES.items():
    for y, kind in OUTCOMES[sample].items():
        for controls_name, control_cols in CONTROLS.items():
            d = df[['n', 'pop', 'log_pop', y] + control_cols].dropna()
            lin = sm.OLS(d[y], design(d, control_cols, False)).fit(cov_type='HC1')
            quad = sm.OLS(d[y], design(d, control_cols, True)).fit(cov_type='HC1')
            rows.append(dict(sample=sample, outcome=y, kind=kind, controls=controls_name, n_obs=int(lin.nobs),
                             std_coef=lin.params['log_pop'] * d['log_pop'].std() / d[y].std(),
                             std_se=lin.bse['log_pop'] * d['log_pop'].std() / d[y].std(),
                             p=lin.pvalues['log_pop'], **hump(quad, d), r2_quadratic=quad.rsquared))
out = pd.DataFrame(rows)

# entry: probit of 1[Dolphin price > 0] on log population (and its square), world sample
probit_rows = []
for controls_name, control_cols in CONTROLS.items():
    d = world[['dolphin_pos', 'pop', 'log_pop'] + control_cols].dropna()
    for quadratic in [False, True]:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            r = sm.Probit(d['dolphin_pos'], design(d, control_cols, quadratic)).fit(disp=0, cov_type='HC1')
        row = dict(controls=controls_name, quadratic=quadratic, n_obs=int(r.nobs), n_positive=int(d['dolphin_pos'].sum()),
                   b_logpop=r.params['log_pop'], p_logpop=r.pvalues['log_pop'],
                   b_logpop2=r.params.get('log_pop2', np.nan), p_logpop2=r.pvalues.get('log_pop2', np.nan))
        if not quadratic:
            ame = r.get_margeff().summary_frame().loc['log_pop']
            row.update(ame_logpop=ame['dy/dx'], ame_p=ame['Pr(>|z|)'])
        probit_rows.append(row)
probit = pd.DataFrame(probit_rows)

# which control turns the subsidy slope positive: each added on its own, EPS sample
one_rows = []
for y in ['eps_nonprice', 'share_eps']:
    for c in [None] + KITCHEN_SINK:
        cols = [c] if c else []
        d = SAMPLES['eps'][['log_pop', y] + cols].dropna()
        r = sm.OLS(d[y], design(d, cols, False)).fit(cov_type='HC1')
        one_rows.append(dict(outcome=y, control=c or 'none', n_obs=int(r.nobs),
                             std_coef=r.params['log_pop'] * d['log_pop'].std() / d[y].std(), p=r.pvalues['log_pop']))
one = pd.DataFrame(one_rows)

###### OUTPUT #######

out.to_csv(output_filename, index=False)
probit.to_csv(probit_filename, index=False)
one.to_csv(one_control_filename, index=False)

pd.set_option('display.width', 250)
cols = ['sample', 'outcome', 'controls', 'n_obs', 'std_coef', 'p', 'b_logpop2', 'p_logpop2', 'p_inverted_u',
        'peak_pop_m', 'n_above_peak']
print(out[cols].round(3).to_string(index=False))
print('\nProbit, 1[Dolphin price > 0], world')
print(probit.round(3).to_string(index=False))
print('\nSubsidy coefficient on log population, one control at a time (EPS)')
print(one.round(3).to_string(index=False))
print(f'\nWrote {output_filename}, {probit_filename}, {one_control_filename}')
