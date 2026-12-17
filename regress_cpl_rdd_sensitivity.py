import numpy as np
import pandas as pd
import statsmodels.api as sm

# How robust is prediction 1 with Climate Policy Lab R&D spending (regress_subsidy_tax_innovation.py)?
# Two outcomes:
#   rdd   low-carbon public energy RD&D as % of GDP (in logs unless the form says otherwise)
#   tilt  z(rdd) - z(T), T = EPS carbon price score, z-scored within the estimation sample
# The baseline (log population, kitchen-sink controls, all EPS countries with CPL data, RD&D averaged
# over 2015-2020, low-carbon = total minus fossil fuels, EPS 2020) is varied one dimension at a time:
#   definition  which technology groups count as low-carbon
#   years       the RD&D averaging window
#   form        log, level or rank of RD&D (and of T in the tilt)
#   size        log population, population share, log GDP (PPP)
#   controls    none, GDP per capita only, kitchen sink, kitchen sink minus one control
#   sample      dropping groups of countries, and every country one at a time (jackknife)
#   eps         EPS 2020 or the 2015-2020 mean, for T
# Standardised coefficient on size, HC1 SEs
#
# Run after regress_kitchen_sink.py, generate_eps_stringency.py and fetch_cpl_rdd.py

output_filename = 'output/regressions/cpl_rdd_sensitivity.csv'

RAW_CONTROLS = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_1995', 'land_area', 'gdppc']
KITCHEN_SINK = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density', 'gdppc']

CPL_TO_ISO3 = {
    'AUSTRALIA': 'aus', 'AUSTRIA': 'aut', 'BELGIUM': 'bel', 'BRAZIL': 'bra', 'CANADA': 'can', 'CHILE': 'chl',
    'CZECH REPUBLIC': 'cze', 'DENMARK': 'dnk', 'ESTONIA': 'est', 'FINLAND': 'fin', 'FRANCE': 'fra',
    'GERMANY': 'deu', 'GREECE': 'grc', 'HUNGARY': 'hun', 'IRELAND': 'irl', 'ITALY': 'ita', 'JAPAN': 'jpn',
    'KOREA': 'kor', 'LITHUANIA': 'ltu', 'LUXEMBOURG': 'lux', 'MEXICO': 'mex', 'NETHERLANDS': 'nld',
    'NEW ZEALAND': 'nzl', 'NORWAY': 'nor', 'POLAND': 'pol', 'PORTUGAL': 'prt', 'SLOVAK REPUBLIC': 'svk',
    'SPAIN': 'esp', 'SWEDEN': 'swe', 'SWITZERLAND': 'che', 'TURKEY': 'tur', 'UNITED KINGDOM': 'gbr',
    'UNITED STATES': 'usa', 'RUSSIA': 'rus', 'INDIA': 'ind', 'CHINA': 'chn', 'SOUTH AFRICA': 'zaf',
}
GROUPS = {'GROUP 1': 'efficiency', 'GROUP 2': 'fossil', 'GROUP 3': 'renewables', 'GROUP 4': 'nuclear',
          'GROUP 5': 'hydrogen', 'GROUP 6': 'power_storage', 'GROUP 7': 'cross_cutting', 'GROUP 8': 'unallocated'}
ALL = list(GROUPS.values())
DEFINITIONS = {
    'low_carbon': [g for g in ALL if g != 'fossil'],  # baseline, the IEA convention
    'ex_nuclear': [g for g in ALL if g not in ('fossil', 'nuclear')],
    'ex_nuclear_unallocated': [g for g in ALL if g not in ('fossil', 'nuclear', 'unallocated')],
    'renewables_efficiency': ['renewables', 'efficiency'],
    'total_incl_fossil': ALL,
}
YEARS = {'2015_2020': range(2015, 2021), '2020': [2020], '2018_2020': range(2018, 2021),
         '2016_2019': range(2016, 2020), '2010_2014': range(2010, 2015)}
SAMPLES = {'full': [], 'no_us_chn_ind': ['usa', 'chn', 'ind'], 'no_chn_ind_zaf': ['chn', 'ind', 'zaf'],
           'no_chn': ['chn'], 'no_usa': ['usa'], 'iea_members_only': ['chn', 'ind', 'zaf', 'bra']}
BASE = dict(definition='low_carbon', years='2015_2020', form='log', size='log_pop', controls='kitchen_sink',
            sample='full', eps='2020')

###### DATA #######

base = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')[['n', 'pop']]
controls = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n'] + RAW_CONTROLS]
wb = pd.read_csv('input/kitchen_sink/wb_indicators.csv')
gdp_ppp = wb[wb['indicator'] == 'NY.GDP.MKTP.PP.CD'].rename(columns={'value': 'gdp_ppp'})[['n', 'year', 'gdp_ppp']]

cpl = pd.read_excel('input/cpl_rdd/cpl_rdd.xlsx', sheet_name='RDD_PPP2024$', na_values='..')
cpl = cpl[cpl['COUNTRY'].isin(CPL_TO_ISO3) & cpl['FLOW'].str[:7].isin(GROUPS)]
cpl = cpl.melt(id_vars=['COUNTRY', 'FLOW'], value_vars=[c for c in cpl.columns if isinstance(c, int)],
               var_name='year', value_name='rdd').dropna(subset=['rdd'])
cpl['n'] = cpl['COUNTRY'].map(CPL_TO_ISO3)
cpl['group'] = cpl['FLOW'].str[:7].map(GROUPS)
cpl = cpl.merge(gdp_ppp, on=['n', 'year'], how='left')
# China's energy efficiency jumps ~8x in 2015, 2017 and 2018 (as in regress_subsidy_tax_innovation.py)
cpl = cpl[~((cpl['n'] == 'chn') & (cpl['group'] == 'efficiency') & cpl['year'].isin([2015, 2017, 2018]))]
cpl['pct_gdp'] = 100 * cpl['rdd'] * 1e6 / cpl['gdp_ppp']

def rdd_measure(definition, years):
    # each group's mean share of GDP over the years it reports, summed over the definition's groups
    g = cpl[cpl['year'].isin(YEARS[years])].groupby(['n', 'group'])['pct_gdp'].mean().unstack()
    return g.reindex(columns=DEFINITIONS[definition]).sum(axis=1, min_count=1).rename('rdd')

eps = {p: pd.read_csv(f) for p, f in [('2020', 'output/data/eps_stringency_2020.csv'),
                                      ('2015_2020', 'output/data/eps_stringency_2015_2020_mean.csv')]}
gdp_2020 = gdp_ppp[gdp_ppp['year'] == 2020][['n', 'gdp_ppp']]
world_pop = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv').query("n == 'wld'")['pop'].iloc[0]

def frame(spec):
    df = (eps[spec['eps']][['n', 'eps_carbon_price']].merge(base, on='n', how='left')
          .merge(controls, on='n', how='left').merge(gdp_2020, on='n', how='left')
          .merge(rdd_measure(spec['definition'], spec['years']), on='n', how='left'))
    df['log_pop'] = np.log(df['pop'])
    df['pop_share'] = 100 * df['pop'] / world_pop
    df['log_gdp'] = np.log(df['gdp_ppp'])
    df['ff_assets_pc'] = df['ff_assets_1995'] * 1e12 / df['pop']
    df['pop_density'] = df['pop'] / (df['land_area'] * 1e6)
    return df

###### REGRESSIONS #######

standardise = lambda x: (x - x.mean()) / x.std()

def control_cols(name):
    if name == 'none':
        return []
    if name == 'gdppc':
        return ['gdppc']
    if name == 'kitchen_sink':
        return KITCHEN_SINK
    return [c for c in KITCHEN_SINK if c != name.removeprefix('ks_minus_')]

def run(spec, excluded=None):
    df = frame(spec)
    cols = control_cols(spec['controls'])
    excluded = SAMPLES[spec['sample']] if excluded is None else excluded
    d = df[~df['n'].isin(excluded)][['n', 'rdd', 'eps_carbon_price', spec['size']] + cols].dropna()
    d = d[d['rdd'] > 0]
    transform = {'log': np.log, 'level': lambda x: x, 'rank': lambda x: x.rank()}[spec['form']]
    r = transform(d['rdd'])
    t = d['eps_carbon_price'].rank() if spec['form'] == 'rank' else d['eps_carbon_price']
    res = {}
    for outcome, y in [('rdd', r), ('tilt', standardise(r) - standardise(t))]:
        m = sm.OLS(standardise(y), sm.add_constant(standardise(d[[spec['size']] + cols]))).fit(cov_type='HC1')
        res[outcome] = (m.params[spec['size']], m.pvalues[spec['size']], int(m.nobs))
    return res, d['n'].tolist()

VARIATIONS = {
    'definition': list(DEFINITIONS),
    'years': list(YEARS),
    'form': ['log', 'level', 'rank'],
    'size': ['log_pop', 'pop_share', 'log_gdp'],
    'controls': ['none', 'gdppc', 'kitchen_sink'] + [f'ks_minus_{c}' for c in KITCHEN_SINK],
    'sample': list(SAMPLES),
    'eps': ['2020', '2015_2020'],
}

rows = []
for dim, values in VARIATIONS.items():
    for v in values:
        spec = {**BASE, dim: v}
        res, _ = run(spec)
        for outcome, (b, p, n) in res.items():
            rows.append({'dimension': dim, 'value': v, 'outcome': outcome, 'coef': b, 'pval': p, 'n_obs': n})

# jackknife on the baseline and on a no-controls version
for controls_name in ['kitchen_sink', 'none']:
    spec = {**BASE, 'controls': controls_name}
    _, countries = run(spec)
    for c in countries:
        res, _ = run(spec, excluded=[c])
        for outcome, (b, p, n) in res.items():
            rows.append({'dimension': f'jackknife_{controls_name}', 'value': c, 'outcome': outcome,
                         'coef': b, 'pval': p, 'n_obs': n})

###### SAVE ################

out = pd.DataFrame(rows)
out.to_csv(output_filename, index=False)
star = lambda p: '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
out['cell'] = out.apply(lambda r: f"{r['coef']:+.2f}{star(r['pval'])} ({r['n_obs']})", axis=1)
pd.set_option('display.width', 200)
print(f"Baseline: {BASE}")
print(out[~out['dimension'].str.startswith('jackknife')].pivot_table(
    index=['dimension', 'value'], columns='outcome', values='cell', aggfunc='first', sort=False).to_string())
for dim in [d for d in out['dimension'].unique() if d.startswith('jackknife')]:
    print(f"\n{dim}: range of coefficients dropping one country at a time")
    for outcome in ['rdd', 'tilt']:
        j = out[(out['dimension'] == dim) & (out['outcome'] == outcome)].sort_values('coef')
        lo, hi = j.iloc[0], j.iloc[-1]
        print(f"  {outcome}: {lo['coef']:+.2f} (drop {lo['value']}) to {hi['coef']:+.2f} (drop {hi['value']}); "
              f"p < 0.1 in {(j['pval'] < 0.1).sum()} of {len(j)}, p < 0.05 in {(j['pval'] < 0.05).sum()}")
print(f"\nSaved to {output_filename}")
