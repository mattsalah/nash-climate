import io
import os
import requests
import pandas as pd

# Downloads what the carbon intensity of exports needs (regress_pred1_trade.py):
#   OECD Greenhouse Gas Footprints 2025 edition, emissions embodied in bilateral trade
#   (OECD.STI.PIE DSD_ICIO_GHG_TRADE_2025): GHG emissions (t CO2e, production-based, from the
#   OECD ICIO tables) embodied in each country's gross exports of all products (TTL) to the world
#   (W), all activities (_T), 1995-2022, 76 countries + rest of world
#   World Bank NE.EXP.GNFS.CD: exports of goods and services, current US$

output_dir = 'input/export_carbon'
OECD_URL = ('https://sdmx.oecd.org/public/rest/data/OECD.STI.PIE,DSD_ICIO_GHG_TRADE_2025@DF_ICIO_GHG_TRADE_2025,'
            '/A.TRADE_GHG..W._T.TTL.T_CO2E?startPeriod=1995&dimensionAtObservation=AllDimensions&format=csvfilewithlabels')

###### FETCH #######

print("Fetching OECD emissions embodied in exports")
r = requests.get(OECD_URL, timeout=600)
r.raise_for_status()
oecd = pd.read_csv(io.StringIO(r.text))
oecd = oecd[oecd['UNIT_MULT'].notna()]
oecd = pd.DataFrame({'n': oecd['EXPORTER'].str.lower(), 'year': oecd['TIME_PERIOD'],
                     'export_ghg_t': oecd['OBS_VALUE'] * 10.0 ** oecd['UNIT_MULT']})

print("Fetching World Bank exports")
r = requests.get('https://api.worldbank.org/v2/country/all/indicator/NE.EXP.GNFS.CD',
                 params={'format': 'json', 'date': '1995:2024', 'per_page': 20000}, timeout=300)
r.raise_for_status()
meta, data = r.json()
assert meta['pages'] == 1
wb = pd.DataFrame([{'n': d['countryiso3code'].lower(), 'year': int(d['date']), 'exports_usd': d['value']}
                   for d in data if d['value'] is not None and d['countryiso3code']])

###### SAVE ################

os.makedirs(output_dir, exist_ok=True)
oecd.to_csv(f'{output_dir}/oecd_export_ghg.csv', index=False)
wb.to_csv(f'{output_dir}/wb_exports.csv', index=False)
print(f"{oecd['n'].nunique()} OECD exporters, {oecd['year'].min()}-{oecd['year'].max()}; saved to {output_dir}/")
