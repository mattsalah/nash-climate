import os
import zipfile
import requests
import pandas as pd

# Downloads CEPII BACI (reconciled UN Comtrade bilateral trade, https://www.cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=37)
# in the HS2002 nomenclature, 2002 onwards, and reduces it to exports and imports by country and year:
#   total   all products (exports only)
#   solar   HS 854140: photosensitive semiconductor devices, incl. photovoltaic cells and modules
#           (also LEDs, so noisy; split into 854142/854143 from HS2022, which BACI maps back)
#   wind    HS 850231: wind-powered electric generating sets
# HS2002 is the oldest vintage with a wind code (HS92/HS96 lump wind into 850230, other generating
# sets). Exports by exporter i, imports by importer j (columns solar_imports, wind_imports).
# Values in thousand current USD. The zip is ~2.3 GB and is kept in input/baci/ (gitignored)
# so the reduction can be rerun without downloading again

VERSION = 'V202601'
URL = f'https://www.cepii.fr/DATA_DOWNLOAD/baci/data/BACI_HS02_{VERSION}.zip'
output_dir = 'input/baci'
zip_filename = f'{output_dir}/BACI_HS02_{VERSION}.zip'
output_filename = f'{output_dir}/baci_green_exports.csv'
PRODUCTS = {'854140': 'solar', '850231': 'wind'}

os.makedirs(output_dir, exist_ok=True)
if not os.path.exists(zip_filename):
    print(f"Downloading {URL}")
    with requests.get(URL, stream=True, timeout=600) as r:
        r.raise_for_status()
        with open(zip_filename, 'wb') as f:
            for chunk in r.iter_content(chunk_size=1 << 24):
                f.write(chunk)

rows = []
with zipfile.ZipFile(zip_filename) as z:
    names = z.namelist()
    codes_name = next(n for n in names if n.startswith('country_codes'))
    codes = pd.read_csv(z.open(codes_name))
    iso3 = dict(zip(codes['country_code'], codes['country_iso3'].str.lower()))
    for name in sorted(n for n in names if n.startswith('BACI_HS02_Y')):
        print(f"Reducing {name}")
        df = pd.read_csv(z.open(name), usecols=['t', 'i', 'j', 'k', 'v'], dtype={'k': str})
        df['k'] = df['k'].str.zfill(6)
        out = df.groupby(['t', 'i'])['v'].sum().rename('total').to_frame()
        out.index.names = ['t', 'c']
        for code, product in PRODUCTS.items():
            p = df[df['k'] == code]
            out[product] = p.groupby(['t', 'i'])['v'].sum().rename_axis(['t', 'c'])
            imports = p.groupby(['t', 'j'])['v'].sum().rename_axis(['t', 'c']).rename(f'{product}_imports')
            out = out.join(imports, how='outer')
        rows.append(out.fillna(0).reset_index())

out = pd.concat(rows).rename(columns={'t': 'year'})
out['n'] = out['c'].map(iso3)
assert out['n'].notna().all(), out.loc[out['n'].isna(), 'c'].unique()
out = out[['n', 'year', 'total', 'solar', 'wind', 'solar_imports', 'wind_imports']]
out.to_csv(output_filename, index=False)
print(f"Saved {len(out)} country-years ({out['year'].min()}-{out['year'].max()}) to {output_filename}")
