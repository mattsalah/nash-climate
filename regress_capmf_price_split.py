import os
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import t as tdist

# Robustness for the EPS price / non-price split against population, using the OECD Climate Actions and Policies
# Measurement Framework (CAPMF; 0-10 scores). CAPMF has more countries (131 areas against the EPS's 40), more
# instruments (by sector) and runs to 2025, but every US and Brazil value is suppressed, and its R&D score covers
# only 31 countries. Each EPS half (generate_eps_stringency.py) is rebuilt from CAPMF instruments:
#
#   price            explicit carbon prices, as eps_carbon_price (mean of the CO2 tax and CO2 trading scores):
#                    mean of carbon tax and ETS, each averaged over electricity, industry, buildings and transport
#   price_broad      price plus fossil fuel excise taxes, equal thirds. Excise taxes are scored for only some
#                    sectors in some countries (82-95 of 131 per sector), so they are averaged over the sectors scored
#   nonprice         as eps_nonprice, with the EPS weights: 1/2 renewable energy certificates (EPS: renewable
#                    trading schemes), 1/4 RD&D, 1/4 renewable electricity support = max(feed-in tariff, auction)
#                    (EPS: solar and wind support; FITs were mostly replaced by auctions by 2020). Needs RD&D, so
#                    31 countries
#   deploy           nonprice without RD&D, as the EPS deploy measure of regress_population_hump.py:
#                    1/2 certificates, 1/2 max(FIT, auction). All countries
#   nonprice_broad   deploy plus financial support for renewables (electricity, buildings, transport), equal
#                    weights over certificates, max(FIT, auction) and the three financial support scores
#   price_entry      1[price > 0], a linear probability model of whether a country prices carbon at all
# EPS counterparts: eps_carbon_price, eps_nonprice, eps_deploy (2020)
#
# Each is regressed on log population (2020), without controls and with the slides' six controls (GDP per capita,
# Gini, V-Dem corruption and democracy, 1995 fossil assets per person, population density; standardised), OLS with
# HC1 SEs, linear (standardised coefficient) and quadratic (Lind & Mehlum 2010 test for an inverted U, as in
# regress_population_hump.py)
#
# Samples
#   eps            the 40 EPS countries (CAPMF measures: the 38 without the US and Brazil, 30 for nonprice)
#   matched_<capmf> the EPS measure on the countries its CAPMF counterpart covers, so EPS and CAPMF can be
#                  compared on the same countries (CAPMF's own eps-sample rows already are those countries)
#   capmf_all      every CAPMF country with population (the EU aggregate dropped)
#   _positive      price and price_broad among countries with a positive score only (how much, given any)
#   _imputed       2020 only: the US and Brazil added back with CAPMF scores imputed from their EPS scores.
#                  Prices are a hurdle: every country with an EPS carbon price of 0 also has a CAPMF price of 0
#                  (6 of 6), so Brazil gets 0; positive EPS prices are mapped by OLS on the countries with both
#                  positive. CAPMF counts sub-national and pilot schemes (China's pilots, Tokyo, Canada's
#                  provinces), so the US's RGGI and California should score. Other measures (price_broad
#                  too: excise taxes are positive without a carbon price) by OLS of the CAPMF
#                  measure on its EPS counterpart; all clipped to 0-10. The non-price maps are weak (R2 0.3-0.6;
#                  the EPS misses auctions, which Brazil uses heavily), so also
#   _bound_low/_high  2020 only: the US and Brazil both at the lowest / highest score observed for the measure
#                  (Brazil's carbon price stays at 0)
#   each also without the US, China and India (_no_big3)
# Years: CAPMF 2020 (to match the EPS) and 2023 (the most recent year before the provisional ones)
#
# Run from the repo root after generate_eps_stringency.py and regress_kitchen_sink.py, with
# input/capmf/capmf_instruments.csv downloaded (README):
#   poetry run python regress_capmf_price_split.py
# Writes output/data/capmf_price_split.csv (country-year measures), output/regressions/capmf_price_split.csv
# (regressions), output/regressions/capmf_eps_correlations.csv (EPS vs CAPMF on common countries) and
# output/regressions/capmf_us_bra_imputed.csv (imputed US and Brazil scores, with the fit of each map)

data_filename = 'output/data/capmf_price_split.csv'
results_filename = 'output/regressions/capmf_price_split.csv'
corr_filename = 'output/regressions/capmf_eps_correlations.csv'
imputed_filename = 'output/regressions/capmf_us_bra_imputed.csv'

YEARS = [2020, 2023]
SECTORS = ['E', 'I', 'B', 'T']
RAW_CONTROLS = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_1995', 'land_area', 'gdppc']
KITCHEN_SINK = ['vdem_corruption', 'vdem_democracy', 'gini', 'ff_assets_pc', 'pop_density', 'gdppc']
CONTROLS = {'none': [], 'kitchen_sink': KITCHEN_SINK}
BIG3 = ['usa', 'chn', 'ind']
PAIRS = {'price': 'eps_carbon_price', 'price_broad': 'eps_carbon_price', 'nonprice': 'eps_nonprice',
         'deploy': 'eps_deploy', 'nonprice_broad': 'eps_nonprice'}
KIND = {'price': 'price', 'price_broad': 'price', 'nonprice': 'nonprice', 'deploy': 'nonprice',
        'nonprice_broad': 'nonprice', 'eps_carbon_price': 'price', 'eps_nonprice': 'nonprice',
        'eps_deploy': 'nonprice', 'price_entry': 'price'}
PRICES = ['price', 'price_broad']
IMPUTE = ['usa', 'bra']

standardise = lambda x: (x - x.mean()) / x.std()

###### DATA #######

raw = pd.read_csv('input/capmf/capmf_instruments.csv')
raw = raw[raw['TIME_PERIOD'].isin(YEARS) & (raw['REF_AREA'] != 'EU27_2020')]
raw['n'] = raw['REF_AREA'].str.lower()
inst = raw.pivot_table(index=['n', 'TIME_PERIOD'], columns='CLIM_ACT_POL', values='OBS_VALUE')
inst.index.names = ['n', 'year']
inst = inst[inst.notna().any(axis=1)]  # the US and Brazil are all suppressed
assert not {'usa', 'bra'} & set(inst.index.get_level_values('n')), 'CAPMF now publishes the US or Brazil'

sector_mean = lambda prefix, skipna=False: inst[[f'LEV3_{prefix}_{s}' for s in SECTORS]].mean(axis=1, skipna=skipna)
cap = pd.DataFrame(index=inst.index)
tax, ets, excise = sector_mean('CARBONTAX'), sector_mean('ETS'), sector_mean('EXCISETAX', skipna=True)
support = inst[['LEV3_FIT', 'LEV3_AUCTION']].max(axis=1, skipna=False)
fsr = inst[['LEV3_FSR_E', 'LEV3_FSR_B', 'LEV3_FSR_T']]
cap['price'] = (tax + ets) / 2
cap['price_broad'] = (tax + ets + excise) / 3
cap['nonprice'] = inst['LEV3_RECS'] / 2 + inst['LEV3_RDD'] / 4 + support / 4
cap['deploy'] = (inst['LEV3_RECS'] + support) / 2
cap['nonprice_broad'] = pd.concat([inst['LEV3_RECS'], support, fsr], axis=1).mean(axis=1, skipna=False)
cap['price_entry'] = (cap['price'] > 0).astype(float).where(cap['price'].notna())
cap = cap.reset_index()

eps = pd.read_csv('output/data/eps_stringency_2020.csv')
eps['eps_deploy'] = (eps['TRADESCH_RENEW'] + (eps['FIT_SOLAR'] + eps['FIT_WIND']) / 2) / 2
eps = eps[['n', 'eps_carbon_price', 'eps_nonprice', 'eps_deploy']]
assert len(eps) == 40

base = pd.read_csv('output/data/mitigation_cscc_v_cntfc_2020.csv')[['n', 'pop']].dropna()
controls = pd.read_csv('output/data/kitchen_sink_inputs.csv')[['n'] + RAW_CONTROLS]

def prep(df):
    df = df.merge(base, on='n', how='inner').merge(controls, on='n', how='left')
    df['log_pop'] = np.log(df['pop'])
    df['ff_assets_pc'] = df['ff_assets_1995'] * 1e12 / df['pop']  # US$ per person
    df['pop_density'] = df['pop'] / (df['land_area'] * 1e6)  # people per sq. km
    return df

###### REGRESSIONS #######

def design(d, cols, quadratic):
    X = d[['log_pop'] + cols].copy()
    if cols:
        X[cols] = standardise(X[cols])
    if quadratic:
        X.insert(1, 'log_pop2', d['log_pop'] ** 2)
    return sm.add_constant(X)

def fit(d, y, cols):
    d = d[['n', 'pop', 'log_pop', y] + cols].dropna()
    lin = sm.OLS(d[y], design(d, cols, False)).fit(cov_type='HC1')
    quad = sm.OLS(d[y], design(d, cols, True)).fit(cov_type='HC1')
    b1, b2 = quad.params['log_pop'], quad.params['log_pop2']
    V = quad.cov_params().loc[['log_pop', 'log_pop2'], ['log_pop', 'log_pop2']].values
    t_at = lambda x0: (b1 + 2 * b2 * x0) / np.sqrt(np.array([1, 2 * x0]) @ V @ np.array([1, 2 * x0]))
    t_min, t_max = t_at(d['log_pop'].min()), t_at(d['log_pop'].max())
    peak = np.exp(-b1 / (2 * b2)) / 1e6 if b2 < 0 else np.nan
    in_range = d['pop'].min() / 1e6 < peak < d['pop'].max() / 1e6
    scale = d['log_pop'].std() / d[y].std()
    return dict(n_obs=int(lin.nobs), std_coef=lin.params['log_pop'] * scale, std_se=lin.bse['log_pop'] * scale,
                p=lin.pvalues['log_pop'], b_logpop2=b2, p_logpop2=quad.pvalues['log_pop2'],
                p_inverted_u=max(tdist.sf(t_min, quad.df_resid), tdist.cdf(t_max, quad.df_resid)),
                peak_pop_m=peak if in_range else np.nan, countries=' '.join(sorted(d['n'])))

rows = []
def run(source, measure, year, sample, df):
    for drop_big3 in [False, True]:
        d = df[~df['n'].isin(BIG3)] if drop_big3 else df
        for controls_name, cols in CONTROLS.items():
            rows.append(dict(source=source, measure=measure, kind=KIND[measure], year=year,
                             sample=sample + ('_no_big3' if drop_big3 else ''), controls=controls_name,
                             **fit(d, measure, cols)))

eps_p = prep(eps)
for measure in ['eps_carbon_price', 'eps_nonprice', 'eps_deploy']:
    run('eps', measure, 2020, 'eps', eps_p)
###### US AND BRAZIL, IMPUTED FROM THE EPS (2020) #######

c20 = eps.merge(cap[cap['year'] == 2020], on='n', how='left')
imp_rows = []
for measure, eps_measure in PAIRS.items():
    d = c20.dropna(subset=[measure, eps_measure])
    if measure == 'price':  # hurdle: EPS zero -> CAPMF zero; positives mapped among positives
        assert (d.loc[d[eps_measure] == 0, measure] == 0).all(), f'an EPS-zero country has a positive CAPMF {measure}'
        d = d[(d[eps_measure] > 0) & (d[measure] > 0)]
    X = sm.add_constant(d[eps_measure])
    r = sm.OLS(d[measure], X).fit()
    loo = [d[measure].iloc[i] - sm.OLS(d[measure].drop(d.index[i]), X.drop(d.index[i])).fit()
           .predict(X.iloc[[i]]).iloc[0] for i in range(len(d))]
    for n in IMPUTE:
        x = c20.loc[c20['n'] == n, eps_measure].iloc[0]
        pred = 0.0 if measure == 'price' and x == 0 else float(np.clip(r.params['const'] + r.params[eps_measure] * x, 0, 10))
        lo, hi = cap.loc[cap['year'] == 2020, measure].min(), cap.loc[cap['year'] == 2020, measure].max()
        if measure == 'price' and x == 0:  # the hurdle pins Brazil's carbon price at 0 in the bounds too
            lo = hi = 0.0
        imp_rows.append(dict(n=n, measure=measure, eps_measure=eps_measure, eps_value=x, imputed=pred,
                             fit_n=len(d), fit_r2=r.rsquared, loo_rmse=np.sqrt(np.mean(np.square(loo))),
                             measure_sd=d[measure].std(), low=lo, high=hi))
imputed = pd.DataFrame(imp_rows)

def with_us_bra(df, how):
    df = df.copy()
    for _, r in imputed.iterrows():
        df.loc[df['n'] == r['n'], r['measure']] = r[how]
    df['price_entry'] = (df['price'] > 0).astype(float).where(df['price'].notna())
    return df

###### RUNS #######

for year in YEARS:
    c = cap[cap['year'] == year].drop(columns='year')
    variants = {'': c}
    if year == 2020:  # the US and Brazil are in the EPS file; add them to the all-CAPMF sample too
        add = pd.DataFrame({'n': IMPUTE})
        c_us_bra = pd.concat([c, add], ignore_index=True)
        variants.update({'_imputed': with_us_bra(c_us_bra, 'imputed'), '_bound_low': with_us_bra(c_us_bra, 'low'),
                         '_bound_high': with_us_bra(c_us_bra, 'high')})
    for suffix, cv in variants.items():
        both = prep(eps.merge(cv, on='n', how='left'))
        allc = prep(cv)
        for measure, eps_measure in list(PAIRS.items()) + [('price_entry', None)]:
            run('capmf', measure, year, 'eps' + suffix, both)
            run('capmf', measure, year, 'capmf_all' + suffix, allc)
            if measure in PRICES:
                run('capmf', measure, year, 'eps' + suffix + '_positive', both[both[measure] > 0])
                run('capmf', measure, year, 'capmf_all' + suffix + '_positive', allc[allc[measure] > 0])
            if year == 2020 and suffix == '' and eps_measure:
                run('eps', eps_measure, 2020, f'matched_{measure}', both.dropna(subset=[measure, eps_measure]))
out = pd.DataFrame(rows)

# EPS vs CAPMF (2020) on the countries with both
both = eps.merge(cap[cap['year'] == 2020], on='n')
corr = pd.DataFrame([dict(capmf=m, eps=e, n=int(both[[m, e]].dropna().shape[0]),
                          pearson=both[m].corr(both[e]), spearman=both[m].corr(both[e], method='spearman'))
                     for m, e in PAIRS.items()])

###### OUTPUT #######

os.makedirs(os.path.dirname(data_filename), exist_ok=True)
cap.to_csv(data_filename, index=False)
out.to_csv(results_filename, index=False)
corr.to_csv(corr_filename, index=False)
imputed.to_csv(imputed_filename, index=False)

pd.set_option('display.width', 250)
print('EPS vs CAPMF, 2020, common countries')
print(corr.round(2).to_string(index=False))
print('\nUS and Brazil, imputed from the EPS (2020)')
print(imputed.round(2).to_string(index=False))
print('\nCountries per measure (CAPMF):')
print(cap.groupby('year')[list(PAIRS)].count().to_string())
cols = ['source', 'measure', 'year', 'sample', 'controls', 'n_obs', 'std_coef', 'p', 'p_inverted_u', 'peak_pop_m']
print(out[cols].round(3).to_string(index=False))
print(f'\nWrote {data_filename}, {results_filename}, {corr_filename}, {imputed_filename}')
