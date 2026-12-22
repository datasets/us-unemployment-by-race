Black unemployment in the United States has averaged twice the White rate since 1972, about 11% against 5%, and it has been the higher of the two in every month with figures. In November 2026 it was 6.4%, against 3.5% for White and Asian workers and 4.5% for Hispanic workers. This dataset has each group's monthly unemployment rate, yearly averages and the share with a job.

Updated monthly, after the Bureau of Labor Statistics publishes its jobs report (see Upkeep).

## What stands out

- **For most of the past 50 years, a normal month for Black workers would have been a crisis for White workers.** In about seven of every ten months since 1972 the Black rate was above 9.2%, the worst the White rate got in the slump that followed the 2008 crash. It hasn't been that high since April 2021.
- **The gap has narrowed, but not steadily.** Black unemployment was 2.6 times the White rate in 1989, the widest of any year. In 2025 it was 1.8 times.
- **The low point was April 2023,** when Black unemployment fell to 4.8%. The peak was 21.2% in January 1983.
- **Black Americans have been more likely than White Americans to have a job in only three months:** March 2023, December 2023 and February 2024, each time by less than one point.
- **Hispanic workers were hit hardest at the start of the pandemic.** Their rate reached 18.9% in April 2020, the highest since their figures start in 1973, against 16.9% for Black workers and 14.2% for White workers.

## Data

### data/monthly.csv

One row per month since January 1972. Rates are the percentage of people working or looking for work who have no job, aged 16 and over, seasonally adjusted.

- `total`, `white`, `black`, `hispanic`, `asian`: Hispanic starts in March 1973 and Asian in January 2003.
- `black_to_white_ratio`: the Black rate divided by the White rate.
- `white_men_20_and_over`, `white_women_20_and_over`, `black_men_20_and_over`, `black_women_20_and_over`: the rate for adults aged 20 and over.

### data/annual.csv

The average unemployment rate for each full year and group, and the Black-to-White ratio. They use the rates before seasonal adjustment, so Asian figures go back to 2000. For 2000 to 2002 that group also includes Pacific Islanders.

### data/employment.csv

The share of people aged 16 and over who have a job, by month and group, seasonally adjusted.

## Caveats

- **October 2025 is blank.** The survey wasn't held that month because of the federal government shutdown. The 2025 averages cover the other 11 months.
- **Groups overlap.** Hispanic people can be of any race, so most are also counted as White, Black or Asian. Since 2003 the race groups leave out anyone who reports more than one race.
- **Some people are not counted at all.** The survey leaves out people in prisons, nursing homes and other institutions, and those on active military duty. That matters when comparing groups, because imprisonment rates differ.
- **Smaller groups jump around.** These are survey estimates, so a one-month move in the Black, Hispanic or Asian rate may be noise.
- **Recent years get revised.** Each January the Bureau recalculates its seasonal adjustment for the past five years.
- **Early pandemic rates are too low.** Many people sent home in spring 2020 were recorded as employed. The true overall rate that April was perhaps five points higher than the published 14.8%.
- **Yearly averages can differ by 0.1** from the Bureau's own.

For the overall rate alone back to 1941, see [US Employment and Unemployment](https://datahub.io/core/employment-us).

## Source and licence

Source: US Bureau of Labor Statistics, [Current Population Survey](https://www.bls.gov/cps/), through its [public data API](https://www.bls.gov/developers/), retrieved 22 December 2026. The responses as downloaded are in [`archive/`](https://github.com/datasets/us-unemployment-by-race/tree/main/archive).

Licence: US public domain. The Bureau's site says what it publishes is in the public domain, apart from some photographs and illustrations, and asks to be cited as the source ([copyright information](https://www.bls.gov/opub/copyright-information.htm)). Its [API terms](https://www.bls.gov/developers/termsOfService.htm) ask for this notice: BLS.gov cannot vouch for the data or analyses derived from these data after the data have been retrieved from BLS.gov. Ratios and yearly averages were calculated by DataHub.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/us-unemployment-by-race/blob/main/.github/workflows/update.yml) asks for the recent years on the 11th and 20th of each month. The build stops if a group or month is missing, or if any month other than October 2025 is blank. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only, no key).
