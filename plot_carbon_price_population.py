import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import t as tdist
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Is the carbon price hump-shaped in population? No model beyond the plot: the Dolphin & Merkle
# emissions-weighted carbon price (taxes AND emissions trading, so EU ETS membership counts) against
# population, every national jurisdiction Dolphin covers that has World Bank population (OECD + BRIICS as a
# subsample check), with a quadratic in log population fitted by OLS (HC1 SEs) and
# the Lind & Mehlum (2010) test, for all countries and for those with a positive price.
#   price = ecp_all_jurCO2_usd_k, 2021 US$/tCO2, jurisdiction CO2 weights (sub-national schemes such as
#           RGGI, California and China's pilot ETSs count towards their country); levels, not logged
#   checks: ecp_all_jurGHG_usd_k (the measure in sections 3, 5 and 10), 2024, OECD + BRIICS only, and
#   without the six countries at the peak (Nordics, Switzerland, Iceland)
# Run from the repo root:
#   poetry run python plot_carbon_price_population.py
# Writes output/regressions/carbon_price_population.csv and output/charts/carbon_price_population.{pdf,png}

OUT = 'output/regressions/carbon_price_population.csv'
CHART = 'output/charts/carbon_price_population'
OECD = ('aus aut bel can chl col cri cze dnk est fin fra deu grc hun isl irl isr ita jpn kor lva ltu lux mex '
        'nld nzl nor pol prt svk svn esp swe che tur gbr usa').split()
BRIICS = 'bra rus ind idn chn zaf'.split()

iso = json.load(open('input/dolphin_to_iso3.json'))
dol = pd.read_csv('input/carbon_pricing/carbon_pricing_dolphin.csv')
dol = dol[dol['jurisdiction'].isin(iso) & dol['year'].isin([2020, 2024])]
dol['n'] = dol['jurisdiction'].map(iso).str.lower()
wide = dol.pivot_table(index='n', columns='year', values=['ecp_all_jurCO2_usd_k', 'ecp_all_jurGHG_usd_k'])
wide.columns = [f"{'co2' if 'CO2' in v else 'ghg'}_{y}" for v, y in wide.columns]
wb = pd.read_csv('input/wb_controls/pop_gdp_2015_2025.csv')
wb = wb[wb['year'] == 2020]
pop = pd.DataFrame({'n': wb['country'].str.lower(), 'pop': wb['WB_WDI_SP_POP_TOTL']}).dropna()
everyone = wide.reset_index().merge(pop, on='n', how='left')
NO_POP = sorted(everyone.loc[everyone['pop'].isna(), 'n'])
d = everyone.dropna(subset=['pop']).copy()
assert d.notna().all().all(), d[d.isna().any(axis=1)]
assert set(OECD + BRIICS) <= set(d['n']), set(OECD + BRIICS) - set(d['n'])
d['log_pop'] = np.log(d['pop'])


def quad(s, y):
    X = sm.add_constant(np.column_stack([s['log_pop'], s['log_pop'] ** 2]))
    return sm.OLS(s[y].values, X).fit(cov_type='HC1')


def utest(r, s):
    # Lind & Mehlum: inverted U on [min, max] of the sample's log pop needs slope > 0 at min and < 0 at max;
    # U the reverse. p is the larger of the two one-sided p-values (t with the residual df)
    b1, b2 = r.params[1], r.params[2]
    V = r.cov_params()[1:, 1:]
    xl, xh = s['log_pop'].min(), s['log_pop'].max()
    def t_at(x0):
        g = np.array([1, 2 * x0])
        return (b1 + 2 * b2 * x0) / np.sqrt(g @ V @ g)
    tl, th = t_at(xl), t_at(xh)
    dist = tdist(r.df_resid)
    tp = -b1 / (2 * b2)
    g = np.array([-1 / (2 * b2), b1 / (2 * b2 ** 2)])
    tp_se = np.sqrt(g @ V @ g)
    return dict(b_logpop=b1, se_logpop=r.bse[1], b_logpop2=b2, se_logpop2=r.bse[2], p_logpop2=r.pvalues[2],
                R2=r.rsquared, slope_t_at_min=tl, slope_t_at_max=th,
                p_inverted_u=dist.sf(min(tl, -th)), p_u=dist.sf(min(-tl, th)),
                turning_pop_m=np.exp(tp) / 1e6, turning_pop_m_lo=np.exp(tp - 1.96 * tp_se) / 1e6,
                turning_pop_m_hi=np.exp(tp + 1.96 * tp_se) / 1e6, turning_in_range=bool(xl < tp < xh),
                n_below=int((s['log_pop'] < tp).sum()), n_above=int((s['log_pop'] >= tp).sum()))


rows, fits = [], {}
TOP_PRICERS = ['nor', 'swe', 'fin', 'che', 'dnk', 'isl']  # the peak of the hump
for group, g in [('world', d), ('oecd_briics', d[d['n'].isin(OECD + BRIICS)]),
                 ('world_no_top_pricers', d[~d['n'].isin(TOP_PRICERS)])]:
  for y in ['co2_2020', 'ghg_2020', 'co2_2024', 'ghg_2024']:
    for sample in ['all', 'positive']:
        s = g if sample == 'all' else g[g[y] > 0]
        r = quad(s, y)
        fits[(group, y, sample)] = (s, r)
        rows.append(dict(group=group, price=y, sample=sample, N=len(s), share_zero=(s[y] == 0).mean(), mean=s[y].mean(),
                         **utest(r, s), countries=' '.join(sorted(s['n']))))
res = pd.DataFrame(rows)
res.to_csv(OUT, index=False)

###### CHART #######

BLUE, INK, INK_2, GRID = '#2a78d6', '#0b0b0b', '#52514e', '#e4e3df'
plt.rcParams.update({
    'font.family': 'sans-serif', 'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9,
    'xtick.labelsize': 8, 'ytick.labelsize': 8, 'axes.edgecolor': INK_2, 'axes.labelcolor': INK,
    'xtick.color': INK_2, 'ytick.color': INK_2, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6, 'axes.axisbelow': True, 'pdf.fonttype': 42,
})

fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, sample in zip(axes, ['all', 'positive']):
    s, r = fits[('world', 'co2_2020', sample)]
    u = res[(res['group'] == 'world') & (res['price'] == 'co2_2020') & (res['sample'] == sample)].iloc[0]
    xs = np.linspace(s['log_pop'].min(), s['log_pop'].max(), 200)
    Xs = sm.add_constant(np.column_stack([xs, xs ** 2]))
    pr = r.get_prediction(Xs).summary_frame(alpha=0.05)
    ax.fill_between(np.exp(xs) / 1e6, pr['mean_ci_lower'], pr['mean_ci_upper'], color=BLUE, alpha=0.15, lw=0)
    ax.plot(np.exp(xs) / 1e6, pr['mean'], color=BLUE, lw=2)
    ax.scatter(s['pop'] / 1e6, s['co2_2020'], s=18, color=INK_2, edgecolor='white', lw=0.5, zorder=3)
    # label every priced country and the 12 most populous
    lab = s[(s['co2_2020'] > 0) | s['n'].isin(s.nlargest(12, 'pop')['n'])]
    for _, c in lab.iterrows():
        ax.annotate(c['n'].upper(), (c['pop'] / 1e6, c['co2_2020']), xytext=(3, 2), textcoords='offset points',
                    fontsize=6, color=INK_2)
    ax.set_xscale('log')
    ax.set_xlabel('population 2020, millions (log scale)')
    shape = 'inverted U' if u['b_logpop2'] < 0 else 'U'
    p = u['p_inverted_u'] if u['b_logpop2'] < 0 else u['p_u']
    title = 'All countries' if sample == 'all' else 'Countries with a positive price'
    ax.set_title(f"{title} (N = {u['N']})\nquadratic is a{'n' if shape[0] == 'i' else ''} {shape}, "
                 f"Lind-Mehlum p = {p:.2f}", loc='left')
axes[0].set_ylabel('carbon price, taxes + ETS, 2021 US$/tCO2')
axes[0].set_ylim(bottom=-8)
fig.text(0.0, -0.04, 'Dolphin & Merkle emissions-weighted carbon price (ecp_all_jurCO2), 2020, all national jurisdictions with World Bank population. '
         'Line: OLS of price on log pop and (log pop)^2; band: 95% CI (HC1).', fontsize=7, color=INK_2)
fig.savefig(f'{CHART}.pdf', bbox_inches='tight')
fig.savefig(f'{CHART}.png', dpi=200, bbox_inches='tight')

pd.set_option('display.width', 250, 'display.max_columns', 30)
print('no WB population:', NO_POP)
print(res.drop(columns='countries').to_string(float_format=lambda v: f'{v:.3g}'))
