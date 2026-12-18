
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

### Equation and code explanation

The table explains the main equations from the project source material and
where each part appears in `fuel_cost.py`.

| Model step | Equation or idea | Code variables |
|---|---|---|
| Reload batch mass | `m_batch = m_core / n_batches` | `m_core`, `n_batches`, `m_batch` |
| Discharge burnup | `B_d = P_th * cf * cycle_days / m_batch` | `p_th`, `cf_in_cycle`, `cycle_days`, `m_batch`, `b_d` |
| Minimum enrichment | `x_p,min = x_0 + B_d * (n_batches + 1) / (2 * n_batches * a)` | `burnup_intercept_x0`, `burnup_slope_a`, `xp_min_required` |
| Feed-to-product ratio | `F/P = (x_p - x_w) / (x_f - x_w)` | `xp`, `xw`, `xf`, `FP` |
| Tails-to-product ratio | `W/P = F/P - 1` | `FP`, `WP` |
| Value function | `V(x) = (2x - 1) * ln(x / (1 - x))` | `value_function(x)` |
| Separation work | `SWU/P = V(x_p) + (W/P)V(x_w) - (F/P)V(x_f)` | `SWU_tot`, `SWU_leu`, `SWU_leu_plus` |
| Uranium cost | `C_U = (F/P) * uranium_price / ((1-l_conv)(1-l_fab))` | `FP`, `p_U`, `yield_conv_fab`, `c_u` |
| Conversion cost | `C_conv = (F/P) * conversion_price / (1-l_conv)` | `FP`, `p_conv`, `c_conv` |
| Enrichment cost | `C_enr = (SWU/P) * SWU_price / (1-l_fab)` | `SWU_leu`, `SWU_leu_plus`, `p_SWU_leu`, `p_SWU_leu_plus`, `c_enr` |
| Burnable absorber cost | `C_BA = cost_per_pct * pct_above_5`, or zero at or below 5% | `dp_ba_per_pct`, `pct_above_5`, `dp_ba` |
| Front-end cost | `C_front = C_U + C_conv + C_enr + C_fab + transport` | `c_front_total` |
| Electric energy per kgU | `E_e = 24 * B_d * eta_th` | `b_d`, `eta_th`, `e_elec_per_kgu` |
| Waste-fund fee | `fee = (4 ore/kWh * 10) / SEK_per_USD` | `karnavfallsfond_ore_kwh`, `sek_per_usd`, `fee_mwh_usd` |
| SKB cost | `C_SKB = assembly_cost / assembly_mass + excess_burnup * penalty` | `p_skb_canister_assy`, `m_u_assy`, `dp_heat_per_gwd`, `c_skb_assy_kgu` |
| Residence time | `T_res = (cycle_days + outage_days) * n_batches / 365.25` | `cycle_days`, `d_outage`, `n_batches`, `residence_years` |
| Annuity factor | `AF = (1 - (1+r)^(-T_res)) / r` | `discount_rate`, `residence_years`, `annuity_factor` |
| Present-value energy | `PV_energy = (E_e / T_res) * AF` | `e_elec_per_kgu`, `pv_energy` |
| Levelized fuel-cycle cost | `LFCC = PV_front_and_SKB / PV_energy + waste_fund_fee` | `pv_front_and_canister`, `pv_energy`, `fee_mwh_usd`, `lfcc` |
| Outage cost | `C_outage = (fixed_O&M + lost_energy * (Nord_Pool - VOM)) / cycle_energy` | `c_outage_om`, `c_lost_margin`, `mwh_per_cycle`, `dc_outage` |

### Sources for annuity and discount rate

The annuity factor and discount-rate method used for `T_res`, `r` and `AF`
should be cited as follows in Harvard format:

- Ax, C., Johansson, C. and Kullvén, H. (2015) *Den nya ekonomistyrningen*.
  5th edn. Stockholm: Liber.
- Ekonomistyrning för ingenjörer (n.d.) [Lecture notes].

The in-text reference to the book is `(Ax et al., 2015)`.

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

## Sources relevant to the model

The following sources from the project source material are relevant to the model
equations or input values.

| Source named in the source material | Exact source / publication | Model use |
|---|---|---|
| American Nuclear Society (2026) | American Nuclear Society (2026) *Nuclear News*, 5 August 2026. Uranium spot price from Cameco and U.S. EIA enrichment-price data. | Uranium- and SWU-price context. |
| Ax, Johansson and Kullvén (2015) | Ax, C., Johansson, C. and Kullvén, H. (2015) *Den nya ekonomistyrningen*. 5th edn. Stockholm: Liber. | Discount rate and annuity factor. |
| Driscoll, Downar and Pilat (1990) | Driscoll, M.J., Downar, T.J. and Pilat, E.E. (1990) *The Linear Reactivity Model for Nuclear Fuel Management*. La Grange Park, IL: American Nuclear Society. | Linear reactivity model. |
| KSU (2015) | KSU (2015) *Reaktorfysik (E-104)*. Kärnkraftsäkerhet och Utbildning AB. | Reactor physics equations and linear reactivity model. |
| Nordlund (2012) | Nordlund, A. (comp.) (2012) *Introduction to Nuclear Reactors*. Revised edn. Göteborg: Chalmers University of Technology. | Burnup and reactivity. |
| Riksgälden (2026) | Riksgälden (2026) *Remiss av kärnavfallsavgifter och säkerhetsbelopp för 2027-2029*. Stockholm: Riksgälden. | Proposed Swedish waste-fund fees. |
| Ekonomistyrning för ingenjörer | Course lecture notes. | Annuitet och kalkylränta. |

## Important limitations

- The reactivity calculation is a linear approximation.
- The model uses simplified reactor, cycle, and cost assumptions.
- LFCC excludes outage cost; outage cost is reported separately.
- Reprocessing is not included.
- The model is intended for screening and comparison, not detailed engineering
  or licensing decisions.
