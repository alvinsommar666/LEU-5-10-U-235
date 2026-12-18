
# Code documentation

This project models the economic effect of higher enrichment in Swedish BWR
and PWR reactors. The main model is `fuel_cost.py`; `sensitivity_analysis.py`
runs one-at-a-time price tests.

## `fuel_cost.py`

### Inputs

The script defines shared model assumptions at module level:

- Feed and tails enrichment: `xf` and `xw`.
- Conversion and fabrication losses: `l_conv` and `l_fab`.
- Uranium, conversion, enrichment, licensing, and transport prices.
- Swedish waste-fund and SKB assembly/canister assumptions.
- Reactor physics, discount, lead-time, outage, and Nord Pool parameters.

Reactor-specific fabrication costs and plant parameters are selected inside
`fuel_cycle_cost()`.

`fuel_cycle_cost(xp, cycle_months, reactor_type)` accepts:

- `xp`: product enrichment as a fraction, such as `0.038` or `0.10`.
- `cycle_months`: cycle length in months.
- `reactor_type`: `"BWR"` or `"PWR"`.

The function raises `ValueError` for an unsupported reactor type.

### Calculation flow

1. Select BWR or PWR plant parameters, including core mass, assembly mass,
   thermal power, efficiency, fabrication cost, and batch count.
2. Calculate cycle days, reload batch mass, required discharge burnup, and
   minimum enrichment under the linear reactivity approximation.
3. Calculate feed-to-product and tails-to-product ratios.
4. Calculate total SWU and split it between standard LEU and LEU+ at 5%.
5. Calculate front-end costs for uranium, conversion, enrichment, fabrication,
   licensing, and fresh-fuel transport.
6. Calculate Swedish back-end costs, including the Kärnavfallsfonden fee and
   assembly/canister cost.
7. Discount front-end and back-end costs and calculate LFCC.
8. Calculate the single-cycle outage and replacement-power cost.

### Output fields

`fuel_cycle_cost()` returns a dictionary with:

- `reactor`, `enrichment_pct`, and `cycle_months`.
- `n_batches`, `reload_batch_tU`, and `assemblies_reloaded`.
- `discharge_burnup_gwd_tu` and `min_enrichment_needed_pct`.
- `reactivity_feasible`.
- `front_end_mwh` and `back_end_mwh`.
- `lfcc_mwh`, `outage_cost_mwh`, and `total_effective_mwh`.

The baseline script runs 10 scenarios: 3.8%/12-month, 5%/18-month,
5%/24-month, 10%/18-month, and 10%/24-month for both BWR and PWR.

## `sensitivity_analysis.py`

The script tests two prices independently:

- Uranium price (`p_U`) from 100 to 300 $/kgU.
- LEU+ SWU price (`p_SWU_leu_plus`) from 150 to 270 $/SWU.

`run_at_price()` temporarily changes one module-level price, calls
`fuel_cycle_cost()`, and restores the original value in a `finally` block.
This keeps the sensitivity cases independent.

The script prints LFCC tables for every scenario. It does not combine changes
to uranium and enrichment prices in the same run.

## Important limitations

- The reactivity calculation is a linear approximation.
- The model uses simplified reactor, cycle, and cost assumptions.
- LFCC excludes outage cost; outage cost is reported separately.
- Reprocessing is not included.
- The model is intended for screening and comparison, not detailed engineering
  or licensing decisions.
