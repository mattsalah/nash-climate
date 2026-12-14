import numpy as np
import pandas as pd
import statsmodels.api as sm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Do subsidies rise with population? The companion to plot_carbon_price_population.py for the levels frame of the
# subsidy / tax deck: the OECD EPS non-price score (renewable trading schemes, low-carbon R&D, solar and wind
# support; 0-6, 2020) of the 40 EPS countries against population, net of the same six controls as the carbon
# price figure, with a linear fit in log population (OLS, HC1 SEs) at the sample-mean controls
#   population World Bank, 2020 (as in the rest of the subsidy results)
#   controls   GDP per capita, V-Dem corruption and electoral democracy, Gini, 1995 fossil assets per person,
#              population density; dated 2020 to match the score (output/data/kitchen_sink_inputs.csv, as in
#              regress_subsidy_tax_split.py and slides_subsidy_tax/make_slides.py); standardised
# Run from the repo root after generate_eps_stringency.py and regress_kitchen_sink.py:
#   poetry run python plot_subsidy_population.py
# Writes slides_subsidy_tax/figures/subsidy_gradient.{pdf,png}

FIG = 'slides_subsidy_tax/figures/subsidy_gradient'
CONTROLS = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density', 'gdppc']

eps = pd.read_csv('output/data/eps_stringency_2020.csv')[['n', 'eps_nonprice']]
pop = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')[['n', 'pop']]
ks = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n', 'vdem_corruption', 'vdem_democracy', 'gini',
                                                          'ff_assets_1995', 'land_area', 'gdppc']]
d = eps.merge(pop, on='n', how='left').merge(ks, on='n', how='left')
d['ff_assets_pc'] = d['ff_assets_1995'] * 1e12 / d['pop']  # US$ per person
d['pop_density'] = d['pop'] / (d['land_area'] * 1e6)  # people per sq. km
d['log_pop'] = np.log(d['pop'])
d = d.dropna(subset=['eps_nonprice', 'log_pop'] + CONTROLS)
assert len(d) == 40, len(d)

standardise = lambda x: (x - x.mean()) / x.std()
Z = np.column_stack([standardise(d[c]) for c in CONTROLS])
r = sm.OLS(d['eps_nonprice'].values, sm.add_constant(np.column_stack([d['log_pop'], Z]))).fit(cov_type='HC1')
# the slides' standardised coefficient (SDs of score per SD of log population)
r_std = sm.OLS(standardise(d['eps_nonprice']).values,
               sm.add_constant(np.column_stack([standardise(d['log_pop']), Z]))).fit(cov_type='HC1')
print(f"N = {len(d)}; slope {r.params[1]:.3f} points per log point (p = {r.pvalues[1]:.4f}); "
      f"standardised {r_std.params[1]:+.2f} (p = {r_std.pvalues[1]:.4f})")

###### FIGURE #######
# same size and style as the carbon price figure, so the two sit side by side; blue = subsidies

SUBSIDY, INK, INK_2, GRID = '#2a78d6', '#0b0b0b', '#52514e', '#e4e3df'
plt.rcParams.update({
    'font.family': 'sans-serif', 'font.size': 9, 'axes.edgecolor': INK_2, 'axes.labelcolor': INK,
    'xtick.color': INK_2, 'ytick.color': INK_2, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6, 'axes.axisbelow': True, 'pdf.fonttype': 42,
})
fig, ax = plt.subplots(figsize=(2.9, 2.55))
xs = np.linspace(d['log_pop'].min(), d['log_pop'].max(), 200)
pr = r.get_prediction(np.column_stack([np.ones_like(xs), xs] + [np.zeros_like(xs)] * len(CONTROLS))
                      ).summary_frame(alpha=0.05)
y_plot = d['eps_nonprice'].values - Z @ r.params[2:]
ax.fill_between(np.exp(xs) / 1e6, pr['mean_ci_lower'], pr['mean_ci_upper'], color=INK_2, alpha=0.12, lw=0)
ax.plot(np.exp(xs) / 1e6, pr['mean'], color=INK, lw=1.4, zorder=2)
ax.scatter(d['pop'] / 1e6, y_plot, s=16, color=SUBSIDY, edgecolor='white', lw=0.5, zorder=4)
d = d.assign(y_plot=y_plot)
LABELS = {'usa': (0, 7, 'center'), 'chn': (0, 7, 'center'), 'ind': (0, -7, 'center'), 'isl': (0, 7, 'center'),
          'lux': (0, 7, 'center')}
for n, (dx, dy, ha) in LABELS.items():
    c = d[d['n'] == n].iloc[0]
    ax.annotate(n.upper(), (c['pop'] / 1e6, c['y_plot']), xytext=(dx, dy), textcoords='offset points',
                fontsize=6.5, color=INK, ha=ha, va='center')
ax.set_xscale('log')
ticks = [t for t in [0.1, 1, 10, 100, 1000] if d['pop'].min() / 1e6 / 3 < t]
ax.set_xticks(ticks)
ax.set_xticklabels([f'{t:g}' for t in ticks])
lo, hi = min(y_plot.min(), pr['mean'].min()), max(y_plot.max(), pr['mean'].max())
ax.set_ylim(lo - 0.1 * (hi - lo), hi + 0.1 * (hi - lo))
ax.set_xlabel('Population 2020 (millions, log scale)', fontsize=8)
ax.set_ylabel('Non-price policy score 2020,\nnet of controls (EPS, 0–6)', fontsize=8)
ax.tick_params(labelsize=7)
for ext, kw in [('pdf', {}), ('png', {'dpi': 200})]:
    fig.savefig(f'{FIG}.{ext}', bbox_inches='tight', **kw)
