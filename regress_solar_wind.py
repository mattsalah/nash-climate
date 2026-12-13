import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

# Solar vs wind. Solar equipment is highly traded and mostly made in China; wind turbines are bulky
# and mostly built near where they're installed (world exports are ~1.2x the value of world solar
# installations but ~0.3x for wind, BACI 2015-2020). If support is industrial policy, it should
# favour wind in large markets (which can host the plants) and track a domestic wind industry,
# while solar support mostly pays importers. Four tests:
#   1. size gradient by 5-year period, 1991-2020, in EPS solar vs wind feed-in support (FIT_SOLAR,
#      FIT_WIND, 0-6) and their difference
#   2. 2016-2020 feed-in support on the 2015-2020 domestic supply share of installations
#      (generate_local_supply.py), solar on solar and wind on wind, with the cross pairs as placebos
#   3. size gradient by period in IEA public RD&D on solar (C1) and wind (C2), as % of GDP, and the
#      solar share of solar + wind RD&D (IEA members only; fetch_iea_rdd.py)
#   4. size gradient by period in patent specialisation: solar PV and wind shares of all patents,
#      families in 2+ offices (fetch_patents.py; priority years to 2019, later ones are truncated)
# Size = log population (2020). Controls = the slides' kitchen sink with period-mean GDP per capita.
# Standardised coefficients and slopes per SD of the regressor, HC1 SEs; the trend is the change in
# slope per period from a pooled regression with period fixed effects (SEs clustered by country)

output_filename = 'output/regressions/solar_wind.csv'

PERIODS = {'1991_1995': range(1991, 1996), '1996_2000': range(1996, 2001), '2001_2005': range(2001, 2006),
           '2006_2010': range(2006, 2011), '2011_2015': range(2011, 2016), '2016_2020': range(2016, 2021)}
PATENT_PERIODS = {'1991_1995': range(1991, 1996), '1996_2000': range(1996, 2001), '2001_2005': range(2001, 2006),
                  '2006_2010': range(2006, 2011), '2011_2015': range(2011, 2016), '2016_2020': range(2016, 2020)}
FIXED = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density']
CONTROLS = {'none': [], 'kitchen_sink': FIXED + ['gdppc_period']}
SAMPLES = {'full': [], 'no_us_chn_ind': ['usa', 'chn', 'ind']}

###### DATA #######

def period_of(year, periods=PERIODS):
    for p, years in periods.items():
        if year in years:
            return p

raw = pd.read_csv('input/policy_stringency/oecd_eps.csv', usecols=['REF_AREA', 'CLIM_POL', 'TIME_PERIOD', 'OBS_VALUE'])
eps = raw.pivot_table(index=['REF_AREA', 'TIME_PERIOD'], columns='CLIM_POL', values='OBS_VALUE').reset_index()
eps = eps.rename(columns={'REF_AREA': 'n', 'TIME_PERIOD': 'year'})
eps['n'] = eps['n'].str.lower()
eps['fit_wind_minus_solar'] = eps['FIT_WIND'] - eps['FIT_SOLAR']

wb = pd.read_csv('input/kitchen_sink/wb_indicators.csv')
gdppc = wb[wb['indicator'] == 'NY.GDP.PCAP.KD'][['n', 'year', 'value']].rename(columns={'value': 'gdppc_period'})
eps = eps.merge(gdppc, on=['n', 'year'], how='left')

# IEA public RD&D on solar and wind as % of GDP (GDP backed out of the IEA's own ratio)
iea_to_iso3 = json.load(open('input/iea_to_iso3.json'))
rdd = pd.read_csv('input/iea_rdd/iea_rdd_public.csv')
rdd = rdd[rdd['technology_code'].isin(['TOTAL', 'C1', 'C2'])].pivot_table(
    index=['country', 'year'], columns='technology_code', values='value').reset_index()
rdd = rdd[rdd['TOTAL'] > 0].merge(pd.read_csv('input/iea_rdd/iea_rdd_gdp.csv'), on=['country', 'year'])
rdd = rdd[rdd['rdd_per_thousand_gdp'] > 0]
rdd['gdp'] = rdd['TOTAL'] / (rdd['rdd_per_thousand_gdp'] / 1000)
rdd['n'] = rdd['country'].map(iea_to_iso3)
rdd = rdd.rename(columns={'C1': 'rdd_solar', 'C2': 'rdd_wind'})[['n', 'year', 'rdd_solar', 'rdd_wind', 'gdp']]

# patents (families in 2+ offices) by technology
pat = pd.read_csv('input/patents/oecd_env_patents.csv')
pat = pat[pat['SIZE'] == 'TWO']
pat['n'] = pat['REF_AREA'].str.lower()
pat['period'] = pat['TIME_PERIOD'].map(lambda y: period_of(y, PATENT_PERIODS))
pat = pat.dropna(subset=['period']).pivot_table(index=['n', 'period'], columns='TECH', values='OBS_VALUE',
                                                aggfunc='sum').reset_index()
pat['pat_solar_share'] = 100 * pat['ENE_RE_PV'] / pat['TOT']
pat['pat_wind_share'] = 100 * pat['ENE_RE_WI'] / pat['TOT']
pat['pat_wind_minus_solar'] = pat['pat_wind_share'] - pat['pat_solar_share']
pat = pat[['n', 'period', 'pat_solar_share', 'pat_wind_share', 'pat_wind_minus_solar']]

# period panel
eps['period'] = eps['year'].map(period_of)
panel = (eps.dropna(subset=['period']).groupby(['n', 'period'])
         [['FIT_SOLAR', 'FIT_WIND', 'fit_wind_minus_solar', 'gdppc_period']].mean().reset_index())
rdd['period'] = rdd['year'].map(period_of)
r = rdd.dropna(subset=['period']).groupby(['n', 'period'])[['rdd_solar', 'rdd_wind', 'gdp']].sum()
r['rdd_solar_pct_gdp'] = 100 * r['rdd_solar'] / r['gdp']
r['rdd_wind_pct_gdp'] = 100 * r['rdd_wind'] / r['gdp']
r['rdd_solar_share'] = r['rdd_solar'] / (r['rdd_solar'] + r['rdd_wind'])
panel = panel.merge(r[['rdd_solar_pct_gdp', 'rdd_wind_pct_gdp', 'rdd_solar_share']].reset_index(),
                    on=['n', 'period'], how='left').merge(pat, on=['n', 'period'], how='left')

size = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')[['n', 'pop']]
fixed = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n', 'vdem_corruption', 'vdem_democracy', 'gini',
                                                             'ff_assets_1995', 'land_area']]
panel = panel.merge(size, on='n', how='left').merge(fixed, on='n', how='left')
panel['log_pop'] = np.log(panel['pop'])
panel['ff_assets_pc'] = panel['ff_assets_1995'] * 1e12 / panel['pop']
panel['pop_density'] = panel['pop'] / (panel['land_area'] * 1e6)
panel['t'] = panel['period'].map({p: i for i, p in enumerate(PERIODS)})

local = pd.read_csv('output/data/local_supply_2015_2020.csv')[['n', 'solar_domestic_low', 'solar_domestic_mid',
                                                              'wind_domestic_low', 'wind_domestic_mid']]

###### REGRESSIONS #######

standardise = lambda x: (x - x.mean()) / x.std()
rows = []

def ols(d, y, x, control_cols):
    X = sm.add_constant(standardise(d[[x] + control_cols]))
    slope = sm.OLS(d[y], X).fit(cov_type='HC1')
    std = sm.OLS(standardise(d[y]), X).fit(cov_type='HC1')
    return slope.params[x], slope.pvalues[x], std.params[x], std.pvalues[x]

# tests 1, 3, 4: size gradient by period
GRADIENT = {'1_feed_in': ['FIT_SOLAR', 'FIT_WIND', 'fit_wind_minus_solar'],
            '3_rdd': ['rdd_solar_pct_gdp', 'rdd_wind_pct_gdp', 'rdd_solar_share'],
            '4_patents': ['pat_solar_share', 'pat_wind_share', 'pat_wind_minus_solar']}
for test, outcomes in GRADIENT.items():
    for sample, excluded in SAMPLES.items():
        for controls_name, control_cols in CONTROLS.items():
            for y in outcomes:
                pooled = []
                for period, t in zip(PERIODS, range(len(PERIODS))):
                    d = panel[(panel['t'] == t) & ~panel['n'].isin(excluded)][['n', 't', y, 'log_pop'] + control_cols].dropna()
                    row = {'test': test, 'sample': sample, 'controls': controls_name, 'outcome': y, 'x': 'log_pop',
                           'period': period, 'n_obs': len(d)}
                    if len(d) > len(control_cols) + 8 and d[y].std() > 0:
                        b, p, bs, ps = ols(d, y, 'log_pop', control_cols)
                        row.update(slope=b, slope_p=p, std_coef=bs, std_p=ps)
                        pooled.append(d)
                    rows.append(row)
                d = pd.concat(pooled)
                d[['log_pop'] + control_cols] = standardise(d[['log_pop'] + control_cols])
                terms = ' + '.join(['log_pop + log_pop:t'] + [f'{c} * C(t)' for c in control_cols])
                m = smf.ols(f'{y} ~ C(t) + {terms}', data=d).fit(cov_type='cluster', cov_kwds={'groups': d['n']})
                rows.append({'test': test, 'sample': sample, 'controls': controls_name, 'outcome': y, 'x': 'log_pop',
                             'period': 'trend', 'n_obs': int(m.nobs), 'slope': m.params['log_pop:t'],
                             'slope_p': m.pvalues['log_pop:t']})

# test 2: 2016-2020 feed-in support on 2015-2020 domestic supply shares
cross = panel[panel['period'] == '2016_2020'].merge(local, on='n', how='left')
for sample, excluded in SAMPLES.items():
    for controls_name, control_cols in CONTROLS.items():
        for size_control in [False, True]:
            cols = control_cols + (['log_pop'] if size_control else [])
            for y in ['FIT_SOLAR', 'FIT_WIND', 'fit_wind_minus_solar']:
                for x in ['solar_domestic_low', 'solar_domestic_mid', 'wind_domestic_low', 'wind_domestic_mid']:
                    d = cross[~cross['n'].isin(excluded)][['n', y, x] + cols].dropna()
                    b, p, bs, ps = ols(d, y, x, cols)
                    rows.append({'test': '2_local_supply', 'sample': sample,
                                 'controls': controls_name + ('+log_pop' if size_control else ''), 'outcome': y,
                                 'x': x, 'period': '2016_2020', 'n_obs': len(d), 'slope': b, 'slope_p': p,
                                 'std_coef': bs, 'std_p': ps})

###### SAVE ################

out = pd.DataFrame(rows)
out.to_csv(output_filename, index=False)
star = lambda p: '' if pd.isna(p) else '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
fmt = lambda b, p: '' if pd.isna(b) else f"{b:+.2f}{star(p)}"
out['std_cell'] = out.apply(lambda r: fmt(r['std_coef'], r['std_p']) + f" ({r['n_obs']})", axis=1)
out['slope_cell'] = out.apply(lambda r: fmt(r['slope'], r['slope_p']), axis=1)
pd.set_option('display.width', 250)
for test in GRADIENT:
    for sample in SAMPLES:
        for controls_name in CONTROLS:
            o = out[(out['test'] == test) & (out['sample'] == sample) & (out['controls'] == controls_name)]
            print(f"\n=== test {test}, {sample}, controls {controls_name}: std coef on log pop (N) | slope, trend")
            print(o[o['period'] != 'trend'].pivot_table(index='outcome', columns='period', values='std_cell',
                                                        aggfunc='first', sort=False).to_string())
            print(o.pivot_table(index='outcome', columns='period', values='slope_cell', aggfunc='first',
                                sort=False).to_string())
o = out[out['test'] == '2_local_supply']
for sample in SAMPLES:
    print(f"\n=== test 2, local supply, {sample}: std coef of 2016-2020 feed-in support on domestic share (N)")
    print(o[o['sample'] == sample].pivot_table(index=['controls', 'outcome'], columns='x', values='std_cell',
                                               aggfunc='first', sort=False).to_string())
print("\nMean by period (full sample)")
m = panel.groupby('period')[[c for cs in GRADIENT.values() for c in cs]].mean().T.round(3)
print(m.to_string())
print(f"\nSaved to {output_filename}")
