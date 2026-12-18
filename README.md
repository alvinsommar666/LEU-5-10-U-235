# LEU-5-10-U-235

Economic assessment of switching Swedish BWR/PWR reactors from 3.8%
enrichment to 5-10% LEU+.

## Run

```bash
python fuel_cost.py
python sensitivity_analysis.py
```

- `fuel_cost.py` prints the baseline scenarios and calculated costs.
- `sensitivity_analysis.py` varies uranium and LEU+ SWU prices one at a time.

Edit the price lists in `sensitivity_analysis.py` to change the tested values.

## Scope

- LFCC is reported in $/MWh and excludes outage cost.
- Outage cost is reported separately.
- Reprocessing is not included.
