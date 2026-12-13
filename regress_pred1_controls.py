import numpy as np
import pandas as pd
import statsmodels.api as sm

# Prediction 1 (section 12): does the size tilt toward subsidies survive extra controls for
# trade and coordination? Each is added on its own to the slides' control set (section 12):
#   eu          EU member in 2020 (EU-27; the UK left in January 2020)
#   ets         EU ETS participant in 2020: EU-27 plus UK, Norway, Iceland
#   trade_open  exports + imports of goods and services, % of GDP, 2015-2019 mean (WB NE.TRD.GNFS.ZS)
#   real_open   the same in US$ over PPP GDP (Alcala & Ciccone 2004), 2015-2019 mean (section 10)
#   export_ci   carbon intensity of exports: GHG embodied in gross exports (OECD GHG Footprints
#               2025, ICIO-based, t CO2e) over exports of goods and services (WB, US$),
#               kg CO2e per US$, 2015-2020 mean, in logs
#   export_ghg_gdp  carbon exposure through exports: the same embodied GHG over GDP (kg per US$ of GDP), logs
# Outcomes: subsidy share and its R&D / deployment pieces, subsidy and carbon price levels
# (EPS 2020 and 2015-2020 mean). Coefficient on log population, standardized, HC1 SEs.
# Also splits the sample into EU and non-EU members.

EU_2020 = ['aut', 'bel', 'bgr', 'hrv', 'cyp', 'cze', 'dnk', 'est', 'fin', 'fra', 'deu', 'grc', 'hun', 'irl', 'ita',
           'lva', 'ltu', 'lux', 'mlt', 'nld', 'pol', 'prt', 'rou', 'svk', 'svn', 'esp', 'swe']
ETS_2020 = EU_2020 + ['gbr', 'nor', 'isl']
KITCHEN_SINK = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density', 'gdppc']
EXTRA = ['eu', 'ets', 'trade_open', 'real_open', 'log_export_ci', 'log_export_ghg_gdp']
BIG3 = ['usa', 'chn', 'ind']
EPS = {'2020': 'output/data/eps_stringency_2020.csv', '2015_2020': 'output/data/eps_stringency_2015_2020_mean.csv'}
OUTCOMES = ['subsidy_share', 'rd_share', 'deploy_share', 'eps_nonprice', 'eps_carbon_price']

###### DATA ################

base = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')[['n', 'pop']]
ks = pd.read_csv('output/data/kitchen_sink_inputs.csv')[
    ['n', 'vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_1995', 'land_area', 'gdppc', 'trade_open', 'real_open']]

ghg = pd.read_csv('input/export_carbon/oecd_export_ghg.csv')
exports = pd.read_csv('input/export_carbon/wb_exports.csv')
wb = pd.read_csv('input/kitchen_sink/wb_indicators.csv')
gdp = wb[wb['indicator'] == 'NY.GDP.MKTP.CD'].rename(columns={'value': 'gdp_usd'})[['n', 'year', 'gdp_usd']]
ec = ghg.merge(exports, on=['n', 'year']).merge(gdp, on=['n', 'year'])
ec = ec[ec['year'].between(2015, 2020)]
ec['export_ci'] = ec['export_ghg_t'] * 1000 / ec['exports_usd']
ec['export_ghg_gdp'] = ec['export_ghg_t'] * 1000 / ec['gdp_usd']
ec = ec.groupby('n')[['export_ci', 'export_ghg_gdp']].mean().reset_index()


def frame(eps):
    df = pd.read_csv(EPS[eps]).merge(base, on='n').merge(ks, on='n').merge(ec, on='n', how='left')
    df['log_pop'] = np.log(df['pop'])
    df['ff_assets_pc'] = df['ff_assets_1995'] * 1e12 / df['pop']
    df['pop_density'] = df['pop'] / (df['land_area'] * 1e6)
    df['eu'] = df['n'].isin(EU_2020).astype(int)
    df['ets'] = df['n'].isin(ETS_2020).astype(int)
    df['log_export_ci'] = np.log(df['export_ci'])
    df['log_export_ghg_gdp'] = np.log(df['export_ghg_gdp'])
    T = df['eps_carbon_price']
    deploy = (df['TRADESCH_RENEW'] + (df['FIT_SOLAR'] + df['FIT_WIND']) / 2) / 2
    df['subsidy_share'] = df['eps_nonprice'] / (df['eps_nonprice'] + T)
    df['rd_share'] = df['RD_SUB'] / (df['RD_SUB'] + T)
    df['deploy_share'] = deploy / (deploy + T)
    return df


def z(x):
    return (x - x.mean()) / x.std()


def fit(df, y, controls):
    d = df[[y, 'log_pop'] + controls].dropna()
    controls = [c for c in controls if d[c].std() > 0]
    return sm.OLS(z(d[y]), sm.add_constant(z(d[['log_pop'] + controls]))).fit(cov_type='HC1'), controls


###### REGRESSIONS ################

rows = []
for eps in EPS:
    df = frame(eps)
    missing = df.loc[df['export_ci'].isna(), 'n'].tolist()
    print(f"EPS {eps}: {len(df)} countries; no OECD export GHG for {missing}")
    for y in OUTCOMES:
        specs = [('none', None, []), ('kitchen_sink', None, KITCHEN_SINK)]
        specs += [(f'{e}', e, [e]) for e in EXTRA] + [(f'kitchen_sink+{e}', e, KITCHEN_SINK + [e]) for e in EXTRA]
        specs += [('kitchen_sink+log_export_ci+trade_open', 'log_export_ci', KITCHEN_SINK + ['log_export_ci', 'trade_open'])]
        for sample, d in [('full', df), ('no_us_chn_ind', df[~df['n'].isin(BIG3)]),
                          ('eu', df[df['eu'] == 1]), ('non_eu', df[df['eu'] == 0])]:
            for name, extra, controls in specs:
                if sample in ('eu', 'non_eu') and name not in ('none', 'kitchen_sink'):
                    continue
                m, used = fit(d, y, controls)
                rows.append({'eps': eps, 'outcome': y, 'controls': name, 'sample': sample, 'n_obs': int(m.nobs),
                             'coef': m.params['log_pop'], 'se': m.bse['log_pop'], 'p': m.pvalues['log_pop'],
                             'extra_coef': m.params.get(extra, np.nan), 'extra_p': m.pvalues.get(extra, np.nan)})

out = pd.DataFrame(rows)
out.to_csv('output/regressions/pred1_controls.csv', index=False)

###### PRINT ################

stars = lambda p: '***' if p < .01 else '**' if p < .05 else '*' if p < .1 else ''
df = frame('2020')
print("\nCorrelation with log population (2020 sample):")
print(df[['log_pop'] + EXTRA].corr()['log_pop'].drop('log_pop').round(2).to_string())
print(df[['log_export_ci', 'log_export_ghg_gdp', 'ff_assets_pc', 'trade_open', 'gdppc']].corr().round(2))
print("\nTop / bottom export carbon intensity (kg CO2e per US$):")
print(df.sort_values('export_ci')[['n', 'export_ci', 'export_ghg_gdp', 'trade_open']].round(2).to_string(index=False))
for eps in EPS:
    for sample in ['full', 'no_us_chn_ind', 'eu', 'non_eu']:
        t = out[(out['eps'] == eps) & (out['sample'] == sample)]
        print(f"\n### EPS {eps}, {sample}")
        for c in t['controls'].unique():
            s = t[t['controls'] == c].set_index('outcome')
            cell = lambda y: (f"{s.loc[y, 'coef']:+.2f}{stars(s.loc[y, 'p']):3s}({s.loc[y, 'n_obs']})"
                              + (f"[{s.loc[y, 'extra_coef']:+.2f}{stars(s.loc[y, 'extra_p'])}]" if pd.notna(s.loc[y, 'extra_coef']) else ''))
            print(f"  {c:40s}" + '  '.join(f"{cell(y):24s}" for y in OUTCOMES))
