# Fact sheet (excluded from DataHub sync)
Months with figures: 658 of 659 (January 1972 to November 2026; October 2025 blank). Mean Black 11.25%, White 5.33%, ratio 2.11. Black above White in all 658.
Latest, November 2026: total 4.0, White 3.5, Black 6.4, Hispanic 4.5, Asian 3.5.
White peak after the 2008 crash: 9.2 (October and November 2009). Black above 9.2 in 465 of 658 months, 70.7%.
Black: low 4.8 (2023-04), high 21.2 (1983-01). April 2020: total 14.8, White 14.2, Black 16.9, Hispanic 18.9 (its highest), Asian 14.5 (its highest is 15.0, May 2020).
Yearly ratio: high 2.56 (1989); low 1.56 (2020), 1.66 (2024), 1.69 (2023), 1.83 (2025).
Share with a job, Black above White: 2023-03 (60.7 v 60.1), 2023-12 (60.1 v 59.9), 2024-02 (60.0 v 59.9), no other month.

Outside checks, 22 December 2026: the overall rate matches the FRED copy in datahub.io/core/us-fed-funds-rate in all 658 months. Series names for 16 of the 19 codes checked at db.nomics.world, all but the three "total" ones; it lists LNS14032183 (Asian) as seasonally adjusted, and 236 of its 286 values differ from the unadjusted LNU04032183. Yearly overall averages match BLS's printed table (datahub.io/core/employment-us) except 1997, 2011, 2021 and 2022, which are 0.1 higher here.
Not from the data: April 2020 "roughly 5 percentage points higher" (Brookings, 30 June 2020, citing BLS); five-year January revisions (BLS seasonal adjustment methodology papers); race footnote (BLS annual tables, 2003 on). www.bls.gov answers scripts with 403, so its copyright wording, API notice and these notes were read in search results, not on the page.

```
python3 - <<'P'
import csv
f=lambda r,k:float(r[k]) if r[k] else None
M=[r for r in csv.DictReader(open('data/monthly.csv')) if r['total']]; A=list(csv.DictReader(open('data/annual.csv'))); E=[r for r in csv.DictReader(open('data/employment.csv')) if r['total']]
mean=lambda k:sum(f(r,k) for r in M)/len(M)
print('months',len(M),'mean Black',round(mean('black'),2),'White',round(mean('white'),2),'ratio',round(mean('black')/mean('white'),2))
print('months Black not above White',[r['month'] for r in M if f(r,'black')<=f(r,'white')]); print('latest',M[-1])
pk=max(f(r,'white') for r in M if '2008'<=r['month']<'2012'); n=sum(f(r,'black')>pk for r in M); print('White 2008-11 peak',pk,[r['month'] for r in M if '2008'<=r['month']<'2012' and f(r,'white')==pk],'Black above it',n,round(100*n/len(M),1),'%')
for k in ('white','black','hispanic','asian'): s=sorted((f(r,k),r['month']) for r in M if r[k]); print(k,'low',s[:2],'high',s[-2:])
s=sorted((f(r,'black_to_white_ratio'),r['year']) for r in A); print('ratio low',s[:7],'high',s[-3:]); print([r for r in A if r['year'] in ('1989','2025')])
print('Black share with a job above White',[(r['month'],r['black'],r['white']) for r in E if f(r,'black')>f(r,'white')]); print('widest',sorted((round(f(r,'white')-f(r,'black'),1),r['month']) for r in E)[-4:])
print('April 2020',[r for r in M if r['month']=='2020-04'])
P
```
