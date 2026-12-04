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

def fuel_cycle_cost(xp: float, reactor_type: str = 'BWR', cycle_months: float):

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
  
