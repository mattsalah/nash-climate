import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

# Prediction 1 (larger countries tilt toward subsidies) by 5-year period, 1991-2020. If the subsidy
# side is an innovation race, the tilt toward R&D should be strongest early on, when countries were
# vying to build clean-tech industries, and weaker later, when deployment subsidies mostly fund
# imported (largely Chinese) equipment
#
# Each EPS instrument is averaged over the period (oecd_eps.csv, all 40 countries every year), then
#   T  = carbon price score: mean of TAXCO2 and TRADESCH_CO2 (= eps_carbon_price)
#   s  = eps_nonprice (renewable trading schemes, R&D, solar and wind support), or one piece:
#        R&D (RD_SUB), feed-in (mean of FIT_SOLAR, FIT_WIND), deployment (feed-in + TRADESCH_RENEW)
#   share = s / (s + T), undefined where a country scores 0 on both, so N varies by period (before
#        2005 few countries price carbon and the share is mostly 1 or undefined)
# plus the CPL R&D spending tilt z(log low-carbon RD&D % GDP) - z(T) from 2001 (fetch_cpl_rdd.py)
# Size = log population (2020); also own damages (own-country SCC spec 2, 2020, as in the slides'
# damages gradients), the x column. Controls = the slides' kitchen sink (per capita fossil assets and
# population density) with GDP per capita replaced by its period mean, as in regress_eps_period_gradient.py
#
# Per period: standardised coefficient on size (with its SE, for the slides' coefficient plot), and the
# slope in outcome units per SD of size (comparable across periods). Trend: pooled country x period regression with period
# fixed effects, controls interacted with period, size x period index; SEs clustered by country

output_filename = 'output/regressions/pred1_periods.csv'

PERIODS = {'1991_1995': range(1991, 1996), '1996_2000': range(1996, 2001), '2001_2005': range(2001, 2006),
           '2006_2010': range(2006, 2011), '2011_2015': range(2011, 2016), '2016_2020': range(2016, 2021)}
FIXED = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density']
CONTROLS = {'none': [], 'kitchen_sink': FIXED + ['gdppc_period']}
SAMPLES = {'full': [], 'no_us_chn_ind': ['usa', 'chn', 'ind']}
X = ['log_pop', 'scc_mid_spec2']

###### DATA #######

raw = pd.read_csv('input/policy_stringency/oecd_eps.csv', usecols=['REF_AREA', 'CLIM_POL', 'TIME_PERIOD', 'OBS_VALUE'])
eps = raw.pivot_table(index=['REF_AREA', 'TIME_PERIOD'], columns='CLIM_POL', values='OBS_VALUE').reset_index()
eps = eps.rename(columns={'REF_AREA': 'n', 'TIME_PERIOD': 'year'})
eps['n'] = eps['n'].str.lower()
eps['T'] = (eps['TAXCO2'] + eps['TRADESCH_CO2']) / 2
eps['fit'] = (eps['FIT_SOLAR'] + eps['FIT_WIND']) / 2
eps['nonprice'] = (eps['TRADESCH_RENEW'] + (2 * eps['RD_SUB'] + eps['FIT_SOLAR'] + eps['FIT_WIND']) / 4) / 2
eps['deploy'] = (eps['TRADESCH_RENEW'] + eps['fit']) / 2
eps['rd'] = eps['RD_SUB']
check = eps[eps['year'] == 2020].merge(pd.read_csv('output/data/eps_stringency_2020.csv'), on='n')
assert np.allclose(check['T'], check['eps_carbon_price']) and np.allclose(check['nonprice'], check['eps_nonprice'])

wb = pd.read_csv('input/kitchen_sink/wb_indicators.csv')
gdppc = wb[wb['indicator'] == 'NY.GDP.PCAP.KD'][['n', 'year', 'value']].rename(columns={'value': 'gdppc_period'})
gdp_ppp = wb[wb['indicator'] == 'NY.GDP.MKTP.PP.CD'][['n', 'year', 'value']].rename(columns={'value': 'gdp_ppp'})

# CPL low-carbon RD&D (total minus fossil) as % of GDP, by year, as in regress_cpl_rdd_sensitivity.py
CPL_TO_ISO3 = {
    'AUSTRALIA': 'aus', 'AUSTRIA': 'aut', 'BELGIUM': 'bel', 'BRAZIL': 'bra', 'CANADA': 'can', 'CHILE': 'chl',
    'CZECH REPUBLIC': 'cze', 'DENMARK': 'dnk', 'ESTONIA': 'est', 'FINLAND': 'fin', 'FRANCE': 'fra',
    'GERMANY': 'deu', 'GREECE': 'grc', 'HUNGARY': 'hun', 'IRELAND': 'irl', 'ITALY': 'ita', 'JAPAN': 'jpn',
    'KOREA': 'kor', 'LITHUANIA': 'ltu', 'LUXEMBOURG': 'lux', 'MEXICO': 'mex', 'NETHERLANDS': 'nld',
    'NEW ZEALAND': 'nzl', 'NORWAY': 'nor', 'POLAND': 'pol', 'PORTUGAL': 'prt', 'SLOVAK REPUBLIC': 'svk',
    'SPAIN': 'esp', 'SWEDEN': 'swe', 'SWITZERLAND': 'che', 'TURKEY': 'tur', 'UNITED KINGDOM': 'gbr',
    'UNITED STATES': 'usa', 'RUSSIA': 'rus', 'INDIA': 'ind', 'CHINA': 'chn', 'SOUTH AFRICA': 'zaf',
}
cpl = pd.read_excel('input/cpl_rdd/cpl_rdd.xlsx', sheet_name='RDD_PPP2024$', na_values='..')
cpl = cpl[cpl['COUNTRY'].isin(CPL_TO_ISO3) & cpl['FLOW'].str.startswith('GROUP')]
cpl = cpl.melt(id_vars=['COUNTRY', 'FLOW'], value_vars=[c for c in cpl.columns if isinstance(c, int)],
               var_name='year', value_name='rdd').dropna(subset=['rdd'])
cpl['n'] = cpl['COUNTRY'].map(CPL_TO_ISO3)
cpl['group'] = cpl['FLOW'].str[:7]
cpl = cpl[cpl['group'] != 'GROUP 2']  # fossil fuels
# China's energy efficiency jumps ~8x in 2015, 2017 and 2018 (regress_subsidy_tax_innovation.py)
cpl = cpl[~((cpl['n'] == 'chn') & (cpl['group'] == 'GROUP 1') & cpl['year'].isin([2015, 2017, 2018]))]
cpl = cpl.merge(gdp_ppp, on=['n', 'year'], how='inner')
cpl['pct_gdp'] = 100 * cpl['rdd'] * 1e6 / cpl['gdp_ppp']

def period_of(year):
    for p, years in PERIODS.items():
        if year in years:
            return p

eps['period'] = eps['year'].map(period_of)
panel = eps.dropna(subset=['period']).merge(gdppc, on=['n', 'year'], how='left')
panel = panel.groupby(['n', 'period'])[['T', 'nonprice', 'rd', 'fit', 'deploy', 'gdppc_period']].mean().reset_index()
cpl['period'] = cpl['year'].map(period_of)
rdd = (cpl.dropna(subset=['period']).groupby(['n', 'period', 'group'])['pct_gdp'].mean()
       .groupby(['n', 'period']).sum().rename('rdd').reset_index())
panel = panel.merge(rdd, on=['n', 'period'], how='left')
panel['t'] = panel['period'].map({p: i for i, p in enumerate(PERIODS)})

size = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')[['n', 'pop', 'scc_mid_spec2']]
fixed = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n', 'vdem_corruption', 'vdem_democracy', 'gini',
                                                             'ff_assets_1995', 'land_area']]
panel = panel.merge(size, on='n', how='left').merge(fixed, on='n', how='left')
panel['log_pop'] = np.log(panel['pop'])
panel['ff_assets_pc'] = panel['ff_assets_1995'] * 1e12 / panel['pop']
panel['pop_density'] = panel['pop'] / (panel['land_area'] * 1e6)
for s in ['nonprice', 'rd', 'fit', 'deploy']:
    panel[f'{s}_share'] = panel[s] / (panel[s] + panel['T'])
panel['log_rdd'] = np.log(panel['rdd'].where(panel['rdd'] > 0))

OUTCOMES = ['nonprice_share', 'rd_share', 'deploy_share', 'fit_share', 'T', 'nonprice', 'rd', 'deploy',
            'log_rdd', 'rdd_tilt']

###### REGRESSIONS #######

standardise = lambda x: (x - x.mean()) / x.std()

def period_data(y, sample, control_cols, t, x='log_pop'):
    d = panel[(panel['t'] == t) & ~panel['n'].isin(SAMPLES[sample])]
    if y == 'rdd_tilt':
        d = d.dropna(subset=['log_rdd'] + control_cols + [x])
        d = d.assign(rdd_tilt=standardise(d['log_rdd']) - standardise(d['T']))
    return d[['n', 't', y, x] + control_cols].dropna()

rows = []
for x, sample, (controls_name, control_cols), y in [(x, s, c, y) for x in X for s in SAMPLES
                                                    for c in CONTROLS.items() for y in OUTCOMES]:
    pooled = []
    for period, t in zip(PERIODS, range(len(PERIODS))):
        d = period_data(y, sample, control_cols, t, x)
        row = {'x': x, 'sample': sample, 'controls': controls_name, 'outcome': y, 'period': period, 'n_obs': len(d),
               'y_mean': d[y].mean() if len(d) else np.nan, 'y_sd': d[y].std() if len(d) else np.nan}
        if len(d) > len(control_cols) + 5 and d[y].std() > 0:
            Xd = sm.add_constant(standardise(d[[x] + control_cols]))
            slope = sm.OLS(d[y], Xd).fit(cov_type='HC1')
            std = sm.OLS(standardise(d[y]), Xd).fit(cov_type='HC1')
            row.update(slope=slope.params[x], slope_p=slope.pvalues[x],
                       std_coef=std.params[x], std_se=std.bse[x], std_p=std.pvalues[x])
            pooled.append(d)
        rows.append(row)
    # trend in the slope across the periods estimated; size and controls standardised on the
    # pooled sample, outcome in its own units
    d = pd.concat(pooled)
    d[[x] + control_cols] = standardise(d[[x] + control_cols])
    terms = ' + '.join([f'{x} + {x}:t'] + [f'{c} * C(t)' for c in control_cols])
    m = smf.ols(f'{y} ~ C(t) + {terms}', data=d).fit(cov_type='cluster', cov_kwds={'groups': d['n']})
    rows.append({'x': x, 'sample': sample, 'controls': controls_name, 'outcome': y, 'period': 'trend',
                 'n_obs': int(m.nobs), 'slope': m.params[f'{x}:t'], 'slope_p': m.pvalues[f'{x}:t']})

###### SAVE ################

out = pd.DataFrame(rows)
out.to_csv(output_filename, index=False)
star = lambda p: '' if pd.isna(p) else '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
fmt = lambda b, p: '' if pd.isna(b) else f"{b:+.2f}{star(p)}"
out['std_cell'] = out.apply(lambda r: fmt(r['std_coef'], r['std_p']) + f" ({r['n_obs']})", axis=1)
out['slope_cell'] = out.apply(lambda r: fmt(r['slope'], r['slope_p']), axis=1)
pd.set_option('display.width', 250)
for x, sample, controls_name in [(x, s, c) for x in X for s in SAMPLES for c in CONTROLS]:
    o = out[(out['x'] == x) & (out['sample'] == sample) & (out['controls'] == controls_name)]
    print(f"\n=== {sample}, controls {controls_name}: standardised coefficient on {x} (N)")
    print(o[o['period'] != 'trend'].pivot_table(index='outcome', columns='period', values='std_cell',
                                                aggfunc='first', sort=False).to_string())
    print(f"--- slope (outcome units per SD of {x}), trend = change per period")
    print(o.pivot_table(index='outcome', columns='period', values='slope_cell', aggfunc='first',
                        sort=False).to_string())
print("\nMean of each outcome by period (full sample)")
print(out[(out['x'] == 'log_pop') & (out['sample'] == 'full') & (out['controls'] == 'none') & (out['period'] != 'trend')].pivot_table(
    index='outcome', columns='period', values='y_mean', sort=False).round(2).to_string())
print(f"\nSaved to {output_filename}")
