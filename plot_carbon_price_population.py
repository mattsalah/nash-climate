import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import t as tdist
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from statsmodels.nonparametric.smoothers_lowess import lowess

# Is the carbon price hump-shaped in population? No model beyond the plot: the Dolphin & Merkle
# emissions-weighted carbon price (taxes AND emissions trading, so EU ETS membership counts) against
# population, every national jurisdiction Dolphin covers that has World Bank population (OECD + BRIICS as a
# subsample check), with a quadratic in log population fitted by OLS (HC1 SEs) and
# the Lind & Mehlum (2010) test, for all countries and for those with a positive price.
#   price = ecp_all_jurCO2_usd_k, 2021 US$/tCO2, jurisdiction CO2 weights (sub-national schemes such as
#           RGGI, California and China's pilot ETSs count towards their country); levels, not logged
#   checks: ecp_all_jurGHG_usd_k (the measure in sections 3, 5 and 10), 2024, OECD + BRIICS only, and
#   without the six countries at the peak (Nordics, Switzerland, Iceland)
#   controls (group world_controls): the subsidy / tax slides' set (GDP per capita, Gini, corruption, democracy,
#   fossil assets per capita, population density; standardised), added linearly to the quadratic. The slide
#   figures with controls plot the price net of them (price - controls x beta, i.e. at the sample-mean controls),
#   once with the quadratic and once nonparametrically (LOWESS of log pop in a Robinson partially linear model,
#   500-draw bootstrap band)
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
CONTROLS = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density', 'gdppc']
ks = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n', 'vdem_corruption', 'vdem_democracy', 'gini',
                                                          'ff_assets_1995', 'land_area', 'gdppc']]
d = d.merge(ks, on='n', how='left')
d['ff_assets_pc'] = d['ff_assets_1995'] * 1e12 / d['pop']  # US$ per person
d['pop_density'] = d['pop'] / (d['land_area'] * 1e6)  # people per sq. km

standardise = lambda x: (x - x.mean()) / x.std()


def quad(s, y, controls=()):
    # controls are standardised within the sample, so the constant and log pop terms give the fit at mean controls
    X = sm.add_constant(np.column_stack([s['log_pop'], s['log_pop'] ** 2] + [standardise(s[c]) for c in controls]))
    return sm.OLS(s[y].values, X).fit(cov_type='HC1')


def utest(r, s):
    # Lind & Mehlum: inverted U on [min, max] of the sample's log pop needs slope > 0 at min and < 0 at max;
    # U the reverse. p is the larger of the two one-sided p-values (t with the residual df)
    b1, b2 = r.params[1], r.params[2]
    V = r.cov_params()[1:3, 1:3]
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
for y in ['co2_2020', 'ghg_2020']:
    for sample in ['all', 'positive']:
        s = d.dropna(subset=CONTROLS)
        s = s if sample == 'all' else s[s[y] > 0]
        r = quad(s, y, CONTROLS)
        fits[('world_controls', y, sample)] = (s, r)
        rows.append(dict(group='world_controls', price=y, sample=sample, N=len(s), share_zero=(s[y] == 0).mean(),
                         mean=s[y].mean(), **utest(r, s), countries=' '.join(sorted(s['n']))))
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

# slide versions for the subsidy / tax deck (frame "tax", a 0.41-width column): one panel, CO2 2020, in the
# deck's style (orange = taxes, hollow = no carbon price). 'all' is the first row of the frame's table;
# 'positive' drops the countries with no price and fits the hump on the rest
TAX = '#eb6834'

Y = 'co2_2020'
N_BOOT, LOWESS_FRAC = 500, 0.5


def lowess_fit(s, grid):
    # Robinson partially linear model: price = g(log pop) + controls x beta. beta from the residuals of price and
    # of each (standardised) control on log pop, both by LOWESS; then LOWESS of price - controls x beta
    x, y = s['log_pop'].values, s[Y].values
    sm_ = lambda v, at: lowess(v, x, frac=LOWESS_FRAC, it=0, xvals=at)
    X = np.column_stack([standardise(s[c]).values for c in CONTROLS])
    beta = np.linalg.lstsq(np.column_stack([X[:, j] - sm_(X[:, j], x) for j in range(X.shape[1])]),
                           y - sm_(y, x), rcond=None)[0]
    y_net = y - X @ beta
    return sm_(y_net, grid), y_net


def slide_figure(group, sample, filename, labels, ylim, method='quadratic'):
    s, r = fits[(group, Y, sample)]
    u = res[(res['group'] == group) & (res['price'] == Y) & (res['sample'] == sample)].iloc[0]
    controls = group == 'world_controls'
    fig, ax = plt.subplots(figsize=(2.9, 2.55))
    xs = np.linspace(s['log_pop'].min(), s['log_pop'].max(), 200)
    if method == 'quadratic':
        # fit at the sample-mean controls (standardised, so 0); points are price - controls x beta
        k = len(CONTROLS) if controls else 0
        pr = r.get_prediction(np.column_stack([np.ones_like(xs), xs, xs ** 2] + [np.zeros_like(xs)] * k)).summary_frame(alpha=0.05)
        fit, lo, hi = pr['mean'].values, pr['mean_ci_lower'].values, pr['mean_ci_upper'].values
        y_plot = s[Y].values - (np.column_stack([standardise(s[c]) for c in CONTROLS]) @ r.params[3:] if controls else 0)
        peak = u['turning_pop_m']
    else:
        fit, y_plot = lowess_fit(s, xs)
        rng = np.random.default_rng(0)
        boots = np.array([lowess_fit(s.iloc[rng.integers(0, len(s), len(s))], xs)[0] for _ in range(N_BOOT)])
        lo, hi = np.nanpercentile(boots, [5, 95], axis=0)
        peak = np.exp(xs[np.argmax(fit)]) / 1e6
    ax.fill_between(np.exp(xs) / 1e6, lo, hi, color=INK_2, alpha=0.12, lw=0)
    ax.plot(np.exp(xs) / 1e6, fit, color=INK, lw=1.4, zorder=2)
    s = s.assign(y_plot=y_plot)
    priced, unpriced = s[s[Y] > 0], s[s[Y] == 0]
    ax.scatter(unpriced['pop'] / 1e6, unpriced['y_plot'], s=11, facecolor='white', edgecolor=INK_2, lw=0.6, zorder=3)
    ax.scatter(priced['pop'] / 1e6, priced['y_plot'], s=16, color=TAX, edgecolor='white', lw=0.5, zorder=4)
    ax.axvline(peak, color=INK_2, lw=0.8, ls=(0, (3, 2)), zorder=1)
    ax.annotate(f"peak {peak:.1f}m", (peak, 0.68), xycoords=('data', 'axes fraction'),
                xytext=(3, 0), textcoords='offset points', fontsize=7, color=INK_2, va='center')
    for n, (dx, dy, ha, text) in labels.items():
        c = s[s['n'] == n].iloc[0]
        ax.annotate(text, (c['pop'] / 1e6, c['y_plot']), xytext=(dx, dy), textcoords='offset points',
                    fontsize=6.5, color=INK, ha=ha, va='center')
    ax.set_xscale('log')
    ticks = [t for t in [0.01, 0.1, 1, 10, 100, 1000] if s['pop'].min() / 1e6 / 3 < t]
    ax.set_xticks(ticks)
    ax.set_xticklabels([f'{t:g}' for t in ticks])
    ax.set_ylim(*ylim)
    ax.set_xlabel('Population 2020 (millions, log scale)', fontsize=8)
    ax.set_ylabel('Carbon price 2020, net of controls\n(\\$/tCO$_2$)' if controls else 'Carbon price 2020 (\\$/tCO$_2$)', fontsize=8)
    ax.tick_params(labelsize=7)
    for ext, kw in [('pdf', {}), ('png', {'dpi': 200})]:
        fig.savefig(f'slides_subsidy_tax/figures/{filename}.{ext}', bbox_inches='tight', **kw)

NAMED = {'nor': (-4, 0, 'right', 'NOR'), 'fin': (-4, 0, 'right', 'FIN'), 'swe': (4, 0, 'left', 'SWE'),
         'che': (4, 0, 'left', 'CHE'), 'fra': (4, 0, 'left', 'FRA'), 'usa': (-2, 7, 'right', 'USA')}
# China and India sit on the same point, so they share a label; India has no price, so it's out of 'positive'
slide_figure('world', 'all', 'carbon_price_population', {**NAMED, 'chn': (4, 17, 'right', 'CHN, IND')}, (-4, 90))
slide_figure('world', 'positive', 'carbon_price_population_positive', {**NAMED, 'chn': (0, 7, 'center', 'CHN')}, (-15, 90))
# net of controls Norway and Finland land on the same point, and Switzerland sits in the cluster
CTRL_LABELS = {'nor': (-4, 0, 'right', 'NOR, FIN'), 'swe': (4, 0, 'left', 'SWE'), 'fra': (4, 0, 'left', 'FRA'),
               'usa': (0, -7, 'center', 'USA'), 'chn': (0, 7, 'center', 'CHN'), 'ind': (0, -7, 'center', 'IND')}
slide_figure('world_controls', 'all', 'carbon_price_population_controls', CTRL_LABELS, (-25, 75))
slide_figure('world_controls', 'all', 'carbon_price_population_controls_lowess', CTRL_LABELS, (-25, 75), method='lowess')

pd.set_option('display.width', 250, 'display.max_columns', 30)
print('no WB population:', NO_POP)
print(res.drop(columns='countries').to_string(float_format=lambda v: f'{v:.3g}'))
