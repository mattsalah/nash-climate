import json
import os
import numpy as np
import pandas as pd
import statsmodels.api as sm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

# Figures and beamer frames for part 3 of the subsidy / tax deck (the evidence):
#   3.1 larger countries favor subsidies: subsidy share sigma_i = s_i / (s_i + T_i) rises with population
#   3.2 the total damages gradient for taxes is negative or zero
#   3.3 the total damages gradient for subsidies is positive
#   3.4 cooperative vs non-cooperative: holding market size (log GDP) constant, the non-cooperative model
#       predicts the subsidy gradient weakens but survives, and the tax gradient turns positive
# Measures (README section 12):
#   s_i  = eps_nonprice, OECD EPS non-price score (renewable trading schemes, low-carbon R&D, solar and
#          wind support), 0-6, 2020
#   T_i  = Dolphin & Merkle effective carbon price, US$/tCO2e (all GHG, explicit carbon taxes and ETS,
#          including subnational schemes), 2020, all countries and those with a positive price; the EPS
#          carbon price score (CO2 tax and trading, 0-6) as a check, and in sigma_i, which needs both
#          instruments on one scale
#   gamma_i = own-country SCC spec 2 (Ricke et al.; BHM long run, SSP2, RCP6.0), the one spec positive for
#          every country; specs 1, 3, 4 in the robustness tables
#   market size = log GDP, current US$, 2015-2020 mean (World Bank NY.GDP.MKTP.CD)
# Writes the R&D-vs-deployment and patent frames, which belong to the learning extension, to
# empirics_backup.tex
#
# Run from the repo root after generate_eps_stringency.py, regress_kitchen_sink.py,
# regress_pred1_periods.py and fetch_patents.py:
#   poetry run python slides_subsidy_tax/make_slides.py
# Writes slides_subsidy_tax/figures/*.pdf (plus .png previews), slides_subsidy_tax/empirics.tex and
# slides_subsidy_tax/empirics_backup.tex, frames to \input into the deck. They use the deck's \deriv
# macro and booktabs

out_dir = 'slides_subsidy_tax'
fig_dir = f'{out_dir}/figures'
tex_filename = f'{out_dir}/empirics.tex'
backup_filename = f'{out_dir}/empirics_backup.tex'

SPECS = [f'scc_mid_spec{s}' for s in range(1, 5)]
DAMAGES = 'scc_mid_spec2'
RAW_CONTROLS = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_1995', 'land_area', 'gdppc']
# fossil assets and land area enter per person (assets per capita, population density) so the controls
# don't themselves scale with country size
KITCHEN_SINK = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density', 'gdppc']
MARKET = KITCHEN_SINK + ['log_gdp']
CONTROLS_NOTE = 'Controls: GDP per capita, Gini, corruption, democracy, fossil assets per capita, population density. HC1 SEs.'
BIG3 = ['usa', 'chn', 'ind']
EU = ['aut', 'bel', 'bgr', 'hrv', 'cyp', 'cze', 'dnk', 'est', 'fin', 'fra', 'deu', 'grc', 'hun', 'irl', 'ita', 'lva',
      'ltu', 'lux', 'mlt', 'nld', 'pol', 'prt', 'rou', 'svk', 'svn', 'esp', 'swe']  # EU-27 in 2020
ETS = EU + ['gbr', 'nor', 'isl']  # EU ETS participants in 2020 (Liechtenstein isn't in the data)
PATENT_YEARS = range(2015, 2020)  # priority years after 2019 are truncated by publication lags
PATENT_PERIODS = [range(2000, 2005), range(2005, 2010), range(2010, 2015), range(2015, 2020)]

# dataviz reference palette, light mode (validated all-pairs): blue = subsidies / R&D, orange = taxes,
# aqua = deployment (below 3:1 contrast, so its line is direct-labeled and has its own marker)
SUBSIDY = '#2a78d6'
TAX = '#eb6834'
DEPLOY = '#00b894'
INK = '#0b0b0b'
INK_2 = '#52514e'
GRID = '#e4e3df'

plt.rcParams.update({
    'font.family': 'sans-serif', 'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9,
    'xtick.labelsize': 8, 'ytick.labelsize': 8, 'axes.edgecolor': INK_2, 'axes.labelcolor': INK,
    'xtick.color': INK_2, 'ytick.color': INK_2, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6, 'axes.axisbelow': True,
    'pdf.fonttype': 42,
})

###### DATA #######

base = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')
controls = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n'] + RAW_CONTROLS]
wb = pd.read_csv('input/kitchen_sink/wb_indicators.csv')
gdp = (wb[(wb['indicator'] == 'NY.GDP.MKTP.CD') & wb['year'].between(2015, 2020)]
       .groupby('n')['value'].mean().rename('gdp').reset_index())
everyone = base[['n', 'pop'] + SPECS].merge(controls, on='n', how='left').merge(gdp, on='n', how='left')

# Dolphin & Merkle: economy-wide price on all GHG, national jurisdictions
dolphin_iso3 = json.load(open('input/dolphin_to_iso3.json'))
dol = pd.read_csv('input/carbon_pricing/carbon_pricing_dolphin.csv')
dol = dol[dol['jurisdiction'].isin(dolphin_iso3) & dol['year'].isin([2020, 2022])]
dol['n'] = dol['jurisdiction'].map(dolphin_iso3).str.lower()
dol = (dol.pivot_table(index='n', columns='year', values='ecp_all_jurGHG_usd_k')
       .rename(columns=lambda y: f'dolphin_{y}').reset_index())

eps_cols = ['eps_carbon_price', 'eps_nonprice', 'RD_SUB', 'FIT_SOLAR', 'FIT_WIND', 'TRADESCH_RENEW']
eps = pd.read_csv('output/data/eps_stringency_2020.csv')[['n'] + eps_cols]
eps['deploy'] = (eps['TRADESCH_RENEW'] + (eps['FIT_SOLAR'] + eps['FIT_WIND']) / 2) / 2

# patents: CCM share of all patent families filed in 2+ offices, fractional counts by inventor country
pat = pd.read_csv('input/patents/oecd_env_patents.csv')
pat = pat[pat['SIZE'] == 'TWO']
pat['n'] = pat['REF_AREA'].str.lower()

def ccm_share(years):
    p = pat[pat['TIME_PERIOD'].isin(years)].pivot_table(index='n', columns='TECH', values='OBS_VALUE', aggfunc='sum')
    return (100 * p['CCM'] / p['TOT']).rename('ccm_share').reset_index()

def finish(d):
    d = d.copy()
    d['pop_m'] = d['pop'] / 1e6
    d['log_pop'] = np.log(d['pop'])
    d['log_gdp'] = np.log(d['gdp'])
    d['ff_assets_pc'] = d['ff_assets_1995'] * 1e12 / d['pop']  # US$ per person (1995 assets, 2020 pop)
    d['pop_density'] = d['pop'] / (d['land_area'] * 1e6)  # people per sq. km
    for y in [2020, 2022]:
        d[f'log_dolphin_{y}'] = np.log(d[f'dolphin_{y}'].where(d[f'dolphin_{y}'] > 0))
    return d

# EPS sample (40 countries); Russia scores 0 on both instruments, so its subsidy share is undefined
df = finish(eps.merge(everyone, on='n', how='left').merge(dol, on='n', how='left')
            .merge(ccm_share(PATENT_YEARS), on='n', how='left'))
df['subsidy_share'] = df['eps_nonprice'] / (df['eps_nonprice'] + df['eps_carbon_price'])
# Dolphin sample (every country with a price and own damages)
dolphin = finish(dol.dropna(subset=['dolphin_2020']).merge(everyone, on='n'))
check = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n', 'carbon_price_dolphin_ghg']].merge(dolphin, on='n')
assert np.allclose(check['carbon_price_dolphin_ghg'], check['dolphin_2020'])
assert (dolphin[DAMAGES] > 0).all()

SAMPLES = {
    'eps': df, 'eps_no_big3': df[~df['n'].isin(BIG3)], 'eps_no_ets': df[~df['n'].isin(ETS)],
    'dol': dolphin, 'dol_no_big3': dolphin[~dolphin['n'].isin(BIG3)], 'dol_no_ets': dolphin[~dolphin['n'].isin(ETS)],
}
for k in ['dol', 'dol_no_big3', 'dol_no_ets']:
    SAMPLES[f'{k}_int'] = SAMPLES[k][SAMPLES[k]['dolphin_2020'] > 0]
SAMPLES['dol_int_2022'] = dolphin[dolphin['dolphin_2022'] > 0]

periods = pd.read_csv('output/regressions/pred1_periods.csv')
periods = periods[(periods['sample'] == 'full') & (periods['controls'] == 'kitchen_sink')
                  & (periods['period'] != 'trend')]

###### REGRESSIONS #######

standardise = lambda x: (x - x.mean()) / x.std()
star = lambda p: r'^{***}' if p < 0.01 else r'^{**}' if p < 0.05 else r'^{*}' if p < 0.1 else ''
s = lambda b, p: f'${b:+.2f}{star(p)}$'

def fit(d, y, x, control_cols=()):
    d = d[[y, x] + list(control_cols)].dropna()
    return sm.OLS(standardise(d[y]), sm.add_constant(standardise(d[[x] + list(control_cols)]))).fit(cov_type='HC1')

def coef(y, x, control_cols=(), sample='eps'):
    m = fit(SAMPLES[sample], y, x, control_cols)
    return m.params[x], m.pvalues[x], int(m.nobs), m.bse[x]

def cell(y, x, control_cols=(), sample='eps'):
    b, p, _, _ = coef(y, x, control_cols, sample)
    return s(b, p)

def log_fit(d, x, y):
    # OLS of y on log x, for the fitted lines drawn on the log axes
    m = sm.OLS(d[y], sm.add_constant(np.log(d[x]))).fit(cov_type='HC1')
    grid = np.geomspace(d[x].min(), d[x].max(), 100)
    return grid, m.params.iloc[0] + m.params.iloc[1] * np.log(grid), m

def residualise(d, v, control_cols):
    return sm.OLS(d[v], sm.add_constant(d[control_cols])).fit().resid

# the four outcomes of claims 3.2-3.4: (column, sample, label)
OUTCOMES = {
    'subsidy': ('eps_nonprice', 'eps', r'Subsidies $s_i$ (EPS)'),
    'tax_all': ('dolphin_2020', 'dol', r'Taxes: price, all'),
    'tax_int': ('log_dolphin_2020', 'dol_int', r'Taxes: log price, $>0$'),
    'tax_eps': ('eps_carbon_price', 'eps', r'Taxes: EPS score'),
}

###### FIGURES #######

os.makedirs(fig_dir, exist_ok=True)

def label(ax, d, x, y, offsets):
    for n, (dx, dy) in offsets.items():
        row = d[d['n'] == n].iloc[0]
        ax.annotate(n.upper(), (row[x], row[y]), xytext=(dx, dy), textcoords='offset points',
                    fontsize=7, color=INK_2, ha='center' if dx == 0 else 'left' if dx > 0 else 'right',
                    va='center')

def dots(ax, d, x, y, color, size=26):
    # 2px surface ring keeps overlapping marks distinct (scores are on a 0.5-point grid)
    ax.scatter(d[x], d[y], s=size, color=color, edgecolor='white', linewidth=0.8, zorder=3)

def save(fig, name):
    fig.savefig(f'{fig_dir}/{name}.pdf', bbox_inches='tight')
    fig.savefig(f'{fig_dir}/{name}.png', dpi=200, bbox_inches='tight')
    plt.close(fig)

def damages_axis(ax):
    ax.set_xscale('log')
    ax.set_xticks([0.01, 0.1, 1, 10, 100])
    ax.set_xticklabels(['0.01', '0.1', '1', '10', '100'])
    ax.set_xlabel(r'Own damages $\gamma_i$: own-country SCC, \$/tCO$_2$ (log scale)')

# 3.1: log population vs subsidy share
p1 = df.dropna(subset=['subsidy_share'])
rho1, rho1_p = spearmanr(p1['pop_m'], p1['subsidy_share'])
fig, ax = plt.subplots(figsize=(5.6, 2.6))
xs, ys, _ = log_fit(p1, 'pop_m', 'subsidy_share')
ax.plot(xs, ys, color=INK_2, linewidth=1.2, zorder=2)
dots(ax, p1, 'pop_m', 'subsidy_share', SUBSIDY)
label(ax, p1, 'pop_m', 'subsidy_share', {
    'chn': (-5, 0), 'ind': (-5, 6), 'usa': (5, 0), 'idn': (-5, 6), 'bra': (5, -6), 'jpn': (5, -7),
    'deu': (5, 3), 'gbr': (5, 0), 'fra': (5, -4), 'mex': (5, 0), 'aus': (-5, 0), 'tur': (5, 4),
    'swe': (5, 0), 'isl': (5, 0), 'lux': (5, 0), 'zaf': (5, 0), 'esp': (5, 0)})
ax.set_xscale('log')
ax.set_xticks([0.5, 1, 5, 10, 50, 100, 500, 1000])
ax.set_xticklabels(['0.5', '1', '5', '10', '50', '100', '500', '1,000'])
ax.set_ylim(-0.05, 1.08)
ax.set_xlabel('Population, 2020 (millions, log scale)')
ax.set_ylabel(r'Subsidy share $\sigma_i$')
save(fig, 'size_subsidy_share')

# 3.2: damages vs the Dolphin carbon price. Countries that price on a log scale, with the OLS line of
# log price on log damages; zero-price countries as a hollow strip at the bottom (no line through them)
ZERO_Y = 0.03
priced = dolphin[dolphin['dolphin_2020'] > 0]
unpriced = dolphin[dolphin['dolphin_2020'] == 0].assign(dolphin_2020=ZERO_Y)
fig, ax = plt.subplots(figsize=(5.2, 2.7))
lf = sm.OLS(np.log(priced['dolphin_2020']), sm.add_constant(np.log(priced[DAMAGES]))).fit()
grid = np.geomspace(priced[DAMAGES].min(), priced[DAMAGES].max(), 100)
ax.plot(grid, np.exp(lf.params.iloc[0] + lf.params.iloc[1] * np.log(grid)), color=INK_2, linewidth=1.2, zorder=2)
dots(ax, priced, DAMAGES, 'dolphin_2020', TAX, size=20)
ax.scatter(unpriced[DAMAGES], unpriced['dolphin_2020'], s=14, facecolor='white', edgecolor=INK_2, linewidth=0.7, zorder=3)
label(ax, pd.concat([priced, unpriced]), DAMAGES, 'dolphin_2020', {
    'usa': (0, 8), 'chn': (0, 8), 'ind': (0, 8), 'swe': (5, 0), 'nor': (0, 8), 'fin': (-5, 0), 'fra': (5, 0),
    'deu': (5, 0), 'jpn': (5, 0), 'can': (0, 8), 'zaf': (5, 0), 'mex': (5, 0)})
damages_axis(ax)
ax.set_yscale('log')
ax.set_yticks([ZERO_Y, 0.1, 1, 10, 100])
ax.set_yticklabels(['0', '0.1', '1', '10', '100'])
ax.set_ylim(0.02, 150)
ax.set_ylabel('Carbon price, 2020\n(\\$/tCO$_2$e, log scale)')
save(fig, 'damages_tax')

# 3.3: damages vs the EPS non-price score
fig, ax = plt.subplots(figsize=(5.2, 2.6))
xs, ys, _ = log_fit(df, DAMAGES, 'eps_nonprice')
ax.plot(xs, ys, color=INK_2, linewidth=1.2, zorder=2)
dots(ax, df, DAMAGES, 'eps_nonprice', SUBSIDY)
label(ax, df, DAMAGES, 'eps_nonprice', {
    'usa': (0, 8), 'ind': (0, 8), 'chn': (0, 8), 'jpn': (5, -6), 'deu': (-6, 6), 'gbr': (5, 0),
    'fra': (5, 0), 'swe': (5, 0), 'aus': (-5, 0), 'bra': (5, 0)})
damages_axis(ax)
ax.set_xticks([0.1, 1, 10, 100])
ax.set_xticklabels(['0.1', '1', '10', '100'])
ax.set_ylim(-0.25, 5)
ax.set_ylabel(r'Non-price score $s_i$ (0–6), 2020')
save(fig, 'damages_subsidy')

# 3.4: damage coefficients with controls vs controls + market size, by spec, subsidies and taxes
fig, axes = plt.subplots(1, 2, figsize=(5.6, 2.4), sharey=True)
for ax, (key, color, title) in zip(axes, [('subsidy', SUBSIDY, 'Subsidies (EPS non-price score)'),
                                          ('tax_all', TAX, 'Taxes (carbon price, all countries)')]):
    y, smp, _ = OUTCOMES[key]
    ax.axvline(0, color=INK_2, linewidth=0.8, zorder=1)
    for i, spec in enumerate(SPECS):
        for cols, shift, face, name in [(KITCHEN_SINK, -0.13, 'white', 'Controls'),
                                        (MARKET, 0.13, color, '+ market size (log GDP)')]:
            b, _, _, se = coef(y, spec, cols, smp)
            ax.errorbar(b, i + shift, xerr=1.645 * se, color=color, marker='o', markersize=5,
                        markerfacecolor=face, markeredgecolor=color, markeredgewidth=1.2, elinewidth=1, capsize=0,
                        zorder=3, label=name if i == 0 else None)
    ax.set_title(title, loc='left', color=INK)
    ax.set_xlabel('Std. coefficient on own damages, 90% CI')
    ax.grid(axis='y', visible=False)
axes[0].set_yticks(range(len(SPECS)))
axes[0].set_yticklabels([f'Spec {c[-1]}' for c in SPECS])
axes[0].invert_yaxis()
axes[0].legend(loc='lower left', bbox_to_anchor=(0, 1.1), ncol=2, frameon=False, fontsize=7.5, handletextpad=0.3)
fig.tight_layout(w_pad=1.2)
save(fig, 'market_size')

# backup: the R&D and deployment gradients by 5-year period, on damages and on size
PERIOD_LABELS = ['1991–95', '1996–00', '2001–05', '2006–10', '2011–15', '2016–20']
fig, axes = plt.subplots(1, 2, figsize=(5.6, 2.5), sharey=True)
for ax, (x, title) in zip(axes, [(DAMAGES, r'Own damages $\gamma_i$'), ('log_pop', 'Size (log population)')]):
    ax.axhline(0, color=INK_2, linewidth=0.8, zorder=1)
    for y, color, marker, name, shift in [('rd', SUBSIDY, 'o', 'R&D', -0.08), ('deploy', DEPLOY, 's', 'Deployment', 0.08)]:
        d = periods[(periods['x'] == x) & (periods['outcome'] == y)].set_index('period').loc[
            ['1991_1995', '1996_2000', '2001_2005', '2006_2010', '2011_2015', '2016_2020']]
        t = np.arange(len(d)) + shift
        ax.errorbar(t, d['std_coef'], yerr=1.645 * d['std_se'], color=color, marker=marker, markersize=4.5,
                    linewidth=1.6, elinewidth=1, capsize=0, markeredgecolor='white', markeredgewidth=0.6, zorder=3)
        ax.annotate(name, (t[-1], d['std_coef'].iloc[-1]), xytext=(6, 0), textcoords='offset points',
                    fontsize=7, color=INK, va='center')
    ax.set_xticks(range(len(PERIOD_LABELS)))
    ax.set_xticklabels(PERIOD_LABELS, rotation=40, ha='right')
    ax.set_xlim(-0.4, len(PERIOD_LABELS) + 0.9)
    ax.set_title(title, loc='left', color=INK)
axes[0].set_ylabel('Std. coefficient, 90% CI')
fig.tight_layout(w_pad=1.0)
save(fig, 'periods_rd_deploy')

# backup: added-variable plot, CCM patent share on log population net of the controls
pv = df[['n', 'ccm_share', 'log_pop'] + KITCHEN_SINK].dropna()
pv['ccm_resid'] = residualise(pv, 'ccm_share', KITCHEN_SINK)
pv['pop_resid'] = residualise(pv, 'log_pop', KITCHEN_SINK)
fig, ax = plt.subplots(figsize=(4.8, 2.6))
av = sm.OLS(pv['ccm_resid'], sm.add_constant(pv['pop_resid'])).fit()
grid = np.linspace(pv['pop_resid'].min(), pv['pop_resid'].max(), 50)
ax.plot(grid, av.params.iloc[0] + av.params.iloc[1] * grid, color=INK_2, linewidth=1.2, zorder=2)
dots(ax, pv, 'pop_resid', 'ccm_resid', SUBSIDY)
label(ax, pv, 'pop_resid', 'ccm_resid', {'usa': (5, 0), 'chn': (0, 8), 'ind': (5, 0), 'jpn': (5, 0), 'deu': (0, 8),
                                          'kor': (5, 0), 'dnk': (5, 0), 'isl': (5, 0), 'lux': (5, 0), 'che': (-5, 0)})
ax.set_xlabel('Log population, net of controls')
ax.set_ylabel('CCM patent share (pp),\nnet of controls')
save(fig, 'patents_size')

###### TEX #######

K = KITCHEN_SINK
summary_rows = [
    (r'Subsidy score $s_i$ (EPS, 0--6)', df['eps_nonprice']),
    (r'Carbon price score $T_i$ (EPS, 0--6)', df['eps_carbon_price']),
    (r'Subsidy share $\sigma_i$', df['subsidy_share']),
    (r'Carbon price (\$/tCO$_2$e), all countries', dolphin['dolphin_2020']),
    (r'Own damages $\gamma_i$ (\$/tCO$_2$), EPS countries', df[DAMAGES]),
    (r'Population (millions), EPS countries', df['pop_m']),
]
summary = '\n'.join(f'      {name} & {v.count()} & {v.mean():.2f} & {v.median():.2f} & {v.min():.2f} & {v.max():.2f} \\\\'
                    for name, v in summary_rows)
n_priced = int((dolphin['dolphin_2020'] > 0).sum())

# 3.1
b1, p1_, n1, _ = coef('subsidy_share', 'log_pop')
b1k, p1k, n1k, _ = coef('subsidy_share', 'log_pop', K)
b1x, p1x, n1x, _ = coef('subsidy_share', 'log_pop', K, 'eps_no_big3')

# 3.2-3.4: spec 2 coefficients, none / controls / controls + market size
C = {key: {name: coef(y, DAMAGES, cols, smp) for name, cols in [('raw', []), ('k', K), ('m', MARKET)]}
     for key, (y, smp, _) in OUTCOMES.items()}
cs = lambda key, name: s(C[key][name][0], C[key][name][1])
sub_other = [coef('eps_nonprice', spec, MARKET, 'eps') for spec in SPECS if spec != DAMAGES]
sub_other_txt = ', '.join(s(b, p) for b, p, _, _ in sub_other)
corr_dmg_gdp = np.log(df[DAMAGES]).corr(df['log_gdp'])

# robustness 1: damages specs x (controls, + market size)
spec_rows = []
for key, (y, smp, name) in OUTCOMES.items():
    for cname, cols in [('controls', K), (r'+ log GDP', MARKET)]:
        cells = ' & '.join(cell(y, spec, cols, smp) for spec in SPECS)
        spec_rows.append(f'      {name if cname == "controls" else ""} & {cname} & {cells} \\\\')
    spec_rows.append(r'      \addlinespace')
spec_table = '\n'.join(spec_rows[:-1])

# robustness 2: samples, spec 2
SAMPLE_COLS = [('', 'Baseline'), ('_no_big3', 'No US/CHN/IND'), ('_no_ets', 'No ETS members'), ('2022', 'Prices in 2022')]
def sample_cell(key, suffix, cols):
    y, smp, _ = OUTCOMES[key]
    if suffix == '2022':
        if not smp.startswith('dol'):
            return '--'
        return cell(y.replace('2020', '2022'), DAMAGES, cols, 'dol_int_2022' if smp == 'dol_int' else 'dol')
    smp = smp.replace('_int', '') + suffix + ('_int' if smp == 'dol_int' else '')
    return cell(y, DAMAGES, cols, smp)
sample_rows = []
for key, (y, smp, name) in OUTCOMES.items():
    for cname, cols in [('controls', K), (r'+ log GDP', MARKET)]:
        cells = ' & '.join(sample_cell(key, suffix, cols) for suffix, _ in SAMPLE_COLS)
        sample_rows.append(f'      {name if cname == "controls" else ""} & {cname} & {cells} \\\\')
    sample_rows.append(r'      \addlinespace')
sample_table = '\n'.join(sample_rows[:-1])

tex = rf"""% Generated by slides_subsidy_tax/make_slides.py -- edit the script, not this file.
% Part 3 of the deck (evidence). Needs \usepackage{{booktabs}} and the deck's \deriv macro.
% Backup frames for the learning extension are in empirics_backup.tex.

% =====================================================
\section{{Evidence}}
% =====================================================

\begin{{frame}}{{Evidence: data and measurement}}
  \hypertarget{{main_pred}}{{}}
  \begin{{itemize}}
    \item \textbf{{Subsidies $s_i$:}} OECD EPS non-price score (0--6), 2020: renewable certificate schemes, low-carbon public R\&D, solar and wind feed-in support; 40 countries (OECD + BRIICS)
    \item \textbf{{Taxes $T_i$:}} effective carbon price, \$/tCO$_2$e, 2020 (Dolphin \& Merkle): carbon taxes and ETS, {len(dolphin)} countries, {n_priced} with a positive price. EPS carbon price score (0--6) as a check
    \item \textbf{{Damages $\gamma_i$:}} own-country SCC (Ricke et al.\ 2018; BHM long run, SSP2, RCP6.0); \textbf{{size:}} population; \textbf{{market size:}} log GDP
    \item Cross-country patterns, not causal estimates
  \end{{itemize}}
  \vspace{{0.2em}}
  \centering\footnotesize
  \begin{{tabular}}{{lrrrrr}}
    \toprule
    & N & Mean & Median & Min & Max \\
    \midrule
{summary}
    \bottomrule
  \end{{tabular}}
\end{{frame}}

\begin{{frame}}{{Larger countries favor subsidies}}
  \centering
  \includegraphics[height=4.8cm,width=\textwidth,keepaspectratio]{{figures/size_subsidy_share}}

  \raggedright\small
  Subsidy share $\sigma_i = s_i/(s_i+T_i)$ (EPS scores). Rank correlation with population {rho1:.2f} ($p<{max(rho1_p, 0.001):.3f}$).
  Coefficient on log population: {s(b1, p1_)} raw (N = {n1}), {s(b1k, p1k)} with controls, {s(b1x, p1x)} with controls excl.\ US/CHN/IND (N = {n1x}).

  \vfill\footnotesize Standardised coefficients. {CONTROLS_NOTE} Russia scores 0 on both instruments and drops out.
\end{{frame}}

\begin{{frame}}{{Taxes: a negative or zero damages gradient}}
  \centering
  \includegraphics[height=4.6cm,width=\textwidth,keepaspectratio]{{figures/damages_tax}}

  \raggedright\small
  \begin{{itemize}}
    \item All countries: {cs('tax_all', 'raw')} raw, {cs('tax_all', 'k')} with controls (N = {C['tax_all']['k'][2]})
    \item Countries that price carbon (log price): {cs('tax_int', 'raw')} raw, {cs('tax_int', 'k')} with controls (N = {C['tax_int']['k'][2]})
    \item EPS carbon price score: {cs('tax_eps', 'raw')} raw, {cs('tax_eps', 'k')} with controls (N = {C['tax_eps']['k'][2]})
  \end{{itemize}}
  \vfill\footnotesize Standardised coefficients on own damages (spec 2). {CONTROLS_NOTE} Figure: Dolphin \& Merkle carbon price; hollow: no carbon price ({len(dolphin) - n_priced} countries); line: OLS of log price on log damages, countries that price. \deriv{{app_tax}}{{Why taxes behave differently from subsidies}}
\end{{frame}}

\begin{{frame}}{{Subsidies: a positive damages gradient}}
  \centering
  \includegraphics[height=4.6cm,width=\textwidth,keepaspectratio]{{figures/damages_subsidy}}

  \raggedright\small
  \begin{{itemize}}
    \item {cs('subsidy', 'raw')} raw, {cs('subsidy', 'k')} with controls (N = {C['subsidy']['k'][2]})
    \item Positive in all four damages specs (robustness)
  \end{{itemize}}
  \vfill\footnotesize Standardised coefficients on own damages (spec 2). {CONTROLS_NOTE} Line: OLS on log damages.
\end{{frame}}

\begin{{frame}}{{Cooperative or non-cooperative? Holding market size constant}}
  \centering
  \includegraphics[height=4.4cm,width=\textwidth,keepaspectratio]{{figures/market_size}}

  \raggedright\small
  \begin{{itemize}}
    \item \textbf{{Subsidies should weaken but survive --- they do.}} Specs 1, 3, 4: {sub_other_txt}. Spec 2: {cs('subsidy', 'k')} $\to$ {cs('subsidy', 'm')}, where log damages and log GDP correlate {corr_dmg_gdp:.2f}
    \item \textbf{{Taxes should turn positive --- they don't.}} All countries {cs('tax_all', 'k')} $\to$ {cs('tax_all', 'm')}; countries that price {cs('tax_int', 'k')} $\to$ {cs('tax_int', 'm')}
    % TODO: what the tax result needs (outline point 3.4.2 was left open)
  \end{{itemize}}
  \vfill\footnotesize Hollow: with controls; filled: + log GDP (2015--20 mean). {CONTROLS_NOTE}
\end{{frame}}

\begin{{frame}}{{Robustness: damages specs and market size}}
  \centering\scriptsize
  \begin{{tabular}}{{llcccc}}
    \toprule
    Outcome & Controls & Spec 1 & Spec 2 & Spec 3 & Spec 4 \\
    \midrule
{spec_table}
    \bottomrule
  \end{{tabular}}

  \vspace{{0.5em}}\raggedright\footnotesize
  Standardised OLS coefficients on own damages; $^{{*}}p<0.1$, $^{{**}}p<0.05$, $^{{***}}p<0.01$. {CONTROLS_NOTE}
  Own-SCC specs (Ricke et al.\ 2018): 1 BHM short run; 2 BHM long run; 3 BHM rich/poor, SSP1; 4 BHM short run, 3\% discounting.
  Taxes: Dolphin \& Merkle carbon price, all countries or those with a positive price (log); EPS carbon price score.
\end{{frame}}

\begin{{frame}}{{Robustness: samples}}
  \centering\scriptsize
  \begin{{tabular}}{{llcccc}}
    \toprule
    Outcome & Controls & {' & '.join(n for _, n in SAMPLE_COLS)} \\
    \midrule
{sample_table}
    \bottomrule
  \end{{tabular}}

  \vspace{{0.5em}}\raggedright\footnotesize
  Standardised OLS coefficients on own damages (spec 2); $^{{*}}p<0.1$, $^{{**}}p<0.05$, $^{{***}}p<0.01$. {CONTROLS_NOTE}
  Taxes: Dolphin \& Merkle carbon price, all countries or those with a positive price (log); EPS carbon price score. ETS members: EU-27, UK, Norway, Iceland. The EPS ends in 2020.
\end{{frame}}
"""

# backup frames: the learning extension
per = lambda x, y, p: periods[(periods['x'] == x) & (periods['outcome'] == y) & (periods['period'] == p)].iloc[0]
pc = lambda x, y, p: s(per(x, y, p)['std_coef'], per(x, y, p)['std_p'])
bpk, ppk, npk, _ = coef('ccm_share', 'log_pop', K)
bp0, pp0, _, _ = coef('ccm_share', 'log_pop')
bpx, ppx, _, _ = coef('ccm_share', 'log_pop', K, 'eps_no_big3')
bpd, ppd, _, _ = coef('ccm_share', DAMAGES, K)
patent_path = []
for years in PATENT_PERIODS:
    d = finish(eps[['n']].merge(everyone, on='n').merge(dol, on='n', how='left').merge(ccm_share(years), on='n'))
    m = fit(d, 'ccm_share', 'log_pop', K)
    patent_path.append(f"{years[0]}--{str(years[-1])[2:]} {s(m.params['log_pop'], m.pvalues['log_pop'])}")

backup = rf"""% Generated by slides_subsidy_tax/make_slides.py -- edit the script, not this file.
% Backup frames for the learning extension. Needs the deck's figures/ folder.

\begin{{frame}}{{Extension: the subsidy gradient shifts from R\&D to deployment}}
  \centering
  \includegraphics[height=4.6cm,width=\textwidth,keepaspectratio]{{figures/periods_rd_deploy}}

  \raggedright\small
  \begin{{itemize}}
    \item \textbf{{1990s:}} R\&D carries the gradient (size {pc('log_pop', 'rd', '1991_1995')}, damages {pc(DAMAGES, 'rd', '1991_1995')}); deployment flat or negative (damages {pc(DAMAGES, 'deploy', '1991_1995')})
    \item \textbf{{2010s:}} deployment takes over (damages {pc(DAMAGES, 'deploy', '2016_2020')}, size {pc('log_pop', 'deploy', '2016_2020')}), mostly renewable certificate schemes
  \end{{itemize}}
  \vfill\footnotesize Coefficient on own damages (left) or log population (right) by 5-year period, EPS scores averaged over the period, with controls (GDP per capita as the period mean); 90\% CIs, HC1 SEs. N = 40 per period.
\end{{frame}}

\begin{{frame}}{{Extension: larger countries' research tilts toward mitigation}}
  \centering
  \includegraphics[height=4.6cm,width=\textwidth,keepaspectratio]{{figures/patents_size}}

  \raggedright\small
  \begin{{itemize}}
    \item With controls, the climate change mitigation (CCM) share of patents rises with size: {s(bpk, ppk)} (N = {npk}); {s(bpx, ppx)} without US/CHN/IND
    \item The tilt emerges over time: {'; '.join(patent_path)}
  \end{{itemize}}
  \vfill\footnotesize Added-variable plot: CCM share of patent families filed in 2+ offices (OECD), 2015--19, and log population, each net of the controls. {CONTROLS_NOTE} Raw: {s(bp0, pp0)}. On own damages instead of size: {s(bpd, ppd)}.
\end{{frame}}
"""

with open(tex_filename, 'w') as f:
    f.write(tex)
with open(backup_filename, 'w') as f:
    f.write(backup)

print(f"3.1 subsidy share on log pop: raw {b1:+.2f} (p={p1_:.3f}), controls {b1k:+.2f} (p={p1k:.3f}), no big 3 {b1x:+.2f} (p={p1x:.3f})")
for key in OUTCOMES:
    print(f"{key}: " + ', '.join(f"{name} {C[key][name][0]:+.2f} (p={C[key][name][1]:.3f}, N={C[key][name][2]})" for name in C[key]))
print(f"Subsidies, + market size, specs 1/3/4: {[(round(b, 2), round(p, 3)) for b, p, _, _ in sub_other]}")
print(f"Saved figures to {fig_dir}/ and frames to {tex_filename}, {backup_filename}")
