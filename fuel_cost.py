import numpy as np

#Mass balance parameters
xf = 0.00711  #Natual uranium feed enrichment
xw = 0.0025   #Depleted tails assay enrichment

#Losses
l_conv = 0.005  #Conversion loss factor
l_fab = 0.005   #Fabrication loss factor

#Prices
p_U = 200             #[$/kgU], Uranium price
p_conv = 20           #[$/kgU feed], Conversion price 
p_SWU_leu = 160       #[$/SWU], Enrichment price for LEU 
p_SWU_leu_plus = 210  #[$/SWU], Enrichment price for LEU+  
c_lic_pkg_amort = 10  #[$/kgU], Amortized licensing & package recertification cost 
p_trans_fresh = 15    #[$/kgU], Fresh fuel transport cost 

#Swedish Back-End (Kärnavfallsfonden + SKB Assembly/Canister Credit)
sek_per_usd: float = 10.5           #[SEK/USD], Exchange rate 
karnavfallsfond_ore_kwh: float = 4  #[öre/kWh] Statutory Nuclear Waste Fund fee 
p_skb_canister_assy: float = 95000  #[$] Marginal SKB copper canister/handling cost per spent assembly
dp_heat_per_gwd: float = 0.6        #[$/kgU/GWd] Interim Clab cooling / decay heat penalty above 50 GWd/tU

#Reactor Physics & Nordic Market Parameters
burnup_slope_a: float = 1120.0      #[MWd/kgU] Linear reactivity slope 'a' per unit enrichment
burnup_intercept_x0: float = 0.011  #[-] Zero-burnup intercept enrichment 'x0'
cf_in_cycle: float = 0.97           #[-] In-cycle capacity factor (excluding outage)
d_outage: float = 24.0              #[days] Planned refuelling outage duration
c_outage_om: float = 14e6           #[$] Fixed outage O&M cost per refuelling
p_elec_nordpool: float = 55.0       #[$/MWh_e] Nord Pool electricity / replacement power price
vom: float = 3.5                    #[$/MWh_e] Non-fuel variable O&M
discount_rate: float = 0.05         #[-] Real annual discount rate
lead_time_front: float = 1.5        #[years] Front-end lead time before irradiation
lag_time_back: float = 5.0          #[years] Back-end lag time after discharge

def fuel_cycle_cost(xp: float, cycle_months: float, reactor_type: str = 'BWR'):

  rtype = reactor_type.upper()

  #---------------------------------------------
  #        PLANT PARAMETERS (BWR VS PWR)
  #---------------------------------------------
  if rtype == "BWR":
      # Calibrated to Forsmark 3 / Oskarshamn 3 class (3300 MW_th baseline from notebook)
      m_core = 126000  #[kgU] (700 assemblies)
      m_u_assy = 180  #[kgU/assembly]
      p_th = 3300  #[MW_th]
      eta_th = 0.365  # ~1205 MW_e net
      p_fab_base =  385  #[$], BWR channels + Gd2O3 rods
      dp_ba_per_pct = 18  # Higher Gd2O3 zoning in BWR
      n_batches = 5 if cycle_months <= 12.0 else 3
  elif rtype == "PWR":
      # Calibrated to Ringhals 3 / 4 class (Westinghouse 3-loop)
      m_core = 72000  #[kgU] (157 assemblies)
      m_u_assy = 458.6  #[kgU/assembly]
      p_th = 3150.0  #[MW_th]
      eta_th = 0.352  # ~1109 MW_e net
      p_fab_base = 330.0  # PWR 17x17 assembly
      dp_ba_per_pct = 14.0  # Soluble boron + IFBA/Gd
      n_batches = 4 if cycle_months <= 12.0 else 3
  else:
      raise ValueError("reactor_type must be 'BWR' or 'PWR'")


  #---------------------------------------------
  #    CYCLE BURNUP & REACTIVITY FEASABILITY
  #---------------------------------------------
  cycle_days = cycle_months * (365.25/12)
  m_batch = m_core / n_batches #[kgU] Reload batch mass for one cycle 

  # Required discharge burnup [GWd/tU = MWd/kgU] to achieve cycle_months
  b_d = (p_th * cf_in_cycle * cycle_days) / m_batch

  # Minimum enrichment required under linear reactivity theory
  xp_min_required = burnup_intercept_x0 + (
      b_d * (n_batches + 1.0)
  ) / (2.0 * n_batches * burnup_slope_a)
  reactivity_feasible = xp >= xp_min_required

  #---------------------------------------------
  #        MASS BALANCE & SEPARATION WORK
  #---------------------------------------------
  def value_function(x) -> float:  #Value function V(x)
    return (2.0 * x - 1.0) * np.log(x / (1.0 - x))

  FP = (xp - xw)/(xf - xw)      #Feed-to-product ratio (F/P)
  WP = FP - 1                   #Tails-to-product ratio (W/P)
  
  #Total Separation work per kg Uranium
  SWU_tot = (
    value_function(xp)
    + WP * value_function(xw)
    - FP * value_function(xf)
  )

  #Split SWU for standard LEU and LEU+
  if xp <= 0.05:
    SWU_leu = SWU_tot
    SWU_leu_plus = 0
  else:
    x_int = 0.05
    FP_int = (x_int - xw) / (xf - xw)
    WP_int = FP_int - 1.0
    SWU_leu = (
      value_function(x_int)
      + WP_int * value_function(xw)
      - FP_int * value_function(xf)
    )
    SWU_leu_plus = SWU_tot - SWU_leu

  #---------------------------------------------
  #            FUEL COSTS
  #---------------------------------------------

  yield_conv_fab = (1.0 - l_conv) * (1.0 - l_fab)

  c_u = FP * (p_U / yield_conv_fab)
  c_conv = FP * (p_conv / yield_conv_fab)
  c_enr = (SWU_leu * p_SWU_leu + SWU_leu_plus * p_SWU_leu_plus) / (1.0 - l_fab)

  pct_above_5 = max(0.0, (xp - 0.05) * 100.0)
  dp_ba = dp_ba_per_pct * pct_above_5
  c_lic = c_lic_pkg_amort if xp > 0.05 else 0.0
  c_fab = p_fab_base + dp_ba + c_lic

  c_front_total = c_u + c_conv + c_enr + c_fab + p_trans_fresh

  #------------------------------------------------------------------
  # SWEDISH BACK-END COSTS (Kärnavfallsfonden + SKB Assembly Scaling)
  #------------------------------------------------------------------

  e_elec_per_kgu = 24.0 * b_d * eta_th  # MWh_e / kgU

  # Statutory Kärnavfallsfonden fee (4 öre/kWh = 40 SEK/MWh)
  fee_mwh_usd = (karnavfallsfond_ore_kwh * 10.0) / sek_per_usd
  c_fund_kgu = fee_mwh_usd * e_elec_per_kgu

  # Assembly-dependent SKB handling/KBS-3 canister cost + high-burnup heat penalty
  excess_burnup = max(0.0, b_d - 50.0)
  c_skb_assy_kgu = (p_skb_canister_assy / m_u_assy) + (
    dp_heat_per_gwd * excess_burnup
    )

  c_back_total = c_fund_kgu + c_skb_assy_kgu
  c_total_kgu = c_front_total + c_back_total

  #------------------------------------------------------------------
  #                   LEVELIZED FUEL CYCLE COST                                               
  #------------------------------------------------------------------

  fcc_direct = c_total_kgu / e_elec_per_kgu

  total_cycle_days = cycle_days + d_outage
  residence_years = (n_batches * total_cycle_days) / 365.25

  # Front-end paid upfront; assembly/canister disposal discounted at back-end;
  # Kärnavfallsfonden is paid continuously as electricity is generated.
  pv_front_and_canister = c_front_total * (
      (1.0 + discount_rate) ** lead_time_front
      ) + c_skb_assy_kgu * (
      (1.0 + discount_rate) ** -(residence_years + lag_time_back)
    )

  if discount_rate > 0 and residence_years > 0:
      annuity_factor = (
        1.0 - (1.0 + discount_rate) ** -residence_years
        ) / discount_rate
      pv_energy = (e_elec_per_kgu / residence_years) * annuity_factor
  else:
      pv_energy = e_elec_per_kgu

  lfcc = (pv_front_and_canister / pv_energy) + fee_mwh_usd
  
  #------------------------------------------------------------------
  # SINGLE-CYCLE OUTAGE & NORD POOL REPLACEMENT POWER COST [$/MWh_e]
  #------------------------------------------------------------------
  p_elec_mw = p_th * eta_th
  mwh_per_cycle = p_elec_mw * 24.0 * cycle_days * cf_in_cycle

  lost_mwh_outage = p_elec_mw * 24.0 * d_outage
  c_lost_margin = lost_mwh_outage * (p_elec_nordpool - vom)
  dc_outage = (c_outage_om + c_lost_margin) / mwh_per_cycle

  return {
      "reactor": f"Swedish {rtype}",
      "enrichment_pct": round(xp * 100.0, 2),
      "cycle_months": cycle_months,
      "n_batches": n_batches,
      "reload_batch_tU": round(m_batch / 1000.0, 2),
      "assemblies_reloaded": round(m_batch / m_u_assy),
      "discharge_burnup_gwd_tu": round(b_d, 2),
      "min_enrichment_needed_pct": round(xp_min_required * 100.0, 2),
      "reactivity_feasible": reactivity_feasible,
      "front_end_mwh": round((c_front_total / e_elec_per_kgu), 2),
      "back_end_mwh": round((c_back_total / e_elec_per_kgu), 2),
      "lfcc_mwh": round(lfcc, 2),
      "outage_cost_mwh": round(dc_outage, 2),
      "total_effective_mwh": round(lfcc + dc_outage, 2),
  }  

# --- Run Baseline (3.8%, 12-mo) vs. LEU+ (18-mo & 24-mo) for Swedish PWR & BWR ---
if __name__ == "__main__":
    scenarios = [
        # Swedish BWR (Forsmark 3 / Oskarshamn 3 class)
        ("BWR", 0.038, 12),   #Baseline 12-month cycle
        ("BWR", 0.05, 18),    #5% enrichment LEU+ 18-month cycle
        ("BWR", 0.05, 24),    #5% enrichment LEU+ 24-month cycle
        ("BWR", 0.1, 18),     #10% enrichment LEU+ 18-month cycle
        ("BWR", 0.1, 24),     #10% enrichment LEU+ 24-month cycle
        # Swedish PWR (Ringhals 3/4 class)
        ("PWR", 0.038, 12),   #Baseline 12-month cycle
        ("PWR", 0.05, 18),    #5% enrichment LEU+ 18-month cycle
        ("PWR", 0.05, 24),    #5% enrichment LEU+ 24-month cycle
        ("PWR", 0.1, 18),     #10% enrichment LEU+ 18-month cycle
        ("PWR", 0.1, 24),     #10% enrichment LEU+ 24-month cycle
    ]

    results = []
    for rtype, x_p, months in scenarios:
        res = fuel_cycle_cost(
            xp=x_p, cycle_months=months, reactor_type=rtype
        )
        results.append(res)

    headers = [
        "Reactor", "Enrich %", "Cycle (mo)", "Batches", "Batch (tU)",
        "Assy", "Burnup (GWd/tU)", "Min Enrich %", "Feasible",
        "Front $/MWh", "Back $/MWh", "LFCC $/MWh", "Outage $/MWh", "Total $/MWh"
    ]
    rows = [
        [
            r["reactor"], r["enrichment_pct"], r["cycle_months"], r["n_batches"],
            r["reload_batch_tU"], r["assemblies_reloaded"], r["discharge_burnup_gwd_tu"],
            r["min_enrichment_needed_pct"], r["reactivity_feasible"],
            r["front_end_mwh"], r["back_end_mwh"], r["lfcc_mwh"],
            r["outage_cost_mwh"], r["total_effective_mwh"]
        ]
        for r in results
    ]

    col_widths = [
        max(len(str(h)), max(len(str(row[i])) for row in rows))
        for i, h in enumerate(headers)
    ]
    fmt = " | ".join(f"{{:<{w}}}" for w in col_widths)
    sep = "-+-".join("-" * w for w in col_widths)

    print(fmt.format(*headers))
    print(sep)
    for row in rows:
        print(fmt.format(*row))
