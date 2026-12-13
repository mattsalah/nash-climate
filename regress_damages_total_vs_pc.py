import json
import math
import numpy as np
import pandas as pd
import statsmodels.api as sm
from patsy import dmatrix
from statsmodels.miscmodels.ordinal_model import OrderedModel

# Do total climate damages predict climate policy (A), and do per capita damages predict it once
# population is netted out (B)?
#   a   = per capita damages = own-country SCC / population (Ricke et al. 2018, spec 2: BHM long run,
#         SSP2, RCP6.0, PRTP 2%; the one spec positive for every country), US$ per tCO2 per person
#   pop = population, 2020 (World Bank)
#   x   = a * pop = own-country SCC, US$/tCO2 (levels, never logged)
#   C   = GDP per capita, Gini, V-Dem corruption, V-Dem democracy, 1995 fossil assets per capita,
#         population density (the README section 12 controls)
# (1) y = bT x + g'C + e
# (2) y = ba x + f(pop) + g'C + u, f(pop) = natural cubic spline in log pop (df 5) + pop in levels
# Every input is one cross-section (damages and controls have no time dimension), so OLS with HC1 SEs.
# Outcomes (levels, never logged):
#   y1 Dolphin & Merkle emissions-weighted carbon price (successor of Dolphin, Pollitt & Newbery 2020),
#      taxes + ETS, jurisdiction CO2, 2020; 2021 US$/tCO2
#   y2 OECD EPS climate support (non-price) score, 0-6, 2020
#   y3 IEA public low-carbon energy RD&D, % of GDP (PPP), mean of 2015-2020
#   y4 climate-mitigation (CCM) share of all patent families filed in 2+ offices, %, 2015-2019
# Run from the repo root after generate_cscc_vs_cntfc.py, generate_eps_stringency.py,
# regress_kitchen_sink.py, fetch_iea_rdd.py and fetch_patents.py:
#   poetry run python regress_damages_total_vs_pc.py
# Writes output/regressions/damages_total_vs_pc.csv (one row per regression) and
# output/regressions/damages_total_vs_pc_diagnostics.csv (samples, units, zeros, dropped countries)

out = 'output/regressions/damages_total_vs_pc'
DAMAGES = 'scc_mid_spec2'
C = ['gdppc', 'gini', 'vdem_corruption', 'vdem_democracy', 'ff_assets_pc', 'pop_density']

###### DATA #######

base = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')[['n', 'pop', DAMAGES]]
ks = pd.read_csv('output/data/kitchen_sink_inputs.csv')[
    ['n', 'gdppc', 'gini', 'vdem_corruption', 'vdem_democracy', 'ff_assets_1995', 'land_area']]
d = base.merge(ks, on='n', how='left')
d['x'] = d[DAMAGES]
d['a'] = d['x'] / d['pop']
d['log_pop'] = np.log(d['pop'])
d['ff_assets_pc'] = d['ff_assets_1995'] * 1e12 / d['pop']  # US$ per person
d['pop_density'] = d['pop'] / (d['land_area'] * 1e6)  # people per sq. km

# y1: Dolphin & Merkle
iso = json.load(open('input/dolphin_to_iso3.json'))
dol = pd.read_csv('input/carbon_pricing/carbon_pricing_dolphin.csv')
dol = dol[dol['jurisdiction'].isin(iso)]
dol['n'] = dol['jurisdiction'].map(iso).str.lower()
LATEST = int(dol['year'].max())
for y, tag in [(2020, ''), (LATEST, f'_{LATEST}')]:
    s = dol[dol['year'] == y].set_index('n')
    d = d.merge(s[['ecp_all_jurCO2_usd_k', 'ecp_tax_jurCO2_usd_k']]
                .rename(columns={'ecp_all_jurCO2_usd_k': f'y1{tag}', 'ecp_tax_jurCO2_usd_k': f'y1_tax{tag}'}),
                left_on='n', right_index=True, how='left')

# y2: EPS non-price score
eps = pd.read_csv('output/data/eps_stringency_2020.csv')[['n', 'eps_nonprice']].rename(columns={'eps_nonprice': 'y2'})
d = d.merge(eps, on='n', how='left')

# y3: IEA low-carbon RD&D (total minus fossil fuels) as % of GDP, as in generate_green_spending.py
iea_iso = json.load(open('input/iea_to_iso3.json'))
rdd = pd.read_csv('input/iea_rdd/iea_rdd_public.csv')
rdd = rdd.pivot_table(index=['country', 'year'], columns='technology_code', values='value').reset_index()
rdd = rdd[rdd['TOTAL'] > 0]
rdd = rdd.merge(pd.read_csv('input/iea_rdd/iea_rdd_gdp.csv'), on=['country', 'year'], how='left')
rdd = rdd[(rdd['rdd_per_thousand_gdp'] > 0) & rdd['year'].between(2015, 2020)]
gdp_ppp = rdd['TOTAL'] / (rdd['rdd_per_thousand_gdp'] / 1000)
rdd['y3'] = 100 * (rdd['TOTAL'] - rdd['B'].fillna(0)) / gdp_ppp
rdd['n'] = rdd['country'].map(iea_iso).str.lower()
assert rdd['n'].notna().all()
d = d.merge(rdd.groupby('n')['y3'].mean().reset_index(), on='n', how='left')

# y4: CCM patent share, families filed in 2+ offices, fractional counts by inventor country
pat = pd.read_csv('input/patents/oecd_env_patents.csv')
pat = pat[(pat['SIZE'] == 'TWO') & pat['TIME_PERIOD'].between(2015, 2019)]
pat['n'] = pat['REF_AREA'].str.lower()
p = pat.pivot_table(index='n', columns='TECH', values='OBS_VALUE', aggfunc='sum')
p = p[p['TOT'] > 0]
d = d.merge((100 * p['CCM'].fillna(0) / p['TOT']).rename('y4').reset_index(), on='n', how='left')

OUTCOMES = {
    'y1': 'Carbon price, taxes + ETS (Dolphin & Merkle), 2021 US$/tCO2, 2020',
    'y2': 'EPS climate support score (0-6), 2020',
    'y3': 'Low-carbon public energy RD&D, % of GDP, 2015-2020 mean',
    'y4': 'Climate-mitigation patents, % of all patent families (2+ offices), 2015-2019',
}

###### MODELS #######

def spline(lp, df):
    # natural cubic regression spline (patsy cr: linear beyond the boundary knots), centred so the
    # constant stays identified; knots at quantiles of the estimation sample
    return np.asarray(dmatrix(f'cr(lp, df={df}, constraints="center") - 1', {'lp': lp}))

def pop_terms(s, kind):
    if kind == 'none':
        return np.empty((len(s), 0))
    if kind.startswith('spline'):
        df = int(kind.split('_')[1])
        return np.column_stack([spline(s['log_pop'].values, df), s['pop'].values])
    if kind == 'bins20':
        b = pd.qcut(s['pop'].rank(method='first'), 20, labels=False)
        dums = pd.get_dummies(b).astype(float).values
        return np.column_stack([dums[:, 1:], dums * s['log_pop'].values[:, None], s['pop'].values])
    raise ValueError(kind)

def design(s, kind):
    X = np.column_stack([np.ones(len(s)), s['x'].values, s[C].values, pop_terms(s, kind)])
    return X

def ols(s, y, kind):
    X = design(s, kind)
    k = np.linalg.matrix_rank(X)
    if k >= len(s) - 1 or k < X.shape[1]:
        return dict(beta=np.nan, se=np.nan, p=np.nan, N=len(s), R2=np.nan, k=X.shape[1], note='not identified')
    r = sm.OLS(s[y].values, X).fit(cov_type='HC1')
    return dict(beta=r.params[1], se=r.bse[1], p=r.pvalues[1], N=len(s), R2=r.rsquared, k=X.shape[1], note='')

def ologit(s, y, kind):
    X = design(s, kind)[:, 1:]  # OrderedModel has no constant
    scale = X.std(axis=0)  # standardise so the optimiser converges; the x coefficient is rescaled back
    yc = np.floor(s[y].values + 0.5).astype(int)  # 0-6 score rounded to integer categories
    try:
        m = OrderedModel(yc, X / scale, distr='logit')
        r = m.fit(method='newton', maxiter=200, disp=False)
        ok = r.mle_retvals.get('converged', False)
        if not ok:
            r = m.fit(method='bfgs', maxiter=10000, disp=False, start_params=r.params)
            ok = r.mle_retvals.get('converged', False)
        return dict(beta=r.params[0] / scale[0], se=r.bse[0] / scale[0], p=r.pvalues[0], N=len(s),
                    R2=r.prsquared, k=X.shape[1], note='log-odds per unit x' + ('' if ok else '; not converged'))
    except Exception as e:
        return dict(beta=np.nan, se=np.nan, p=np.nan, N=len(s), R2=np.nan, k=X.shape[1], note=str(e)[:60])

def residual_x(s, kind):
    # x residualised on everything else in (2): f(pop), C, constant
    X = np.column_stack([np.ones(len(s)), s[C].values, pop_terms(s, kind)])
    e = s['x'].values - X @ np.linalg.lstsq(X, s['x'].values, rcond=None)[0]
    k = math.ceil(0.01 * len(s))
    top = np.argsort(-e ** 2)[:k]
    return dict(sd_x=s['x'].std(), sd_x_resid=e.std(ddof=1), r2_x_on_controls=1 - e.var() / s['x'].var(ddof=0),
                top1pct_share_resid_var=(e[top] ** 2).sum() / (e ** 2).sum(),
                top1pct_countries=' '.join(s['n'].values[top]))

rows, diag = [], []

def run(y, sample, label, ycol=None, model='ols', kinds=(('total', 'none'), ('per_capita', 'spline_5'))):
    ycol = ycol or y
    s = sample.dropna(subset=[ycol, 'x', 'pop'] + C).reset_index(drop=True)
    sd = s['x'].std()
    for spec, kind in kinds:
        r = (ologit if model == 'ologit' else ols)(s, ycol, kind)
        rows.append(dict(outcome=y, robustness=label, spec=spec, pop_control=kind, model=model, **r,
                         sd_x=sd, effect_1sd_x=r['beta'] * sd, mean_y=s[ycol].mean(), sd_y=s[ycol].std(),
                         share_zero_y=(s[ycol] == 0).mean(), countries=' '.join(sorted(s['n']))))
    return s

for y in OUTCOMES:
    s = run(y, d, 'main')
    # sample bookkeeping: countries with y and damages but dropped for a missing control
    has_y = d.dropna(subset=[y, 'x', 'pop'])
    dropped = sorted(set(has_y['n']) - set(s['n']))
    no_x = sorted(set(d.loc[d[y].notna() & d['x'].isna(), 'n']))
    diag.append(dict(outcome=y, description=OUTCOMES[y], N=len(s), share_zero_y=(s[y] == 0).mean(),
                     dropped_no_damages=' '.join(no_x),
                     dropped_missing_controls=' '.join(dropped), n_dropped=len(dropped),
                     missing_by_control=json.dumps({c: int(has_y[c].isna().sum()) for c in C}),
                     **residual_x(s, 'spline_5')))
    run(y, d, 'spline_df3', kinds=(('total', 'none'), ('per_capita', 'spline_3')))
    run(y, d, 'spline_df8', kinds=(('total', 'none'), ('per_capita', 'spline_8')))
    run(y, d, 'pop_bins20', kinds=(('total', 'none'), ('per_capita', 'bins20')))
    top5 = s.nlargest(5, 'pop')['n']
    run(y, d[~d['n'].isin(top5)], 'drop_top5_pop')
    k = math.ceil(0.01 * len(s))
    run(y, d[~d['n'].isin(s.nlargest(k, 'x')['n'])], 'drop_top1pct_x')

run('y1', d, 'tax_component_only', ycol='y1_tax')
run('y1', d, f'latest_year_{LATEST}', ycol=f'y1_{LATEST}')
run('y1', d, f'tax_only_{LATEST}', ycol=f'y1_tax_{LATEST}')
run('y2', d, 'ordered_logit', model='ologit')

res = pd.DataFrame(rows)
res.to_csv(f'{out}.csv', index=False)
pd.DataFrame(diag).to_csv(f'{out}_diagnostics.csv', index=False)

###### PRINT #######

def stars(p):
    return '' if not p < 0.1 else '*' if p >= 0.05 else '**' if p >= 0.01 else '***'

pd.set_option('display.width', 250, 'display.max_columns', 30, 'display.max_colwidth', 60)
r = res.copy()
r['b'] = r.apply(lambda t: f"{t.beta:.4g}{stars(t.p)}", axis=1)
print(r[['outcome', 'robustness', 'spec', 'model', 'b', 'se', 'p', 'N', 'R2', 'k', 'sd_x', 'effect_1sd_x', 'sd_y',
         'share_zero_y', 'note']].to_string(float_format=lambda v: f'{v:.4g}'))
print(pd.DataFrame(diag).drop(columns=['missing_by_control']).T.to_string())
for t in diag:
    print(t['outcome'], t['missing_by_control'])
