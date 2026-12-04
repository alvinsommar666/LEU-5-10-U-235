import numpy as np

#Mass balance parameters
xf = 0.00711 #Natual uranium feed enrichment
xw = 0.0025 #Depleted tails assay enrichment

def fuel_cycle_cost(xp):
  #---------------------------------------------
  #MASS BALANCE & SEPARATION WORK
  #---------------------------------------------
  def value_function(x: float) -> float:  #Value function V(x)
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

  
