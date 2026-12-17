import json
import numpy as np
import pandas as pd
import statsmodels.api as sm

# Does prediction 1 of the subsidy / tax slides (larger countries tilt toward subsidies) hold
# separately for deployment support (feed-in, renewable trading schemes) and for low-carbon R&D
# (true innovation)? The effect should be stronger for R&D. Same setup as
# slides_subsidy_tax/make_slides.py:
#   T_i  = eps_carbon_price (CO2 tax and CO2 trading, 0-6)
#   s_i  = one of the pieces of eps_nonprice below (0-6)
#   size = log population, 2020
# Controls are the slides' kitchen sink, with fossil assets and land area per person so they don't
# scale with size. Standardised OLS coefficients, HC1 SEs. Two parts:
#   1. EPS instruments, 2020 and 2015-2020 means (all 40 EPS countries)
#   2. IEA low-carbon public energy RD&D (total minus fossil fuels) as % of GDP, a continuous
#      spending measure in place of the 0-6 RD_SUB score. It isn't on the 0-6 scale, so the share
#      s/(s+T) is replaced by a tilt z(RD&D) - z(T), z-scored within the RD&D sample
#
# Run after generate_eps_stringency.py and regress_kitchen_sink.py

output_filename = 'output/regressions/subsidy_tax_split.csv'

RAW_CONTROLS = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_1995', 'land_area', 'gdppc']
KITCHEN_SINK = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density', 'gdppc']
CONTROLS = {'none': [], 'kitchen_sink': KITCHEN_SINK}
SAMPLES = {'full': [], 'no_us_chn_ind': ['usa', 'chn', 'ind']}
PERIODS = {'2020': ('output/data/eps_stringency_2020.csv', [2020]),
           '2015_2020': ('output/data/eps_stringency_2015_2020_mean.csv', range(2015, 2021))}

###### DATA #######

base = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')[['n', 'pop']]
controls = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n'] + RAW_CONTROLS]

# IEA low-carbon RD&D as % of GDP, pooled over a period (sum of budgets / sum of GDP). GDP is backed
# out of the IEA's own RD&D per thousand GDP ratio, as in generate_green_spending.py
iea_to_iso3 = json.load(open('input/iea_to_iso3.json'))
rdd = pd.read_csv('input/iea_rdd/iea_rdd_public.csv')
rdd = rdd[rdd['technology_code'].isin(['TOTAL', 'B'])].pivot_table(
    index=['country', 'year'], columns='technology_code', values='value').reset_index()
rdd = rdd[rdd['TOTAL'] > 0].merge(pd.read_csv('input/iea_rdd/iea_rdd_gdp.csv'), on=['country', 'year'])
rdd = rdd[rdd['rdd_per_thousand_gdp'] > 0]
rdd['gdp'] = rdd['TOTAL'] / (rdd['rdd_per_thousand_gdp'] / 1000)
rdd['low_carbon'] = rdd['TOTAL'] - rdd['B'].fillna(0)
rdd['n'] = rdd['country'].map(iea_to_iso3)

def rdd_pct_gdp(years):
    s = rdd[rdd['year'].isin(years)].groupby('n')[['low_carbon', 'gdp']].sum()
    return (100 * s['low_carbon'] / s['gdp']).rename('rdd_pct_gdp')

###### REGRESSIONS #######

standardise = lambda x: (x - x.mean()) / x.std()

def outcomes(df):
    T = df['eps_carbon_price']
    pieces = {
        'nonprice': df['eps_nonprice'],
        'rd': df['RD_SUB'],
        'fit': (df['FIT_SOLAR'] + df['FIT_WIND']) / 2,
        # feed-in plus renewable trading schemes, with eps_nonprice's relative weights
        'deploy': (df['TRADESCH_RENEW'] + (df['FIT_SOLAR'] + df['FIT_WIND']) / 2) / 2,
    }
    out = {'carbon_price': T}
    for name, s in pieces.items():
        out[f'{name}_level'] = s
        # undefined (0/0) where a country scores 0 on both, so those countries drop
        out[f'{name}_share'] = s / (s + T)
    has = df['rdd_pct_gdp'].notna()
    tilt = lambda a: (standardise(a[has]) - standardise(T[has])).reindex(df.index)
    out['rdd_level'] = df['rdd_pct_gdp']
    out['log_rdd_level'] = np.log(df['rdd_pct_gdp'])
    out['rdd_tilt'] = tilt(df['rdd_pct_gdp'])
    out['log_rdd_tilt'] = tilt(np.log(df['rdd_pct_gdp']))
    # the EPS measures on the RD&D sample, to separate the measure from the sample
    for k in ['nonprice_share', 'rd_share', 'rd_level', 'carbon_price']:
        out[f'{k}_rdd_sample'] = out[k].where(has)
    return out

rows = []
for period, (eps_file, years) in PERIODS.items():
    df = (pd.read_csv(eps_file).merge(base, on='n', how='left').merge(controls, on='n', how='left')
          .merge(rdd_pct_gdp(years), on='n', how='left'))
    df['log_pop'] = np.log(df['pop'])
    df['ff_assets_pc'] = df['ff_assets_1995'] * 1e12 / df['pop']
    df['pop_density'] = df['pop'] / (df['land_area'] * 1e6)
    for outcome, y in outcomes(df).items():
        for controls_name, control_cols in CONTROLS.items():
            for sample, excluded in SAMPLES.items():
                d = df.assign(y=y)[~df['n'].isin(excluded)][['y', 'log_pop'] + control_cols].dropna()
                m = sm.OLS(standardise(d['y']), sm.add_constant(standardise(d[['log_pop'] + control_cols]))).fit(cov_type='HC1')
                rows.append({'period': period, 'outcome': outcome, 'controls': controls_name, 'sample': sample,
                             'coef': m.params['log_pop'], 'se': m.bse['log_pop'], 'pval': m.pvalues['log_pop'],
                             'n_obs': int(m.nobs)})

###### SAVE ################

out = pd.DataFrame(rows)
out.to_csv(output_filename, index=False)
star = lambda p: '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
out['cell'] = out.apply(lambda r: f"{r['coef']:+.2f}{star(r['pval'])} ({r['n_obs']})", axis=1)
pd.set_option('display.width', 250)
for period in PERIODS:
    print(f"\nStandardised coefficient on log population, {period} (N in brackets)")
    print(out[out['period'] == period].pivot_table(index='outcome', columns=['controls', 'sample'], values='cell',
                                                    aggfunc='first', sort=False).to_string())
print(f"\nSaved to {output_filename}")
