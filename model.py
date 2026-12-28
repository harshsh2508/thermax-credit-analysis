"""Thermax standalone. INR crore. Python 3, standard library only."""
from pathlib import Path
import csv
base=Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
def read(name):
    with (base/name).open() as f: return [{k:float(v) for k,v in row.items()} for row in csv.DictReader(f)]
def save(name,rows):
    with (base/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
history=read('history.csv')
for h in history:
    assert abs(h['Assets']-h['Equity']-h['NCL']-h['CL'])<.001
    costs=h['Materials']+h['Goods']+h['InventoryChange']
    pay=h['SmallVendors']+h['OtherVendors']
    ebit=h['PreExceptional']+h['Finance']-h['OtherIncome']
    h.update(EBIT=ebit,EBITDA=ebit+h['DA'],Cost=costs,Payables=pay,
             DSO=365*h['Receivables']/h['Sales'],DIO=365*h['Inventory']/costs,DPO=365*pay/costs,
             MPBF_raw=.75*h['CA']-h['CL']+h['ShortDebt'],Coverage=ebit/h['Finance'],
             CurrentRatio=h['CA']/h['CL'],DebtEquity=(h['ShortDebt']+h['LongDebt'])/h['Equity'],CashConversion=h['CFO']/h['PAT'])
    h['CCC']=h['DSO']+h['DIO']-h['DPO']
    h['Incremental']=max(0,h['MPBF_raw']-h['ShortDebt'])
save('ratios.csv',history)
h=history[-1]
# Book-equity Z-prime manufacturing variant, not the market-value original.
z=(.717*(h['CA']-h['CL'])+.847*3871.42+3.107*(h['PBT']+h['Finance'])+.998*h['Sales'])/h['Assets']+.420*h['Equity']/(h['CL']+h['NCL'])
# Illustrative analyst rubric. Assign 0, half or full weight to each metric.
rules=[('Coverage',30,3,8),('CurrentRatio',25,1,1.33),('CashConversion',25,.5,.8),('DebtEquity',20,-1,-.5)]
score=[]
for key,weight,low,high in rules:
    x=h[key]*(-1 if key=='DebtEquity' else 1)
    score.append(dict(Metric=key,Weight=weight,Actual=h[key],Points=weight*(1 if x>=high else .5 if x>=low else 0)))
save('scorecard.csv',score)
print('Z prime',z,'points',sum(x['Points'] for x in score))
# Growth and margin reset to base after year one. Collection delays persist.
cases={'Base':(.06,.084,0),'Sales decline':(-.10,.084,0),'Margin squeeze':(.06,.064,0),'Late receipts':(.06,.084,30),'Combined':(-.10,.064,30),'Severe':(-.10,.064,60)}
def forecast(name,growth,margin,delay,limit=500):
    cash,sales,loan=h['Cash'],h['Sales'],0
    wc=h['Receivables']+h['Inventory']-h['Payables']
    for y in range(2027,2030):
        sales*=1+(growth if y==2027 else .06)
        ebitda=sales*(margin if y==2027 else .084)
        interest=24.87+loan*.095
        pbt=ebitda-.015*sales-interest
        tax=max(0,pbt)*.25
        pat=pbt-tax
        current=sales*(h['DSO']+delay+.55*(50-140))/365
        cfo=pat+.015*sales-(current-wc)
        capex=.025*sales
        before=cash+cfo-capex-.3*max(pat,0)
        need=max(0,loan+100-before)
        drawn=min(need,limit)
        cash=before+drawn-loan
        # Negative cash represents unresolved funding, carried forward with no invented facility.
        yield dict(Scenario=name,FY=y,Sales=sales,EBITDA=ebitda,PAT=pat,CFO=cfo,DSO=h['DSO']+delay,Required=need,Draw=drawn,Unfunded=max(0,need-limit),Cash=cash,Coverage=(ebitda-.015*sales)/interest,DSCR=(cfo+interest-capex)/(interest+loan))
        loan,wc=drawn,current
rows=[r for name,args in cases.items() for r in forecast(name,*args)]
save('scenarios.csv',rows)
for r in rows:
    if r['FY']==2027 or r['Scenario']=='Base': print(r['Scenario'],r['FY'],*[round(r[k],2) for k in list(r)[2:]])
assert abs(rows[9]['Cash']-rows[9]['Draw']+30*rows[0]['Sales']/365-rows[0]['Cash'])<.001
assert all(abs(r['Required']-r['Draw']-r['Unfunded'])<.001 for r in rows)
