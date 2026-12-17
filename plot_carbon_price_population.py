import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import t as tdist
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Does the carbon price rise with population? The Dolphin & Merkle emissions-weighted carbon price (taxes AND
# emissions trading, so EU ETS membership counts) against population, every national jurisdiction Dolphin covers
# that has World Bank population, with a quadratic in log population fitted by OLS (HC1 SEs) and the Lind & Mehlum
# (2010) test for an inverted U.
#   price      ecp_all_jurCO2_usd_k, 2021 US$/tCO2, jurisdiction CO2 weights (sub-national schemes such as
#              RGGI, California and China's pilot ETSs count towards their country), averaged over 2020-24, the
#              last five years of the data; levels, not logged. Uruguay, Albania and Liechtenstein are recoded
#              from the World Bank Carbon Pricing Dashboard, where Dolphin's coverage is wrong (see WB_FIX)
#   population World Bank, 2024
#   controls   the subsidy / tax slides' set, 2024 or latest: GDP per capita (current US$, 2024), V-Dem
#              corruption and electoral democracy (2024), Gini (WB, latest year 2014-2024; OECD figure for New
#              Zealand, as in regress_kitchen_sink.py), 1995 fossil assets per 2024 person, population density
#              (2024); standardised, added linearly to the quadratic
# Main specification: all countries, with controls. Robustness (SPECS): the 2024 price, all-GHG weighting, an
# ETS membership dummy as an extra control, positive prices only, no controls, OECD + BRIICS, and Dolphin's prices
# as published. Each row reports the Lind-Mehlum p, the peak and the t of the slope at the most populous country
# (negative: the price is falling at the top)
# Run from the repo root after regress_kitchen_sink.py (for 1995 fossil assets):
#   poetry run python plot_carbon_price_population.py
# Writes output/regressions/carbon_price_population.csv, the slide figure
# slides_subsidy_tax/figures/carbon_price_population.{pdf,png} and the robustness table
# slides_subsidy_tax/figures/carbon_price_population_table.tex

OUT = 'output/regressions/carbon_price_population.csv'
FIG = 'slides_subsidy_tax/figures/carbon_price_population'
TABLE = 'slides_subsidy_tax/figures/carbon_price_population_table.tex'
YEAR = 2024
OECD = ('aus aut bel can chl col cri cze dnk est fin fra deu grc hun isl irl isr ita jpn kor lva ltu lux mex '
        'nld nzl nor pol prt svk svn esp swe che tur gbr usa').split()
BRIICS = 'bra rus ind idn chn zaf'.split()
PRICES = ['co2_2024', 'ghg_2024', 'co2_2020_24', 'ghg_2020_24']

iso = json.load(open('input/dolphin_to_iso3.json'))
dol = pd.read_csv('input/carbon_pricing/carbon_pricing_dolphin.csv')
dol = dol[dol['jurisdiction'].isin(iso) & dol['year'].between(2020, 2024)]
dol['n'] = dol['jurisdiction'].map(iso).str.lower()
wide = pd.DataFrame(index=sorted(dol['n'].unique()))
for gas, col in [('co2', 'ecp_all_jurCO2_usd_k'), ('ghg', 'ecp_all_jurGHG_usd_k'), ('ets', 'ecp_ets_jurCO2_usd_k')]:
    wide[f'{gas}_2024'] = dol[dol['year'] == 2024].set_index('n')[col]
    avg = dol.groupby('n')[col].agg(['mean', 'count'])
    assert (avg['count'] == 5).all()  # every year 2020-24 is complete
    wide[f'{gas}_2020_24'] = avg['mean']
wide.index.name = 'n'
# ETS membership: any ETS price (national, EU, or sub-national such as RGGI, California, China's ETS) in 2020-24
wide['ets'] = (wide.pop('ets_2020_24') > 0).astype(float)
wide = wide.drop(columns='ets_2024')
wbc = pd.read_csv('input/wb_controls/pop_gdp_2015_2025.csv')
wbc = wbc[wbc['year'] == YEAR]
pop = pd.DataFrame({'n': wbc['country'].str.lower(), 'pop': wbc['WB_WDI_SP_POP_TOTL'],
                    'gdppc': wbc['WB_WDI_NY_GDP_PCAP_CD']}).dropna(subset=['pop'])
everyone = wide.reset_index().merge(pop, on='n', how='left')
NO_POP = sorted(everyone.loc[everyone['pop'].isna(), 'n'])
d = everyone.dropna(subset=['pop']).copy()
assert d[PRICES].notna().all().all()
assert set(OECD + BRIICS) <= set(d['n']), set(OECD + BRIICS) - set(d['n'])
d['log_pop'] = np.log(d['pop'])

# controls, 2024 or latest
CONTROLS = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density', 'gdppc']
for name in ['vdem_corruption', 'vdem_democracy']:
    v = pd.read_csv(f'input/kitchen_sink/{name}.csv')
    d = d.merge(v[v['year'] == YEAR][['n', name]], on='n', how='left')
wb = pd.read_csv('input/kitchen_sink/wb_indicators.csv')
gini = (wb[(wb['indicator'] == 'SI.POV.GINI') & wb['year'].between(YEAR - 10, YEAR)]
        .sort_values('year').groupby('n')['value'].last().combine_first(pd.Series({'nzl': 31.8})))
d['gini'] = d['n'].map(gini)
land = wb[(wb['indicator'] == 'AG.LND.TOTL.K2') & (wb['year'] == YEAR)].set_index('n')['value']
d['pop_density'] = d['pop'] / d['n'].map(land)  # people per sq. km
assets = pd.read_csv('output/data/kitchen_sink_inputs.csv').set_index('n')['ff_assets_1995']
d['ff_assets_pc'] = d['n'].map(assets) * 1e12 / d['pop']  # US$ per person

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


# Three countries where Dolphin's national tax coverage disagrees with the World Bank Carbon Pricing Dashboard
# (share of jurisdiction GHG covered, compliance instruments, as mirrored at datahub.io/climate-and-environment/
# carbon-pricing, CC-BY; checked Dec 2026). The rest of Dolphin's national taxes agree with it to about +-20%
#   ury  Dolphin codes the 2022 CO2 tax, which is on gasoline only, as covering 80% of CO2 (16.8% of GHG,
#        cov_tax_CO2_jurGHG in Dolphin's tot_coverage_jurisdiction_CO2.csv, 2022-24); the World Bank has 4.5% of
#        GHG. Recode: scale Dolphin's price by 4.5 / 16.78, keeping its rate
#   alb  carbon tax since 2008, ALL 1,255.20/t (US$13.11), 73% of GHG; Dolphin has no price
#   lie  Liechtenstein applies the Swiss CO2 levy, CHF 120/t (US$132.12) from 2022 and CHF 96 in 2020-21, 72% of
#        GHG, and is in the EU ETS through the EEA; Dolphin has no price
# For alb and lie the recoded price is the World Bank rate x its GHG coverage, in current US$. That treats the
# share of GHG as the share of CO2, which understates CO2 coverage, so it is a lower bound on the CO2-weighted price
URY_SCALE = 4.5 / 16.78
LIE_2024 = 0.72 * 132.12
LIE_2020_24 = LIE_2024 * (2 * 96 + 3 * 120) / 5 / 120
WB_FIX = {'alb': {y: 0.73 * 13.11 for y in PRICES},
          'lie': {'co2_2024': LIE_2024, 'ghg_2024': LIE_2024, 'co2_2020_24': LIE_2020_24, 'ghg_2020_24': LIE_2020_24}}
assert (d.loc[d['n'].isin(['alb', 'lie']), PRICES] == 0).all().all()
dolphin = d.copy()  # as published, for one robustness row
d.loc[d['n'] == 'ury', PRICES] *= URY_SCALE
for n, v in WB_FIX.items():
    for y, x in v.items():
        d.loc[d['n'] == n, y] = x
d.loc[d['n'] == 'lie', 'ets'] = 1.0

Y = 'co2_2020_24'
# (label, data, price, positive prices only, controls); the first row is the main specification
SPECS = [('Main: all countries, controls', d, Y, False, CONTROLS),
         ('Price in 2024 only', d, 'co2_2024', False, CONTROLS),
         ('Price weighted by all GHG', d, 'ghg_2020_24', False, CONTROLS),
         ('Control for ETS membership', d, Y, False, CONTROLS + ['ets']),
         ('Positive prices only', d, Y, True, CONTROLS),
         ('Positive prices only, ETS control', d, Y, True, CONTROLS + ['ets']),
         ('No controls', d, Y, False, []),
         ('No controls, positive prices only', d, Y, True, []),
         ('OECD + BRIICS', d[d['n'].isin(OECD + BRIICS)], Y, False, CONTROLS),
         ('Dolphin prices as published', dolphin, Y, False, CONTROLS)]
rows, fits = [], {}
for label, g, y, positive, controls in SPECS:
    s = g.dropna(subset=controls)
    s = s[s[y] > 0] if positive else s
    r = quad(s, y, controls)
    fits[label] = (s, r)
    rows.append(dict(spec=label, price=y, positive_only=positive, controls=' '.join(controls), N=len(s),
                     share_zero=(s[y] == 0).mean(), mean=s[y].mean(), **utest(r, s),
                     countries=' '.join(sorted(s['n']))))
res = pd.DataFrame(rows)
res.to_csv(OUT, index=False)

# robustness table for the slides: one row per specification
lines = [r'\begin{tabular}{lrrrr}', r'\toprule',
         r'Specification & $N$ & Inverted U, $p$ & Peak (m) & Slope at top, $t$ \\', r'\midrule']
for i, u in res.iterrows():
    peak = f"{u['turning_pop_m']:.1f}" if u['turning_in_range'] else '--'
    lines.append(f"{u['spec']} & {u['N']} & {u['p_inverted_u']:.3f} & {peak} & {u['slope_t_at_max']:.1f} \\\\")
    if i == 0:
        lines.append(r'\midrule')
lines += [r'\bottomrule', r'\end{tabular}']
open(TABLE, 'w').write('\n'.join(lines) + '\n')

###### FIGURE #######
# the main specification for the subsidy / tax deck (frame "tax", a 0.41-width column), in the deck's style
# (orange = priced, hollow = no carbon price): the price net of the controls (price - controls x beta, i.e. at the
# sample-mean controls) against population, with the quadratic and its 95% band

TAX, INK, INK_2, GRID = '#eb6834', '#0b0b0b', '#52514e', '#e4e3df'
plt.rcParams.update({
    'font.family': 'sans-serif', 'font.size': 9, 'axes.edgecolor': INK_2, 'axes.labelcolor': INK,
    'xtick.color': INK_2, 'ytick.color': INK_2, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6, 'axes.axisbelow': True, 'pdf.fonttype': 42,
})
s, r = fits[SPECS[0][0]]
u = res.iloc[0]
fig, ax = plt.subplots(figsize=(2.9, 2.55))
xs = np.linspace(s['log_pop'].min(), s['log_pop'].max(), 200)
pr = r.get_prediction(np.column_stack([np.ones_like(xs), xs, xs ** 2] + [np.zeros_like(xs)] * len(CONTROLS))
                      ).summary_frame(alpha=0.05)
fit = pr['mean'].values
y_plot = s[Y].values - np.column_stack([standardise(s[c]) for c in CONTROLS]) @ r.params[3:]
ax.fill_between(np.exp(xs) / 1e6, pr['mean_ci_lower'], pr['mean_ci_upper'], color=INK_2, alpha=0.12, lw=0)
ax.plot(np.exp(xs) / 1e6, fit, color=INK, lw=1.4, zorder=2)
s = s.assign(y_plot=y_plot)
priced, unpriced = s[s[Y] > 0], s[s[Y] == 0]
ax.scatter(unpriced['pop'] / 1e6, unpriced['y_plot'], s=11, facecolor='white', edgecolor=INK_2, lw=0.6, zorder=3)
ax.scatter(priced['pop'] / 1e6, priced['y_plot'], s=16, color=TAX, edgecolor='white', lw=0.5, zorder=4)
peak = u['turning_pop_m']
ax.axvline(peak, color=INK_2, lw=0.8, ls=(0, (3, 2)), zorder=1)
ax.annotate(f"peak {peak:.1f}m", (peak, 0.18), xycoords=('data', 'axes fraction'), xytext=(3, 0),
            textcoords='offset points', fontsize=7, color=INK_2, va='center')
LABELS = {'nor': (4, 0, 'left'), 'fin': (-4, 0, 'right'), 'swe': (4, 0, 'left'), 'fra': (4, 0, 'left'),
          'usa': (0, -7, 'center'), 'chn': (0, 7, 'center'), 'ind': (0, -7, 'center')}
for n, (dx, dy, ha) in LABELS.items():
    c = s[s['n'] == n].iloc[0]
    ax.annotate(n.upper(), (c['pop'] / 1e6, c['y_plot']), xytext=(dx, dy), textcoords='offset points',
                fontsize=6.5, color=INK, ha=ha, va='center')
ax.set_xscale('log')
ticks = [t for t in [0.01, 0.1, 1, 10, 100, 1000] if s['pop'].min() / 1e6 / 3 < t]
ax.set_xticks(ticks)
ax.set_xticklabels([f'{t:g}' for t in ticks])
# from the points and the fit, not the band, which runs off at the ends
lo, hi = min(y_plot.min(), fit.min()), max(y_plot.max(), fit.max())
ax.set_ylim(lo - 0.1 * (hi - lo), hi + 0.08 * (hi - lo))
ax.set_xlabel('Population 2024 (millions, log scale)', fontsize=8)
ax.set_ylabel('Carbon price 2020–24, net of controls\n(\\$/tCO$_2$)', fontsize=8)
ax.tick_params(labelsize=7)
for ext, kw in [('pdf', {}), ('png', {'dpi': 200})]:
    fig.savefig(f'{FIG}.{ext}', bbox_inches='tight', **kw)

pd.set_option('display.width', 250, 'display.max_columns', 30)
print('no WB population:', NO_POP)
print(res[['spec', 'N', 'p_inverted_u', 'turning_pop_m', 'turning_pop_m_lo', 'turning_pop_m_hi', 'turning_in_range',
           'n_below', 'n_above', 'slope_t_at_min', 'slope_t_at_max']].to_string(float_format=lambda v: f'{v:.3g}'))
