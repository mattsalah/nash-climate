import os
import requests

# Downloads the Climate Policy Lab (Tufts) Global Public Energy RD&D Expenditures Database
# (https://www.climatepolicylab.org/rdd-database-data). IEA members come from the IEA RD&D budgets;
# the US from Gallagher & Anadon's DOE budget database (so it has data after 2015, unlike our IEA
# pull); China, India, South Africa, Brazil and Mexico from national sources (sheet "Methods and
# Sources"). Russia has no data. Million USD, 2024 prices, PPP and exchange-rate sheets, 2000-2024.
#
# Cite: Chi, K. H., Myslikova, Z., Gallagher, K. S., Zhang, F., Narassimhan, E., & Oh, S. (2026).
# "Global Public Energy RD&D Expenditures Database." Climate Policy Lab, The Fletcher School, Tufts
# University. The file name changes with each release: update URL from the data page

URL = 'https://www.climatepolicylab.org/s/260602_CPL_RDdb_Spring2026_DownloadSheet.xlsx'
output_filename = 'input/cpl_rdd/cpl_rdd.xlsx'

r = requests.get(URL, timeout=120)
r.raise_for_status()
os.makedirs(os.path.dirname(output_filename), exist_ok=True)
with open(output_filename, 'wb') as f:
    f.write(r.content)
print(f"Saved {len(r.content) / 1e3:.0f} kB to {output_filename}")
