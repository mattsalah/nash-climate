import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

# Do countries with a domestic solar or wind industry subsidise more? If deployment support is
# industrial policy, subsidies (and the subsidy share against carbon prices) should rise with a
# country's export specialisation in the technology. Specialisation is Balassa revealed comparative
# advantage from BACI (fetch_baci.py), on exports summed over each period:
#   RCA_ik = (x_ik / X_i) / (x_wk / X_w),  k = solar (HS 854140) or wind (HS 850231)
# entered as the symmetric RSCA = (RCA - 1) / (RCA + 1), which is bounded in [-1, 1] and keeps
# countries with no exports; log RCA (dropping zeros) is the check
#
# Outcomes are EPS period means (oecd_eps.csv, as in regress_pred1_periods.py): non-price score s,
# the share s / (s + T), the difference s - T (relative to taxes without dropping 0/0 countries),
# the carbon price score T, and the pieces of s (deployment, feed-in, certificate schemes, R&D)
# Controls: the slides' kitchen sink with period-mean GDP per capita. No size regressor
# Three designs, each with solar, wind, and both together:
#   current   2016-2020 outcome on 2016-2020 RCA
#   lagged    2016-2020 outcome on 2006-2010 RCA, before most current support was in place
#   panel     2006-10, 2011-15, 2016-20 pooled, period fixed effects, controls interacted with period,
#             SEs clustered by country
# Standardised coefficients, HC1 SEs in the cross-sections

output_filename = 'output/regressions/green_rca.csv'

PERIODS = {'2006_2010': range(2006, 2011), '2011_2015': range(2011, 2016), '2016_2020': range(2016, 2021)}
FIXED = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density']
CONTROLS = {'none': [], 'kitchen_sink': FIXED + ['gdppc_period']}
SAMPLES = {'full': [], 'no_chn': ['chn'], 'no_us_chn_ind': ['usa', 'chn', 'ind']}
REGRESSORS = {'solar': ['solar'], 'wind': ['wind'], 'both': ['solar', 'wind']}
OUTCOMES = ['nonprice', 'nonprice_share', 'nonprice_minus_T', 'T', 'deploy', 'fit', 'certificates', 'rd']

###### DATA #######

def period_of(year):
    for p, years in PERIODS.items():
        if year in years:
            return p

raw = pd.read_csv('input/policy_stringency/oecd_eps.csv', usecols=['REF_AREA', 'CLIM_POL', 'TIME_PERIOD', 'OBS_VALUE'])
eps = raw.pivot_table(index=['REF_AREA', 'TIME_PERIOD'], columns='CLIM_POL', values='OBS_VALUE').reset_index()
eps = eps.rename(columns={'REF_AREA': 'n', 'TIME_PERIOD': 'year'})
eps['n'] = eps['n'].str.lower()
eps['T'] = (eps['TAXCO2'] + eps['TRADESCH_CO2']) / 2
eps['fit'] = (eps['FIT_SOLAR'] + eps['FIT_WIND']) / 2
eps['certificates'] = eps['TRADESCH_RENEW']
eps['deploy'] = (eps['certificates'] + eps['fit']) / 2
eps['rd'] = eps['RD_SUB']
eps['nonprice'] = (eps['certificates'] + (2 * eps['rd'] + eps['FIT_SOLAR'] + eps['FIT_WIND']) / 4) / 2
check = eps[eps['year'] == 2020].merge(pd.read_csv('output/data/eps_stringency_2020.csv'), on='n')
assert np.allclose(check['nonprice'], check['eps_nonprice']) and np.allclose(check['T'], check['eps_carbon_price'])

wb = pd.read_csv('input/kitchen_sink/wb_indicators.csv')
gdppc = wb[wb['indicator'] == 'NY.GDP.PCAP.KD'][['n', 'year', 'value']].rename(columns={'value': 'gdppc_period'})
eps = eps.merge(gdppc, on=['n', 'year'], how='left')
eps['period'] = eps['year'].map(period_of)
panel = (eps.dropna(subset=['period']).groupby(['n', 'period'])
         [['nonprice', 'T', 'deploy', 'fit', 'certificates', 'rd', 'gdppc_period']].mean().reset_index())
panel['nonprice_share'] = panel['nonprice'] / (panel['nonprice'] + panel['T'])
panel['nonprice_minus_T'] = panel['nonprice'] - panel['T']

# RCA on exports summed over each period; the world is every BACI exporter
trade = pd.read_csv('input/baci/baci_green_exports.csv')
trade['period'] = trade['year'].map(period_of)
trade = trade.dropna(subset=['period']).groupby(['n', 'period'])[['total', 'solar', 'wind']].sum()
world = trade.groupby('period').sum()
rca = pd.DataFrame(index=trade.index)
for k in ['solar', 'wind']:
    share = trade[k] / trade['total']
    world_share = (world[k] / world['total']).reindex(trade.index.get_level_values('period')).values
    rca[f'rca_{k}'] = share / world_share
    rca[k] = (rca[f'rca_{k}'] - 1) / (rca[f'rca_{k}'] + 1)
    rca[f'log_rca_{k}'] = np.log(rca[f'rca_{k}'].where(rca[f'rca_{k}'] > 0))
rca = rca.reset_index()
# BACI reports Belgium and Luxembourg separately from 2002, Switzerland includes Liechtenstein
panel = panel.merge(rca, on=['n', 'period'], how='left')

size = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')[['n', 'pop']]
fixed = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n', 'vdem_corruption', 'vdem_democracy', 'gini',
                                                             'ff_assets_1995', 'land_area']]
panel = panel.merge(size, on='n', how='left').merge(fixed, on='n', how='left')
panel['ff_assets_pc'] = panel['ff_assets_1995'] * 1e12 / panel['pop']
panel['pop_density'] = panel['pop'] / (panel['land_area'] * 1e6)

###### REGRESSIONS #######

standardise = lambda x: (x - x.mean()) / x.std()

def cross_section(y, x_cols, control_cols, excluded, x_period, transform):
    cols = [f'log_rca_{c}' for c in x_cols] if transform == 'log' else x_cols
    yd = panel[panel['period'] == '2016_2020'][['n', y] + control_cols]
    xd = panel[panel['period'] == x_period][['n'] + cols]
    d = yd.merge(xd, on='n')
    d = d[~d['n'].isin(excluded)].dropna()
    m = sm.OLS(standardise(d[y]), sm.add_constant(standardise(d[cols + control_cols]))).fit(cov_type='HC1')
    return [(c, m.params[col], m.pvalues[col]) for c, col in zip(x_cols, cols)], int(m.nobs)

def pooled(y, x_cols, control_cols, excluded, transform):
    cols = [f'log_rca_{c}' for c in x_cols] if transform == 'log' else x_cols
    d = panel[~panel['n'].isin(excluded)][['n', 'period', y] + cols + control_cols].dropna().copy()
    d[[y] + cols + control_cols] = standardise(d[[y] + cols + control_cols])
    terms = ' + '.join(cols + [f'{c} * C(period)' for c in control_cols])
    m = smf.ols(f'{y} ~ C(period) + {terms}', data=d).fit(cov_type='cluster', cov_kwds={'groups': d['n']})
    return [(c, m.params[col], m.pvalues[col]) for c, col in zip(x_cols, cols)], int(m.nobs)

rows = []
for transform in ['rsca', 'log']:
    for design in ['current', 'lagged', 'panel']:
        for sample, excluded in SAMPLES.items():
            for controls_name, control_cols in CONTROLS.items():
                for reg_name, x_cols in REGRESSORS.items():
                    for y in OUTCOMES:
                        if design == 'panel':
                            coefs, n = pooled(y, x_cols, control_cols, excluded, transform)
                        else:
                            x_period = '2016_2020' if design == 'current' else '2006_2010'
                            coefs, n = cross_section(y, x_cols, control_cols, excluded, x_period, transform)
                        for x, b, p in coefs:
                            rows.append({'transform': transform, 'design': design, 'sample': sample,
                                         'controls': controls_name, 'regressors': reg_name, 'outcome': y,
                                         'x': x, 'coef': b, 'pval': p, 'n_obs': n})

###### SAVE ################

out = pd.DataFrame(rows)
out.to_csv(output_filename, index=False)
star = lambda p: '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
out['cell'] = out.apply(lambda r: f"{r['coef']:+.2f}{star(r['pval'])}", axis=1)
out['col'] = out['regressors'] + ':' + out['x']
pd.set_option('display.width', 250)

r = rca.merge(panel[['n']].drop_duplicates(), on='n')
print("RCA (not RSCA), EPS countries, top 8 by period")
for k in ['solar', 'wind']:
    for p in PERIODS:
        top = r[r['period'] == p].nlargest(8, f'rca_{k}')
        print(f"  {k} {p}: " + ', '.join(f"{n} {v:.1f}" for n, v in zip(top['n'], top[f'rca_{k}'])))

for transform in ['rsca', 'log']:
    for design in ['current', 'lagged', 'panel']:
        for sample in SAMPLES:
            if transform == 'log' and sample != 'full':
                continue
            o = out[(out['transform'] == transform) & (out['design'] == design) & (out['sample'] == sample)]
            n_obs = o.groupby('controls')['n_obs'].max().to_dict()
            print(f"\n=== {transform}, {design}, sample {sample} (N {n_obs})")
            print(o.pivot_table(index='outcome', columns=['controls', 'col'], values='cell', aggfunc='first',
                                sort=False).to_string())
print(f"\nSaved to {output_filename}")
