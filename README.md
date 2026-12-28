# Thermax Limited | Corporate credit appraisal

Would an additional ₹500 crore facility cover a delay in customer receipts? This hypothetical lending case uses standalone financial statements through March 2026.

| FY2027 scenario | Funding need | Unfunded amount |
| --- | ---: | ---: |
| Base | ₹0 | ₹0 |
| Receipts delayed by 30 days | ₹493.33 crore | ₹0 |
| Severe stress | ₹876.29 crore | ₹376.29 crore |

A 30-day delay would leave just ₹6.67 crore of headroom. The severe scenario calls for a second source of liquidity.

[Review the Python model](model.py)

The source financials are excluded. To run the model, supply history.csv in the same directory with the following column headers and annual standalone figures in ₹ crore, oldest first.

```
FY,Sales,OtherIncome,Materials,Goods,InventoryChange,Finance,DA,PreExceptional,PBT,PAT,Inventory,Receivables,Cash,CurrentInvestments,CA,Assets,Equity,LongDebt,NCL,ShortDebt,SmallVendors,OtherVendors,CL,CFO,CFI,CFF,BookOD
```

Run `python model.py` to generate ratios.csv, scenarios.csv and scorecard.csv. This is an independent educational case.
