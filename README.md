# LEU-5-10-U-235
Project assessing the economic viability of switch from 3.8% enrichment to 5-10%

Run `python sensitivity_analysis.py` to compare how uranium and LEU+ enrichment
prices affect the modeled levelized fuel-cycle cost (LFCC). The analysis varies
one existing price input at a time; edit the price lists in that file to change
the tested values. It reports LFCC in $/MWh, excluding outage cost, to match the
LFCC metric in the economic results. The original model also reports outage
cost separately. Reprocessing is not included in the original cost model.
