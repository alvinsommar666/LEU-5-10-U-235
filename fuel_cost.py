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
p_fab_base = 350      #[$/kgU product], Base fuel fabrication cost 
dp_ba_per_pct = 15    #[$/kgU], Incremental burnable absorber/zoning cost per % above 5% 
c_lic_pkg_amort = 10  #[$/kgU], Amortized licensing & package recertification cost 
p_trans_fresh = 15    #[$/kgU], Fresh fuel transport cost 
p_trans_spent = 40    #[$/kgU], Spent fuel transport cost 
p_back_mass = 100     #[$/kgU], Back-end mass-based storage/disposal cost 
p_back_assy = 120000  #[$/assembly] Back-end per-assembly handling/canister cost 
dp_heat_per_gwd = 0.5  # Decay heat penalty above 50 GWd/tU ($/kgU per GWd/tU)

def fuel_cycle_cost(xp):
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

  #Split SWU for standard low enrichment and low enrichment+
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
  #            FUEL COSTS BY STAGE
  #---------------------------------------------

  
