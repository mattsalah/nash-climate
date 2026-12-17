import numpy as np
import pandas as pd

# How much of a country's own solar and wind installations is supplied domestically, 2015-2020?
# Export RCA (regress_green_rca.py) misses industries that sell at home (e.g. US wind). The concept
# is the domestic share of apparent consumption, (production - exports) / consumption. Production
# isn't observed, so consumption is valued from the demand side:
#   consumption_i = new capacity_i (MW, IRENA via fetch_capacity.py) x p
#   p             = imports per MW installed of the "pure importers": countries with exports under
#                   10% of imports and enough new capacity for a stable ratio (median over them).
#                   They buy essentially everything abroad, so their import bill per MW prices a
#                   fully imported MW
#   foreign share = imports_i / consumption_i (gross; an upper bound, since re-exports through hubs
#                   like the Netherlands count as use) or (imports_i - exports_i) / consumption_i (net;
#                   a lower bound, since producers that both import and export look self-sufficient)
#                   capped to [0, 1]; domestic share = 1 - foreign share
# Imports and exports from BACI (fetch_baci.py): solar HS 854140 (cells and modules, also LEDs),
# wind HS 850231 (complete wind generating sets only, so imported nacelles, blades and towers
# shipped as parts are missed and wind domestic shares are overstated)
#
# Run after fetch_baci.py and fetch_capacity.py

output_filename = 'output/data/local_supply_2015_2020.csv'
YEARS = range(2015, 2021)
MIN_ADDITIONS_MW = {'solar': 1000, 'wind': 500}  # for the pure-importer benchmark
MIN_SHARE_MW = 100  # below this, no share is computed

###### DATA #######

trade = pd.read_csv('input/baci/baci_green_exports.csv')
trade = trade[trade['year'].isin(YEARS)].groupby('n')[['solar', 'wind', 'solar_imports', 'wind_imports']].sum()

capacity = {}
for k in ['solar', 'wind']:
    c = pd.read_csv(f'input/capacity/{k}_capacity.csv').dropna(subset=['code'])
    c = c[c['code'].str.len() == 3]  # drop OWID aggregates
    c['n'] = c['code'].str.lower()
    c = c.pivot_table(index='n', columns='year', values=f'{k}__total_gw')
    capacity[k] = 1000 * (c[YEARS[-1]] - c[YEARS[0] - 1].fillna(0))  # MW added 2015-2020

###### MEASURE #######

out = pd.DataFrame(index=trade.index)
benchmarks = {}
for k in ['solar', 'wind']:
    d = pd.DataFrame({'imports': trade[f'{k}_imports'], 'exports': trade[k], 'additions_mw': capacity[k]}).dropna()
    d['imports_per_mw'] = d['imports'] / d['additions_mw'].where(d['additions_mw'] > 0)
    importers = d[(d['exports'] < 0.1 * d['imports']) & (d['additions_mw'] >= MIN_ADDITIONS_MW[k])]
    p = importers['imports_per_mw'].median()
    benchmarks[k] = (p, importers.sort_values('additions_mw', ascending=False))
    # shares are meaningless for countries that barely installed anything (or retired capacity)
    consumption = d['additions_mw'].where(d['additions_mw'] >= MIN_SHARE_MW) * p
    out[f'{k}_additions_mw'] = d['additions_mw']
    out[f'{k}_imports'] = d['imports']
    out[f'{k}_exports'] = d['exports']
    out[f'{k}_foreign_gross'] = (d['imports'] / consumption).clip(0, 1)
    out[f'{k}_foreign_net'] = ((d['imports'] - d['exports']) / consumption).clip(0, 1)
    out[f'{k}_domestic_low'] = 1 - out[f'{k}_foreign_gross']
    out[f'{k}_domestic_high'] = 1 - out[f'{k}_foreign_net']
    out[f'{k}_domestic_mid'] = (out[f'{k}_domestic_low'] + out[f'{k}_domestic_high']) / 2

###### SAVE ################

out = out.reset_index()
out.to_csv(output_filename, index=False)
for k, (p, importers) in benchmarks.items():
    print(f"{k}: fully imported MW costs ${p:,.0f}k in BACI imports (median of {len(importers)} pure importers: "
          + ', '.join(importers['additions_mw'].index[:12]) + ')')
eps = pd.read_csv('output/data/eps_stringency_2020.csv')[['n']]
show = eps.merge(out, on='n', how='left')
cols = ['n'] + [f'{k}_{c}' for k in ['solar', 'wind'] for c in ['additions_mw', 'domestic_low', 'domestic_high']]
pd.set_option('display.width', 200)
print("\nEPS countries, domestic share of 2015-2020 installations (low = gross imports, high = net imports)")
print(show[cols].sort_values('solar_additions_mw', ascending=False).round(2).to_string(index=False))
print(f"\nSaved to {output_filename}")
