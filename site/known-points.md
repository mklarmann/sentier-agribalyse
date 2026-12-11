# Known points in AGRIBALYSE 4.0

Before you report a difference, look here. The first part lists what ADEME corrected in 4.0. The second part lists what we corrected in our own rebuild, and where it still differs from ADEME's results.

## What ADEME corrected in 4.0

**Packaging of seven foods** (CIQUAL 26232, 26013, 25998, 26037, 26034, 27029 and 9901). The inventory and the results of 4.0 now hold the corrected packaging. Our rebuild gives ADEME's climate result for all seven within 0.5%.

**Eggs, quinoa and Bleu-Blanc-Cœur.** ADEME's farm table lists the results for eggs again, conventional, organic and Bleu-Blanc-Cœur, and the Bleu-Blanc-Cœur rows for pork and poultry are back. ADEME also reworked the French quinoa inventory, which lowers its climate result.

ADEME describes these changes in the report on what changed in 4.0, which is part of [the release](https://doi.org/10.57745/8DDAKF).

**Allocation.** A user of openLCA once reported allocation messages for an older release. In the public export of 4.0 we checked every allocation share that is written as a number: they add up to 100% in each process.

## What we corrected in our rebuild

These points concern the import in this repository, not ADEME's data. The first import of 4.0 ran on 3 December. The build of 11 December corrects the five causes below. The shares count foods within 5% of ADEME's published result.

| Indicator | 3 December | 11 December |
|---|---:|---:|
| Water use | 9.1% | 94.4% |
| Human toxicity, carcinogenic | 30.8% | 83.9% |
| Ecotoxicity, freshwater | 58.8% | 95.4% |
| Human toxicity, non-carcinogenic | 90.3% | 98.5% |
| Resource use, minerals and metals | 93.0% | 99.1% |

**Water use.** ADEME's method gives each water flow the factor of its region, for water taken and for water released. It gives none to water that evaporates. The import gave every flow one factor, whatever the region of the process. It now scores water as ADEME's method does.

**Toxicity and minerals.** ADEME calculated its results with the SimaPro version of EF 3.1. That version gives no factor to some substances which our factor table does score. Kaolin, a clay sprayed on fruit trees, was the clearest case: it alone put our freshwater ecotoxicity for pears at 27 times ADEME's result. The import now drops these factors.

**Toxic emissions by compartment.** A factor depends on where a substance is emitted: to farmland, to a river, to city air. The import now uses the factor of the compartment that ADEME's inventory names.

**Canned mussels and canned salmon** (CIQUAL 10028 and 26119). ADEME uses a canning step without the can, because the can is counted separately. The import fell back on ecoinvent's ordinary canning, which includes a tin, so the can was counted twice. Both foods are now within 0.4% of ADEME on climate change.

**Wastewater treatment.** ADEME's inventory holds average wastewater treatment for France. For Switzerland, Europe and the rest of the world it refers to ecoinvent. The import used the French dataset for all of them. It now takes ecoinvent's, which brings canned fish and mushrooms close to ADEME's water use.

## Where our rebuild still differs

- **Ozone depletion** is within 5% for 63.8% of the foods, mostly higher than ADEME. The factors are the same in both methods. We have not found the cause.
- **Carcinogenic toxicity** is within 5% for 83.9% of the foods. Vegetables and pulses are often far below ADEME.
- **Acidification** is within 5% for 85.3% of the foods. It is 72% too high for grated carrots, 56% for artichokes and 39% for lettuce. For the carrots, two thirds of the result come from ammonia in one compost dataset.
- **Plant-based cheeses and candies** are above ADEME's climate result: 42 to 57% and 14 to 17%.
- **Coffee, chicory, coconut and farmed shrimp** are 6 to 11% below on climate change.
- **Water use of dairy products, butter and veal** is 5 to 35% too high for about 90 foods. The import cannot rebuild ADEME's dataset for dairy wastewater yet, so it leaves out the water that goes back to the river.

[Compare every food](before-after.html) shows all 19 indicators for each food. If you know the cause of an open point, [tell us](take-part.md#submit-evidence).

## Questions of method

ADEME's FAQ explains how it chooses the main packaging of each food. [ADEME's FAQ](https://doc.agribalyse.fr/documentation/nous-contactez/foire-aux-questions).

For comparisons of organic and conventional farming, van der Werf, Knudsen and Cederberg discuss how a comparison per kilogram can miss effects on soil and biodiversity. Their paper is about the method of comparison and can inform a proposed scenario. [Original research perspective](https://doi.org/10.1038/s41893-020-0489-6).

Results of 4.0 cannot be read as a trend against an earlier release without checking the background: 4.0 is built on ecoinvent 3.11, and ADEME changed recipes and packaging too. [ADEME's release history](https://doc.agribalyse.fr/documentation/nous-contactez/evolution-de-la-base-de-donnees).
