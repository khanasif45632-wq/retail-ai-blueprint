# Retail AI Use Case Blueprint

A simulated Business Solutions Architect project for a 40-store Lucknow grocery and apparel retailer. The recorded project brief defines the requirements. The operating case uses explicit synthetic assumptions because the separate case pack was unavailable. No real interviews, deployment, verified hours or certification are claimed.

## Run the demonstration

Python 3.10+ and the standard library are sufficient. From this folder:

```sh
python prototype.py --output reproduced
python -m unittest -v
python verify_analysis.py
```

Tests were executed on Python 3.12.14 in the delivery environment. The demo needs no credentials, downloads or network access. It normally runs in a few seconds. Compare reproduced files with `results/` and use `manifest_sha256.json` for byte checks on the supplied version. Python's standard random generator and text newline conventions may cause byte differences across platforms; compare numeric metrics if that occurs.

## What it demonstrates

The fixed seed 261127 generates 84000 store-SKU-day rows. The final 28 days produce 11,200 rolling one-day holdout observations. The seasonal naive WAPE is 26.1346%, candidate WAPE 18.2928% and candidate bias -0.1728%. There are 441 synthetic stockout days among 11,200 eligible days. There are 400 bounded, pack-rounded replenishment proposals.

The candidate averages in-stock same-weekday history and uses a known synthetic promotion factor. It is a transparent statistical baseline, not a trained machine learning model. Forecast evaluation uses synthetic latent demand that is unavailable in real data. Proposed orders assume zero open orders and require planner review. This prototype does not establish stockout reduction, cash benefits, ERP integration, production security or service levels.

## Analysis and deliverables

`analysis.json` is the frozen common analysis snapshot. `verify_analysis.py` independently reconciles scores, shortlist, three cost models, benefits and cash flows. `case/` contains generated summaries, assumptions, synthetic IT inventory, stakeholder hypotheses, scoring rationale, roadmap and risks. `deliverables/` contains the Word report, formula workbook, exactly 12-slide deck, architecture and portal description. Spreadsheet formulas remain editable. Re-export the report and deck after material workbook input changes; they do not automatically refresh from Excel.

Base shortlist: UC01 forecasting and replenishment 4.35, UC02 invoice matching 4.10, UC03 inventory anomalies 4.00, UC04 markdowns 3.70, UC05 supplier delays 3.50. Speed-and-safety weights select UC02. Data-constrained weights tie UC01/UC02 at 4.20, resolved by stable ID.

Economics are INR lakh. Custom TCO 112.0521, RELEX 132.9257 and Blue Yonder 149.3307 are indicative estimates. Vendor rates are placeholders, not quotations. NPV including one-time capital release is 15.3094 at 12%. Operating benefits less TCO excluding release are -31.6667. Staff capacity receives zero cash benefit. See the report for the benefit bridge, assumptions and decision gates.

## Vendor capability sources

Accessed 27 November 2026. These are vendor capability descriptions, not proof of this case's returns or prices.

- [Blue Yonder Demand and Data Services](https://blueyonder.com/solutions/retail-planning/demand-and-data-services)
- [Blue Yonder Inventory](https://blueyonder.com/solutions/retail-planning/inventory)
- [RELEX Forecasting and Replenishment RFP](https://www.relexsolutions.com/relex-forecasting-and-replenishment-rfp/)

## Upload to GitHub

Create a repository named `retail-ai-blueprint`. Upload this folder's **contents**, retaining the directory structure, then check that README, code, results, case files and deliverables are visible. Do not upload the outer submission ZIP as the only repository file. Copy the actual repository web URL into the internship portal. No repository has been published as part of this delivery.
