# LEU-5-10-U-235

Economic assessment of switching Swedish BWR and PWR reactors from 3.8%
enrichment to 5-10% LEU+. The project compares cycle length, burnup,
reactivity feasibility, fuel-cycle cost, outage cost, and total effective cost.

## Files

- `fuel_cost.py` contains the model and baseline scenarios.
- `sensitivity_analysis.py` varies uranium and LEU+ SWU prices.
- `code_documentation.md` explains the model inputs, calculations, and outputs.
- `IMPROVEMENT_LOG.md` records the purpose and effect of project commits.
- `Nuclear Power - Higher enrichment fin.pptx` and the PDF contain the
  project presentation.

## Run

```bash
python fuel_cost.py
python sensitivity_analysis.py
```

- `fuel_cost.py` prints the baseline scenarios and calculated costs.
- `sensitivity_analysis.py` varies uranium and LEU+ SWU prices one at a time.

Edit the price lists in `sensitivity_analysis.py` to change the tested values.

## Baseline scenarios

The model evaluates:

- Swedish BWR and PWR reactor classes.
- 3.8% enrichment with a 12-month cycle.
- 5% and 10% enrichment with 18- and 24-month cycles.

Each scenario returns the reload batch, calculated discharge burnup,
minimum enrichment needed, reactivity-feasibility result, and cost metrics.

## Cost metrics

- **LFCC**: levelized fuel-cycle cost in $/MWh, excluding outage cost.
- **Outage cost**: single-cycle refueling outage and replacement-power cost.
- **Total effective cost**: LFCC plus outage cost.

The model includes uranium, conversion, enrichment, fabrication, transport,
Swedish waste-fund, and assembly/canister costs. Reprocessing is not included.

## Scope

This is an economic screening model, not a detailed reactor-physics or
licensing analysis. Reactor and cost assumptions are defined in `fuel_cost.py`
and should be reviewed before using the results for decisions.
