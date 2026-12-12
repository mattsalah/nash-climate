import os
import numpy as np
import pandas as pd
import statsmodels.api as sm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

# Figures and beamer frames for the two testable predictions of the subsidy / tax substitution
# mechanism, using the OECD EPS price / non-price split (README sections 6, 6a):
#   1. larger countries tilt toward subsidies: subsidy share sigma_i = s_i / (s_i + T_i) rises
#      with population
#   2. higher-damage countries subsidize more but don't tax more: s_i rises and T_i falls with
#      own CSCC gamma_i
# where s_i = eps_nonprice (renewable trading schemes, low-carbon R&D, solar and wind support) and
# T_i = eps_carbon_price (CO2 tax and CO2 trading), both 0-6 scores for 2020. Damages are own
# country SCC spec 2 (Ricke et al.; BHM long run, SSP2, RCP6.0, PRTP 2%), the one spec positive
# for every EPS country, so it can go on a log axis. Specs 1, 3, 4 are in the robustness table
#
# Run from the repo root after generate_eps_stringency.py and regress_kitchen_sink.py:
#   poetry run python slides_subsidy_tax/make_slides.py
# Writes slides_subsidy_tax/figures/*.pdf (plus .png previews) and slides_subsidy_tax/empirics.tex,
# a set of frames to \input into the deck. The frames use the deck's \deriv macro and booktabs

out_dir = 'slides_subsidy_tax'
fig_dir = f'{out_dir}/figures'
tex_filename = f'{out_dir}/empirics.tex'

SPECS = [f'scc_mid_spec{s}' for s in range(1, 5)]
DAMAGES = 'scc_mid_spec2'
RAW_CONTROLS = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_1995', 'land_area', 'gdppc']
# fossil assets and land area enter per person (assets per capita, population density) so the controls
# don't themselves scale with country size, which is the regressor of interest in prediction 1
KITCHEN_SINK = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density', 'gdppc']
BIG3 = ['usa', 'chn', 'ind']

# dataviz reference palette, light mode: slot 1 (blue) = subsidies, slot 2 (orange) = taxes
SUBSIDY = '#2a78d6'
TAX = '#eb6834'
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
world_pop = base.loc[base['n'] == 'wld', 'pop'].iloc[0]
base['pop_share'] = 100 * base['pop'] / world_pop
controls = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n'] + RAW_CONTROLS]
df = (pd.read_csv('output/data/eps_stringency_2020.csv')[['n', 'eps_carbon_price', 'eps_nonprice']]
      .merge(base[['n', 'pop', 'pop_share'] + SPECS], on='n', how='left')
      .merge(controls, on='n', how='left'))
# Russia scores 0 on both, so its share is undefined and it drops from prediction 1
df['subsidy_share'] = df['eps_nonprice'] / (df['eps_nonprice'] + df['eps_carbon_price'])
df['pop_m'] = df['pop'] / 1e6
df['log_pop'] = np.log(df['pop'])
df['ff_assets_pc'] = df['ff_assets_1995'] * 1e12 / df['pop']  # US$ per person (1995 assets, 2020 pop)
df['pop_density'] = df['pop'] / (df['land_area'] * 1e6)  # people per sq. km

###### REGRESSIONS #######

standardise = lambda x: (x - x.mean()) / x.std()
star = lambda p: r'^{***}' if p < 0.01 else r'^{**}' if p < 0.05 else r'^{*}' if p < 0.1 else ''

def std_coef(y, x, control_cols=(), excluded=()):
    d = df[~df['n'].isin(excluded)][[y, x] + list(control_cols)].dropna()
    m = sm.OLS(standardise(d[y]), sm.add_constant(standardise(d[[x] + list(control_cols)]))).fit(cov_type='HC1')
    return m.params[x], m.pvalues[x], int(m.nobs)

def fmt(y, x, control_cols=(), excluded=()):
    b, p, _ = std_coef(y, x, control_cols, excluded)
    return f'${b:+.2f}{star(p)}$'

def log_fit(d, x, y):
    # OLS of y on log x, for the fitted lines drawn on the log axes
    m = sm.OLS(d[y], sm.add_constant(np.log(d[x]))).fit(cov_type='HC1')
    grid = np.geomspace(d[x].min(), d[x].max(), 100)
    return grid, m.params.iloc[0] + m.params.iloc[1] * np.log(grid), m

###### FIGURES #######

os.makedirs(fig_dir, exist_ok=True)

def label(ax, d, x, y, offsets):
    for n, (dx, dy) in offsets.items():
        row = d[d['n'] == n].iloc[0]
        ax.annotate(n.upper(), (row[x], row[y]), xytext=(dx, dy), textcoords='offset points',
                    fontsize=7, color=INK_2, ha='center' if dx == 0 else 'left' if dx > 0 else 'right',
                    va='center')

def dots(ax, d, x, y, color):
    # 2px surface ring keeps overlapping marks distinct (scores are on a 0.5-point grid)
    ax.scatter(d[x], d[y], s=26, color=color, edgecolor='white', linewidth=0.8, zorder=3)

def save(fig, name):
    fig.savefig(f'{fig_dir}/{name}.pdf', bbox_inches='tight')
    fig.savefig(f'{fig_dir}/{name}.png', dpi=200, bbox_inches='tight')
    plt.close(fig)

# prediction 1: log population vs subsidy share
p1 = df.dropna(subset=['subsidy_share'])
rho1, rho1_p = spearmanr(p1['pop_m'], p1['subsidy_share'])
fig, ax = plt.subplots(figsize=(5.6, 2.6))
xs, ys, fit1 = log_fit(p1, 'pop_m', 'subsidy_share')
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
save(fig, 'pred1_size_subsidy_share')

# prediction 2: damages vs subsidy and tax scores, one shared y-scale (both 0-6 EPS scores)
fig, axes = plt.subplots(1, 2, figsize=(5.6, 2.6), sharey=True)
fits2 = {}
LABELS2 = {
    'eps_nonprice': {'usa': (0, 8), 'ind': (0, 8), 'chn': (0, 8), 'jpn': (5, -6), 'deu': (-5, 0), 'gbr': (5, 0),
                     'fra': (5, 0), 'swe': (5, 0), 'aus': (-5, 0), 'bra': (5, 0)},
    'eps_carbon_price': {'usa': (0, 8), 'chn': (0, 8), 'ind': (5, 0), 'jpn': (5, 0), 'fra': (5, 0),
                         'swe': (0, 8), 'gbr': (0, 8)},
}
for ax, (y, color, title) in zip(axes, [('eps_nonprice', SUBSIDY, r'Subsidies $s_i$ (non-price score)'),
                                        ('eps_carbon_price', TAX, r'Taxes $T_i$ (carbon price score)')]):
    xs, ys, fits2[y] = log_fit(df, DAMAGES, y)
    ax.plot(xs, ys, color=INK_2, linewidth=1.2, zorder=2)
    dots(ax, df, DAMAGES, y, color)
    label(ax, df, DAMAGES, y, LABELS2[y])
    ax.set_xscale('log')
    ax.set_xticks([0.1, 1, 10, 100])
    ax.set_xticklabels(['0.1', '1', '10', '100'])
    ax.set_title(title, loc='left', color=INK)
axes[0].set_ylim(-0.25, 5)
axes[0].set_ylabel('EPS score (0–6), 2020')
fig.supxlabel(r'Own damages $\gamma_i$: own-country SCC, \$/tCO$_2$ (log scale)', fontsize=9, y=0.02)
fig.tight_layout(w_pad=1.5)
save(fig, 'pred2_damages_subsidy_tax')

###### TEX #######

n_eps = len(df)
coef = lambda y, x, c=(): std_coef(y, x, c)
b1, p1_, n1 = coef('subsidy_share', 'log_pop')
b1k, p1k, n1k = coef('subsidy_share', 'log_pop', KITCHEN_SINK)
b1x, p1x, n1x = std_coef('subsidy_share', 'log_pop', KITCHEN_SINK, BIG3)
bs, ps, _ = coef('eps_nonprice', DAMAGES, KITCHEN_SINK)
bt, pt, n2k = coef('eps_carbon_price', DAMAGES, KITCHEN_SINK)
s = lambda b, p: f'${b:+.2f}{star(p)}$'

summary_rows = [
    (r'Subsidy score $s_i$ (0--6)', df['eps_nonprice']),
    (r'Carbon price score $T_i$ (0--6)', df['eps_carbon_price']),
    (r'Subsidy share $\sigma_i$', df['subsidy_share']),
    (r'Population (millions)', df['pop_m']),
    (r'Own damages $\gamma_i$ (\$/tCO$_2$)', df[DAMAGES]),
]
summary = '\n'.join(f'      {name} & {v.count()} & {v.mean():.2f} & {v.median():.2f} & {v.min():.2f} & {v.max():.2f} \\\\'
                    for name, v in summary_rows)

# size enters prediction 1 in logs (no functional form from theory; linear pop share is the robustness
# check) and prediction 2 linearly (own damages are linear in population, so pop share is the theory's
# size measure there; log pop is left blank for those rows)
ROBUST_X = [('log_pop', 'Log pop.'), ('pop_share', 'Pop. share')] + [(c, f'Spec {c[-1]}') for c in SPECS]
PRED2 = ['eps_nonprice', 'eps_carbon_price']
robust_rows = []
for y, name in [('subsidy_share', r'Subsidy share $\sigma_i$'), ('eps_nonprice', r'Subsidies $s_i$'),
                ('eps_carbon_price', r'Taxes $T_i$')]:
    for cname, cols, excl in [('none', [], []), ('controls', KITCHEN_SINK, []),
                              (r'controls, no US/CHN/IND', KITCHEN_SINK, BIG3)]:
        cells = ' & '.join('--' if (y in PRED2 and x == 'log_pop') else fmt(y, x, cols, excl) for x, _ in ROBUST_X)
        robust_rows.append(f'      {name if cname == "none" else ""} & {cname} & {cells} \\\\')
    robust_rows.append(r'      \addlinespace')
robust = '\n'.join(robust_rows[:-1])

tex = rf"""% Generated by slides_subsidy_tax/make_slides.py -- edit the script, not this file.
% Needs \usepackage{{booktabs}} and the deck's \deriv macro.

\begin{{frame}}{{Testable predictions}}
  \hypertarget{{main_pred}}{{}}
  If this mechanism is right, we should see patterns that an instrument-neutral collective action model does not predict:
  \vspace{{0.5em}}
  \begin{{enumerate}}
    \item \textbf{{Larger countries tilt toward subsidies}} (higher subsidy share of mitigation policy)
    \item \textbf{{Higher-damage (larger) countries subsidize more strongly, but not tax more strongly}}, consistent with substitution: $T_i=\gamma_i-s_i$
  \end{{enumerate}}
  We also should be able to pick up these effects in \textbf{{domestic political debates}}: when talking about subsidies, international competition should be disproportionately invoked by proponents of the subsidy; the reverse should hold for taxes

  \vfill\footnotesize \deriv{{app_tax}}{{Why taxes behave differently from subsidies}}
\end{{frame}}

% =====================================================
\section{{Empirics}}
% =====================================================

\begin{{frame}}{{Empirics: data and measurement}}
  \begin{{itemize}}
    \item \textbf{{Sample:}} the {n_eps} countries in the OECD Environmental Policy Stringency (EPS) index (OECD + BRIICS), 2020
    \item \textbf{{Subsidies $s_i$:}} EPS non-price climate score (0--6): renewable portfolio / certificate schemes, low-carbon public R\&D, solar and wind feed-in support
    \item \textbf{{Taxes $T_i$:}} EPS carbon price score (0--6): CO$_2$ tax and CO$_2$ emissions trading
    \item \textbf{{Size:}} population; \textbf{{damages $\gamma_i$:}} own-country SCC (Ricke et al.\ 2018; BHM long run, SSP2, RCP6.0)
    \item Policy-design scores, not \$/t; simple cross-country validation, not causal identification
  \end{{itemize}}
  \vspace{{0.3em}}
  \centering\footnotesize
  \begin{{tabular}}{{lrrrrr}}
    \toprule
    & N & Mean & Median & Min & Max \\
    \midrule
{summary}
    \bottomrule
  \end{{tabular}}
\end{{frame}}

\begin{{frame}}{{Prediction 1: larger countries tilt toward subsidies}}
  \centering
  \includegraphics[height=5.2cm,width=\textwidth,keepaspectratio]{{figures/pred1_size_subsidy_share}}

  \raggedright\footnotesize
  $\sigma_i = s_i/(s_i+T_i)$. Rank correlation with population {rho1:.2f} ($p<{max(rho1_p, 0.001):.3f}$; N = {len(p1)}, Russia scores 0 on both).
  Standardised coefficient on log population: {s(b1, p1_)} raw (N = {n1}), {s(b1k, p1k)} with controls (N = {n1k}), {s(b1x, p1x)} with controls excl.\ US/CHN/IND (N = {n1x}).
  Controls: GDP per capita, Gini, corruption, democracy, fossil assets per capita, population density. HC1 SEs.
  Gini from the World Bank, except New Zealand (OECD IDD, disposable income; different methodology).
\end{{frame}}

\begin{{frame}}{{Prediction 2: damages, subsidies and taxes}}
  \centering
  \includegraphics[height=5.2cm,width=\textwidth,keepaspectratio]{{figures/pred2_damages_subsidy_tax}}

  \raggedright\footnotesize
  Lines: OLS on log damages. Standardised coefficient on own damages with controls (N = {n2k}): subsidies {s(bs, ps)}, taxes {s(bt, pt)}.
  Controls: GDP per capita, Gini, corruption, democracy, fossil assets per capita, population density. HC1 SEs.
  Gini from the World Bank, except New Zealand (OECD IDD, disposable income; different methodology).
\end{{frame}}

\begin{{frame}}{{Robustness: size and damage measures}}
  \centering\scriptsize
  \begin{{tabular}}{{llcccccc}}
    \toprule
    Outcome & Controls & {' & '.join(n for _, n in ROBUST_X)} \\
    \midrule
{robust}
    \bottomrule
  \end{{tabular}}

  \vspace{{0.5em}}\raggedright\footnotesize
  Standardised OLS coefficients (SD of outcome per SD of size / damages), HC1 SEs. Subsidy share uses log population (pop.\ share as a check); subsidies and taxes use pop.\ share, since damages are linear in population; $^{{*}}p<0.1$, $^{{**}}p<0.05$, $^{{***}}p<0.01$.
  Own-SCC specs (Ricke et al.\ 2018): 1 BHM short run; 2 BHM long run; 3 BHM rich/poor, SSP1; 4 BHM short run, 3\% discounting.
\end{{frame}}
"""
with open(tex_filename, 'w') as f:
    f.write(tex)

print(f"Prediction 1: rank corr {rho1:.2f} (p={rho1_p:.4f}), log-pop slope {fit1.params.iloc[1]:+.3f} (p={fit1.pvalues.iloc[1]:.3f})")
for y, m in fits2.items():
    print(f"Prediction 2, {y}: log-damages slope {m.params.iloc[1]:+.3f} (p={m.pvalues.iloc[1]:.3f})")
no_gini = df.loc[df['gini'].isna(), 'n'].str.upper().tolist()
other_missing = df.loc[df['gini'].notna() & df[KITCHEN_SINK].isna().any(axis=1), 'n'].str.upper().tolist()
print(f"Controls: {len(df)} EPS countries; {len(no_gini)} missing Gini {no_gini}; "
      f"{len(other_missing)} more missing another control {other_missing}")
print(f"Prediction 1 log-pop coef (std): raw {b1:+.2f} (p={p1_:.3f}, N={n1}), controls {b1k:+.2f} (p={p1k:.3f}, N={n1k}), "
      f"controls excl. big 3 {b1x:+.2f} (p={p1x:.3f}, N={n1x})")
print(f"Saved figures to {fig_dir}/ and frames to {tex_filename}")
