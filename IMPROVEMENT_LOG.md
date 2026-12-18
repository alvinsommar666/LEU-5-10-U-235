# Improvement log

Commit messages describe what changed. This log records why each change was made
and its effect on the results.

| Date | Commit | Author | What was changed | Why | Effect on results |
|---|---|---|---|---|---|
| 2026-12-02 | `0aa7302` | alvinsommar666 | Added the initial README. | Establish a project description. | Added basic project context. |
| 2026-12-02 | `185d770` | alvinsommar666 | Added code documentation. | Start documenting the model. | Added a documentation placeholder. |
| 2026-12-02 | `475dd73` | alvinsommar666 | Added the initial fuel-cost script. | Start implementing the fuel-cost model. | Added a script placeholder. |
| 2026-12-04 | `b152d68` | alvinsommar666 | Added uranium-feed, tails, and SWU calculations. | Implement the basic enrichment mass balance. | Enabled separation-work calculations for LEU and LEU+. |
| 2026-12-04 | `35d0692` | alvinsommar666 | Added conversion, fabrication, transport, and back-end inputs. | Define the cost inputs needed by the model. | Expanded the model from enrichment work to a fuel-cycle cost structure. |
| 2026-12-04 | `0aea9d2` | alvinsommar666 | Added Swedish BWR/PWR parameters, cycle burnup, and reactivity checks. | Model reactor-specific cycles and enrichment feasibility. | Added reactor-specific burnup and minimum-enrichment outputs. |
| 2026-12-04 | `4670d10` | alvinsommar666 | Added front-end cost calculations. | Combine uranium, conversion, enrichment, fabrication, licensing, and transport costs. | Added front-end cost per kgU. |
| 2026-12-04 | `e59f7f8` | alvinsommar666 | Added Swedish back-end costs, LFCC, outage cost, and scenario output. | Complete the fuel-cycle and economic calculations. | Added back-end, LFCC, outage, and total-effective cost outputs. |
| 2026-12-04 | `822baa3` | alvinsommar666 | Added reactor physics and Nordic market parameters, and corrected variable/indentation errors. | Make the added calculations executable and consistent. | Fixed enrichment and outage calculations and corrected the PWR 18-month scenario. |
| 2026-12-04 | `6110e9f` | alvinsommar666 | Stored scenario results and formatted them as a table. | Make model output easier to compare. | Added a readable comparison table for all scenarios. |
| 2026-12-04 | `4a75230` | alvinsommar666 | Added the PDF presentation. | Publish the supporting project presentation. | Added a PDF reference document. |
| 2026-12-12 | `a973904` | Daniel Ingemarsson | Added one-at-a-time uranium and LEU+ SWU sensitivity analysis. | Test how price assumptions affect LFCC. | Added sensitivity tables and removed the NumPy dependency. |
| 2026-12-12 | `41fee9b` | Daniel Ingemarsson | Added the updated presentation. | Publish the latest presentation. | Added the updated PPTX reference document. |
| 2026-12-18 | `1eb0bb8` | Daniel Ingemarsson | Expanded project and model documentation. | Make the README and code documentation more complete. | Added file descriptions, scenarios, cost metrics, scope, inputs, calculation flow, and outputs. |
| 2026-12-18 | `63471dc` | Daniel Ingemarsson | Documented model equations and sources. | Explain the equations and link them to the code and source material. | Added an equation/code table and model-source references. |
| 2026-12-18 | `f39c003` | Daniel Ingemarsson | Removed old presentation files. | Remove obsolete presentation files and the old Git ignore file. | Removed the old PDF, old PPTX, and `.gitignore`. |
| 2026-12-18 | `25fa3eb` | Daniel Ingemarsson | Added the final presentation with updated content. | Publish the final project presentation. | Added `NuclearPower_done.pptx`. |
