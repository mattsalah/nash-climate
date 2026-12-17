import os
import requests

# Downloads cumulative installed solar PV and wind capacity by country and year (GW), IRENA data as
# republished by Our World in Data. Annual additions are the first difference (net of retirements
# and repowering, which are small before 2020)

SERIES = {'solar': 'installed-solar-PV-capacity', 'wind': 'cumulative-installed-wind-energy-capacity-gigawatts'}
output_dir = 'input/capacity'

os.makedirs(output_dir, exist_ok=True)
for name, slug in SERIES.items():
    r = requests.get(f'https://ourworldindata.org/grapher/{slug}.csv',
                     params={'v': 1, 'csvType': 'full', 'useColumnShortNames': 'true'}, timeout=120)
    r.raise_for_status()
    with open(f'{output_dir}/{name}_capacity.csv', 'wb') as f:
        f.write(r.content)
    print(f"Saved {r.content.count(b'\n') - 1} rows to {output_dir}/{name}_capacity.csv")
