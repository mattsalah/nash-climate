import os
import requests

# Downloads OECD patent counts in environment-related technologies (OECD.ENV.EPI, "Patents -
# technology development"), by inventor country and priority year, all countries the OECD covers
# (OECD, BRIICS and most others, from PATSTAT):
#   TECH  TOT all technologies, ENV_PAT environment-related, CCM climate change mitigation,
#         ENE climate mitigation in energy, ENE_RE renewable energy generation, and within it
#         ENE_RE_PV solar photovoltaic and ENE_RE_WI wind
#   SIZE  ONE: all inventions; TWO: families filed in 2+ offices ("high-value" inventions, which
#         screens out domestic-only filings, important for China's subsidised patenting)
#   UNIT  PATN: number of patents (fractional counts by inventor country)

URL = ('https://sdmx.oecd.org/public/rest/data/OECD.ENV.EPI,DSD_PAT_DEV@DF_PAT_DEV,1.0/'
       '.A.TOT+ENV_PAT+CCM+ENE+ENE_RE+ENE_RE_PV+ENE_RE_WI.PATN.ONE+TWO._T'
       '?startPeriod=2000&dimensionAtObservation=AllDimensions&format=csvfilewithlabels')
output_filename = 'input/patents/oecd_env_patents.csv'

r = requests.get(URL, timeout=300)
r.raise_for_status()
os.makedirs(os.path.dirname(output_filename), exist_ok=True)
with open(output_filename, 'wb') as f:
    f.write(r.content)
print(f"Saved {r.content.count(b'\n') - 1} rows to {output_filename}")
