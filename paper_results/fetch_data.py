"""Download every input of run_results.py that can be fetched automatically, into input/ next to this script.

    python fetch_data.py                 # fetch every automated source not already in input/
    python fetch_data.py --force         # re-download them all, overwriting
    python fetch_data.py wb capmf        # only these sources (names below)

Two inputs are fixed snapshots shipped with the package rather than fetched: the Dolphin & Merkle carbon prices (no
longer downloadable in this version) and the OECD effective carbon rates (the current release suppresses the US).
data_inputs.md explains both and describes every other input. The two country-name mappings (iea_to_iso3.json,
dolphin_to_iso3.json) are part of the package, not downloaded.

Data change as the sources revise them, so a fresh download can move the results slightly. data_inputs.md records
when the package's copies were downloaded.
"""
import argparse
import io
import json
import time
from pathlib import Path

import pandas as pd
import requests

INPUT = Path(__file__).resolve().parent / 'input'
TIMEOUT = 300


def get(url, tries=4, **params):
    """GET with retries: the IEA API in particular returns occasional transient 500s"""
    for attempt in range(tries):
        try:
            r = requests.get(url, params=params, timeout=TIMEOUT)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if attempt == tries - 1:
                raise
            time.sleep(5 * 2 ** attempt)


###### WORLD BANK #######

# World Development Indicators, 1990-2025, one long file (n, year, indicator, value)
WB_INDICATORS = {
    'SP.POP.TOTL': 'population',
    'NY.GDP.PCAP.CD': 'GDP per capita, current US$ (controls in the cross-section; tracker denominator)',
    'NY.GDP.PCAP.KD': 'GDP per capita, constant 2015 US$ (controls in the dynamics)',
    'NY.GDP.MKTP.PP.CD': 'GDP, current PPP $ (CPL RD&D denominator)',
    'SI.POV.GINI': 'Gini index',
    'AG.LND.TOTL.K2': 'land area, sq. km',
    'SP.POP.SCIE.RD.P6': 'researchers in R&D per million people (UNESCO; R&D workforce section)',
    'SP.POP.TECH.RD.P6': 'technicians in R&D per million people (UNESCO; R&D workforce section)',
}

def fetch_wb():
    rows = []
    for code in WB_INDICATORS:
        print(f'  {code}')
        meta, data = get(f'https://api.worldbank.org/v2/country/all/indicator/{code}',
                         format='json', date='1990:2025', per_page=20000).json()
        assert meta['pages'] == 1, f'{code} has more than one page'
        rows += [{'n': d['countryiso3code'].lower(), 'year': int(d['date']), 'indicator': code, 'value': d['value']}
                 for d in data if d['value'] is not None and d['countryiso3code']]
    pd.DataFrame(rows).to_csv(INPUT / 'wb_wdi.csv', index=False)
    # the country list, to tell countries from regional and income aggregates (region 'Aggregates')
    meta, data = get('https://api.worldbank.org/v2/country', format='json', per_page=1000).json()
    assert meta['pages'] == 1
    pd.DataFrame([{'n': c['id'].lower(), 'name': c['name'], 'region': c['region']['value']} for c in data]) \
        .to_csv(INPUT / 'wb_countries.csv', index=False)


# Changing Wealth of Nations (Data360 API): oil, natural gas and coal subsoil assets (components of nonrenewable
# natural capital), aggregation total, real chained 2019 US$, 1995
def fetch_cwon():
    rows = []
    for comp in ['WB_CWON_SAOI', 'WB_CWON_SAGA', 'WB_CWON_SACO']:
        skip = 0
        while True:
            d = get('https://data360api.worldbank.org/data360/data', DATABASE_ID='WB_CWON',
                    INDICATOR='WB_CWON_NW_NCA_NREN', COMP_BREAKDOWN_1='WB_CWON_TO', COMP_BREAKDOWN_2=comp,
                    COMP_BREAKDOWN_3='WB_CWON_2019', TIME_PERIOD=1995, skip=skip).json()
            rows += d['value']
            skip += len(d['value'])
            if not d['value'] or skip >= d['count']:
                break
    c = pd.DataFrame(rows)
    c = pd.DataFrame({'n': c['REF_AREA'].str.lower(), 'asset': c['COMP_BREAKDOWN_2'],
                      'year': c['TIME_PERIOD'], 'usd_2019': pd.to_numeric(c['OBS_VALUE'])})
    c.to_csv(INPUT / 'cwon_subsoil_1995.csv', index=False)


###### OUR WORLD IN DATA (V-Dem) #######

OWID = {  # file: (OWID grapher, column)
    'vdem_corruption': ('political-corruption-index', 'corruption_vdem__estimate_best'),
    'vdem_democracy': ('electoral-democracy-index', 'electdem_vdem__estimate_best'),
}

def fetch_vdem():
    for name, (grapher, column) in OWID.items():
        print(f'  {name}')
        # OWID refuses requests' default user agent
        r = requests.get(f'https://ourworldindata.org/grapher/{grapher}.csv?v=1&csvType=full&useColumnShortNames=true',
                         headers={'User-Agent': 'Mozilla/5.0'}, timeout=TIMEOUT)
        r.raise_for_status()
        v = pd.read_csv(io.StringIO(r.text))
        v = v[v['code'].notna() & ~v['code'].str.startswith('OWID')]  # drop OWID aggregates
        v = v.rename(columns={'code': 'n', column: name}).assign(n=lambda d: d['n'].str.lower())
        v[['n', 'year', name]].to_csv(INPUT / f'{name}.csv', index=False)


###### OECD (SDMX API) #######

SDMX = 'https://sdmx.oecd.org/public/rest/data/'
CAPMF_INSTRUMENTS = ['LEV3_CARBONTAX_E', 'LEV3_CARBONTAX_I', 'LEV3_CARBONTAX_B', 'LEV3_CARBONTAX_T', 'LEV3_ETS_E',
                     'LEV3_ETS_I', 'LEV3_ETS_B', 'LEV3_ETS_T', 'LEV3_FIT', 'LEV3_AUCTION', 'LEV3_RECS', 'LEV3_FSR_E',
                     'LEV3_FSR_B', 'LEV3_FSR_T', 'LEV3_RDD']
OECD = {  # file: (dataflow, key)
    'oecd_eps.csv': ('OECD.ECO.MAD,DSD_EPS@DF_EPS,', '.A..'),
    'oecd_capmf.csv': ('OECD.ENV.EPI,DSD_CAPMF@DF_CAPMF,', '.A.POL_STRINGENCY.' + '+'.join(CAPMF_INSTRUMENTS) + '.'),
}
# The OECD effective carbon rates (oecd_necr.csv) are a snapshot, not fetched: the current release marks every US value
# missing. `python fetch_data.py necr_latest` saves the current release as oecd_necr_latest.csv for comparison
NECR = ('OECD.CTP.TPS,DSD_NECR@DF_NECRS,', '._T._T.ECRATE+NETECR..EUR_TCO2E.MEANW.Q.A')

def fetch_necr_latest():
    r = get(f'{SDMX}{NECR[0]}/{NECR[1]}', dimensionAtObservation='AllDimensions', format='csvfilewithlabels')
    (INPUT / 'oecd_necr_latest.csv').write_bytes(r.content)

def fetch_oecd():
    for name, (flow, key) in OECD.items():
        print(f'  {name}')
        r = get(f'{SDMX}{flow}/{key}', dimensionAtObservation='AllDimensions', format='csvfilewithlabels')
        (INPUT / name).write_bytes(r.content)


###### IEA #######

# Energy Technology RD&D Budgets, from the API behind the IEA data explorer (the zipped database needs a login):
#   iea_rdd_public.csv  budget by country, year and level-1 technology group, million USD (y-1 prices and PPP)
#   iea_rdd_gdp.csv     total budget per thousand units of GDP (the IEA's ratio, used to back out its GDP)
def fetch_iea_rdd():
    api = 'https://api.iea.org/rdd'
    technologies = [t['codeTech'] for t in get(f'{api}/technologies').json() if t['level'] <= 1]
    years = get(f'{api}/list/TIME').json()
    countries = [c for g in get(f'{api}/list/COUNTRY').json() if g['label'] == 'Countries' for c in g['options']]
    gdp = [row for y in years for row in get(f'{api}/sum', TIME=y, type='gdp').json()]
    # the country list omits some countries that do report (e.g. Latvia), so add any found in the totals
    countries = sorted(set(countries) | {row['COUNTRY'] for row in gdp})
    budget = []
    for c in countries:
        print(f'  {c}')
        budget += get(api, COUNTRY=c, PRODUCT='Public RD&D in million USD (y-1 prices and PPP)',
                      TECHNOLOGY=','.join(technologies), isRegion='false').json()
    budget = pd.DataFrame(budget).rename(columns=str.lower).rename(columns={'time': 'year'})
    budget[['country', 'year', 'technology_code', 'technology_name', 'value']].to_csv(
        INPUT / 'iea_rdd_public.csv', index=False)
    pd.DataFrame(gdp).rename(columns={'COUNTRY': 'country', 'TIME': 'year', 'VALUE': 'rdd_per_thousand_gdp'}).to_csv(
        INPUT / 'iea_rdd_gdp.csv', index=False)


# Government Energy Spending Tracker: the raw file behind the (archived) policy database, snapshot of 26 Sept 2024
def fetch_iea_tracker():
    r = get('https://iea.blob.core.windows.net/scripts/tsr-tracker/data/policies.json')
    json.loads(r.content)  # check it parses
    (INPUT / 'iea_spending_tracker.json').write_bytes(r.content)


###### CLIMATE POLICY LAB #######

# Global Public Energy RD&D Expenditures Database (Spring 2026 release). The file name changes with each release:
# see data_inputs.md
CPL_URL = 'https://www.climatepolicylab.org/s/260602_CPL_RDdb_Spring2026_DownloadSheet.xlsx'

def fetch_cpl():
    r = get(CPL_URL)
    (INPUT / 'cpl_rdd.xlsx').write_bytes(r.content)


###### RUN #######

SOURCES = {  # name: (function, files written)
    'wb': (fetch_wb, ['wb_wdi.csv', 'wb_countries.csv']),
    'cwon': (fetch_cwon, ['cwon_subsoil_1995.csv']),
    'vdem': (fetch_vdem, ['vdem_corruption.csv', 'vdem_democracy.csv']),
    'oecd': (fetch_oecd, list(OECD)),
    'iea_rdd': (fetch_iea_rdd, ['iea_rdd_public.csv', 'iea_rdd_gdp.csv']),
    'iea_tracker': (fetch_iea_tracker, ['iea_spending_tracker.json']),
    'cpl': (fetch_cpl, ['cpl_rdd.xlsx']),
}
OPTIONAL = {'necr_latest': (fetch_necr_latest, ['oecd_necr_latest.csv'])}  # only when named
SNAPSHOTS = ['dolphin_ecp_co2.csv', 'oecd_necr.csv']  # shipped with the package, see data_inputs.md

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sources', nargs='*', help=f'sources to fetch: {", ".join(SOURCES)} (default: all); '
                                                    f'also {", ".join(OPTIONAL)} (only when named)')
    parser.add_argument('--force', action='store_true', help='re-download files that already exist')
    args = parser.parse_args()
    ALL = SOURCES | OPTIONAL
    unknown = set(args.sources) - set(ALL)
    if unknown:
        parser.error(f'unknown source(s): {", ".join(sorted(unknown))}; choose from {", ".join(ALL)}')
    INPUT.mkdir(exist_ok=True)
    for name in args.sources or SOURCES:
        fn, files = ALL[name]
        if not args.force and all((INPUT / f).exists() for f in files):
            print(f'{name}: already in input/, skipped (--force to re-download)')
            continue
        print(f'{name}: fetching')
        fn()
        print(f'{name}: saved {", ".join(files)}')
    missing = [f for f in SNAPSHOTS if not (INPUT / f).exists()]
    if missing:
        print(f'\nMissing snapshot(s), shipped with the package (see data_inputs.md): {", ".join(missing)}')
