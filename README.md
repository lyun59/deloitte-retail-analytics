# Retail Dashboards, Audited: KPIs, Customer Segments and Market Baskets for a Simulated Store

[![ci](https://github.com/lyun59/deloitte-retail-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/lyun59/deloitte-retail-analytics/actions/workflows/ci.yml)

Three Tableau dashboards for a simulated Taiwanese retailer: store KPIs, customer segments (RFM), and products with a market-basket view. They were built by a student team on 30,182 order lines from 2014-2024. Alongside them is a Python rebuild that checks every number the dashboards show.

This started as a team project in the NTHU Data Science Club's virtual project with Deloitte (autumn 2024 to January 2025). Teams of six to eight analysed a simulated retail dataset supplied by the organisers. Here I translate the team's work into English, re-run its calculations, measure what went wrong, and rebuild the analysis. The repository is not affiliated with or endorsed by Deloitte, and the data describes no real business.

What the audit found:

1. **The data is one sample dataset, three times over.** The order table is Tableau's public Sample Superstore with the US states renamed as Taiwanese cities. 2018-2020 is an exact copy of 2014-2016, and 2022-2024 is the 2024 edition of the same sample: 99.1% of the lines after 2017 repeat a 2014-2017 line. The dashboards' growth and budget figures are artefacts of this; sales were 192% of budget in 2021 and 37% in 2022.
2. **The customer segments run backwards.** The team's RFM table scored recency in ascending order of days, but the segment table it fed reads a high score as *recent*. All 34 "Lost Customers" had bought within the last 32 days; all 51 "Champions" had not bought for at least 109. Scoring recency the right way round, and counting orders rather than order lines, moves 691 of 804 customers to a different segment.
3. **Two headline KPIs were wrong by construction.** The final dashboard's return rate read 100% in every cell; the true rate is 5.9%. Its order count was the number of order lines (30,182, against 15,091 orders). The KPI workbook's customer types placed 98.6% of customers in two types at once.
4. **Discounts explain the losses.** Every discount of 30% or more loses money. Those lines are 13.9% of the total and lose 406,773, against 1.27 million earned by all other lines. Five cities discount every line they sell, and they are the only cities that lose money.
5. **Neither the basket view nor the return analysis finds a real pattern.** The basket heatmap's ten darkest cells are pairs of popular sub-categories, all bought together *less* often than chance (lift below 1). Returns rise with order size, but no sub-category, ship mode or customer segment is returned more often once order size is held fixed.

<p align="center"><img src="reports/figures/provenance.png" width="88%"></p>

## Results at a glance

**The dashboards as submitted, against the rebuilt numbers.** Every as-built figure is re-computed from the workbooks' formulas in [`scripts/audit.py`](scripts/audit.py) and stored in [`reports/results/audit.json`](reports/results/audit.json).

| | As built | Corrected |
|---|---:|---:|
| Orders (final dashboard tile) | 30,182 | 15,091 |
| Return rate (final dashboard) | 100% in all 33 cells | 5.9% (888 orders) |
| Customers in more than one Customer Type (KPI workbook) | 793 of 804 | 0 |
| Median days since last order, "Lost Customers" | 17 | 443 |
| Median days since last order, "Champions" | 193 | 31 |
| "CLV" | 8,608 | that is sales per customer, not lifetime value |
| Return Profit Rate, Bookcases | -3.2% | returned lines made +343 (the sign flips because total profit is negative) |
| Basket pairs bought together more often than chance (FDR 5%) | (not tested) | 0 of 136 |

**The store, measured on one copy of the data (2014-2017).** 5,009 orders from 793 customers. Sales 2.30 million, profit 286,397 (12.5% margin), 458.6 per order, 5.9% of orders returned (95% interval 5.3% to 6.6%). These ratios barely change from copy to copy, so the eleven-year totals describe the same business three times.

**Takeaways**

- **Check where the data comes from before analysing it.** The eleven years looked like a business history; tracing them took one comparison of yearly totals. Everything built on year-on-year change (growth, budget achievement, conversion trends) has to be read in that light, and statistical tests need one copy of the data. On all copies, 29 basket pairs look significant; on one copy, one does.
- **Decide the unit before counting.** A row is an order line, not an order and not a customer. The order tile, the return rate, the RFM frequency, the customer-type pie and the RFM histograms each counted the wrong unit.
- **Check a score's direction against the table it feeds.** One ascending sort inverted every recency-based segment, and nothing on the dashboard looked wrong.
- **Raw co-occurrence measures popularity.** Across the 136 pairs, the number of orders containing both items correlates 0.99 with the product of their popularities. Lift, with a multiple-testing correction, is the measure that removes it.

## Contents

1. [Data](#1-data)
2. [Auditing the dashboards](#2-auditing-the-dashboards)
3. [The rebuilt analysis](#3-the-rebuilt-analysis)
4. [The first dataset: a shopping center](#4-the-first-dataset-a-shopping-center)
5. [Exercises](#5-exercises)
6. [From the team project to this repository](#6-from-the-team-project-to-this-repository)
7. [Limitations](#7-limitations)
8. [Repository layout and reproduction](#8-repository-layout-and-reproduction)

## 1. Data

| | |
|---|---|
| Orders | 30,182 order lines in 15,091 orders from 804 customers, 3 January 2014 to 30 December 2024, in 22 Taiwanese cities and counties |
| Products | 1,862 product IDs in 3 categories and 17 sub-categories |
| Other tables | returned orders (888), annual budgets, daily site traffic, and the team's RFM table |
| Source | supplied by the organisers as a simulated case; [`data/README.md`](data/README.md) describes every file |

**Provenance.** The products, customers and amounts are those of Tableau's Sample Superstore, a public teaching dataset. Matching the 2024-edition lines to the public US file shows that each large city stands in for one US state: Taipei City for California, Kaohsiung City for Texas, and so on. `retail_analytics.data.line_source` labels every line:

| Lines dated | Source | Lines |
|---|---|---:|
| 2014-2017 | the classic Sample Superstore | 9,994 |
| 2018-2020, most of 2021 | the same lines moved forward four years, to the cent | 9,996 |
| rest of 2021, 2022-2024 | the 2024 edition of Sample Superstore | 10,192 |

The return flags were copied with the orders: a replayed order is returned exactly when its original was. The budget table repeats too (the budgets for 2019-2021 equal those for 2015-2017), and the site-traffic table appears to be derived from the orders: orders per visit stay between 0.94% and 1.01% in every year.

## 2. Auditing the dashboards

[`dashboards/README.md`](dashboards/README.md) lists both workbooks sheet by sheet, with every flawed formula and what it does to the numbers. The main problems:

**Customer segments.** The team's RFM table (`Customer.csv`) is reproduced exactly, for all 804 customers, by [`legacy.team_rfm_table`](src/retail_analytics/legacy.py). It scores R = days since the last order with ascending quintiles, so R = 5 marks the customers who bought *longest* ago. The standard 125-code segment table reads R = 5 as the most recent. The light dots below show the result: the segments are ordered from best to worst, and their recency runs the other way.

<p align="center"><img src="reports/figures/rfm_recency.png" width="88%"></p>

Fixing recency alone changes the segment of 643 customers. Also counting frequency in orders rather than order lines (a customer who buys five products in one visit has made one purchase) brings that to 691 of 804. The team's 51 Champions become At Risk (40) and Cannot Lose Them (11); its 34 Lost Customers become New Customers (20), Promising (11) and Potential Loyalists (3).

**The KPI workbook's Customer Type.** A second segmentation, inside Tableau, splits each RFM axis at its median. Its "last order date" is fixed on the order instead of the customer (`{FIXED [OrderID]: MAX([OrderDate])}`), so every order gets its own recency. As a result, 793 of 804 customers have their older orders in one type and their recent ones in another. The pie chart of types counts order lines, the score cut-offs are percentiles over lines (so the "quintiles" hold 11% to 33% of customers), and recency counts to `TODAY()`, so it drifts every day the workbook is opened.

**KPI tiles.**
- The final dashboard's **return rate** divides by the wrong field: `COUNTD([OrderID (Order.csv1)])` is the basket self-join's copy of the order ID, so every order "matches". It shows 100% in all 33 year-by-category cells. The KPI workbook computed it correctly at 5.9%.
- The **order** tile counts rows (30,182 order lines) instead of distinct orders (15,091).
- **CLV** is average order value times purchase frequency, which simplifies to sales per customer (8,608), with no margin and no customer lifetime.
- **Budget efficiency** divides profit by a sales target.
- **Days since last order** reports days under a year but *negative years* beyond, so 100 customers get negative values.
- The **"no discount to discount ratio"** is in fact the share of orders with at least one full-price line.

**Product views.** "Return Profit Rate" divides returned profit by total profit, so its sign flips for the three loss-making sub-categories. Bookcases and Supplies show negative rates although their returned lines made money; Tables shows a positive rate although its returned lines lost money. The R, F and M histograms count each customer once per order line, so the top frequency quintile (17.5% of customers) fills 32.2% of the bars.

## 3. The rebuilt analysis

[`notebooks/superstore_tw_analysis.ipynb`](notebooks/superstore_tw_analysis.ipynb) has the full analysis. Statistical tests use 2014-2017 only, one copy of the data.

**Customer segments.** Corrected RFM puts 82 customers in Champions, 105 in At Risk and 30 in Cannot Lose Them ([`reports/results/rfm_segments_corrected.csv`](reports/results/rfm_segments_corrected.csv)). At Risk and Cannot Lose Them are the retention targets: 135 customers with a quarter of all sales, whose last orders are months old (medians of 178 and 406 days).

**Discounts.** Margin falls as the discount deepens, and every level from 30% up loses money:

<p align="center"><img src="reports/figures/discount_margin.png" width="80%"></p>

Discounts are set by city, not by product. Five cities discount every line they sell: Hsinchu City, Tainan City, Kaohsiung City, Taoyuan City and Keelung City, the renamed Ohio, Illinois, Texas, Pennsylvania and Florida. They hold 23% of sales and lose 74,268 over 2014-2017, while the other cities earn 360,665. In those cities Binders (discounted 70-80%), Machines and Tables lose the most. Across the store, Tables, Bookcases and Supplies lose money. Supplies does so with almost no discounting: a handful of electric letter openers lose 6,205 between them.

**Returns.** The more lines an order has, the more often it comes back: 3.5% of single-line orders, 16.9% of orders with six or more lines. Any comparison between groups has to hold order size fixed. The test below shuffles the return flags only among orders of the same size, 4,000 times. No sub-category falls outside its range (smallest adjusted p-value 0.42), and neither ship mode (p = 0.45) nor customer segment (p = 0.74) matters. Region gives p = 0.03 (fewer returns in the South), which is weak evidence with three factors tested.

<p align="center"><img src="reports/figures/return_shares.png" width="80%"></p>

**Market basket.** 53% of orders contain a single sub-category. For each of the 136 pairs, the analysis computes support, confidence and lift, with a Fisher exact test and Benjamini-Hochberg correction. The ten most frequent pairs, the darkest cells of the dashboard's heatmap, all have lift between 0.78 and 0.98. Only one pair clears the 5% false-discovery threshold: Art with Binders, at lift 0.78, bought together *less* often than chance. The highest lifts come from pairs seen in a few orders (Fasteners with Machines: 8 orders, lift 1.66), and none of them is significant.

<p align="center"><img src="reports/figures/basket_lift.png" width="88%"></p>

**Recommendations.**
1. **Cap discounts at 20%** unless a promotion is shown to pay for itself. Start with the five cities that discount every line, and with Binders, Machines and Tables there.
2. **Target retention at the corrected At Risk and Cannot Lose Them segments**, not at the team's "Lost Customers", who were the most recent buyers.
3. **Monitor returns per line**, not per order. On this evidence, do not single out product lines.
4. **Do not build bundles from the heatmap.** The data shows no complementary sub-categories; a cross-sell test would need a single, non-duplicated order history.

## 4. The first dataset: a shopping center

Before the store data, the project's first dataset described a simulated department store. It has 200 counters run by 100 vendors on five floors, 10,000 members, and 3,965,328 transactions from 2022 to 2024. The team's exploratory analysis profiled each table on its own and found every split flat. [`notebooks/shopping_center_eda.ipynb`](notebooks/shopping_center_eda.ipynb) keeps that profile and confirms it with tests (all p > 0.6). It then looks across the tables:

- **Traffic is seasonal.** December runs at 2.3 times February, weekends about a third above weekdays, and the nine busiest days are 25 November, 24 December and 25 December of each of the three years.
- **Counter revenue is set by two attributes.** Counter size fixes the number of transactions, and international vendors sell at 1.5 times the domestic average ticket. Together the two explain 99.98% of the variance in counter revenue. Rent and commission follow the same two attributes.
- **The membership data does not hold together.** All 1,000 inactive members keep buying, 21% of member purchases are dated before the member joined, and the four tiers spend identically.

<p align="center"><img src="reports/figures/mall_counter_revenue.png" width="80%"></p>

## 5. Exercises

Practice work from the club's course during the project, translated and corrected ([`exercises/`](exercises/)):

| Exercise | What was fixed |
|---|---|
| [Exploratory analysis in R](exercises/r_eda/superstore_eda.md) on the 2024 edition of Sample Superstore | `as.Date()` without a format read "1/7/2021" as the year 1. 72% of shipping times came out missing, and most of the rest were wrong. Axis limits silently dropped 65 rows. |
| [Tableau basics](exercises/tableau_basics/) | Packaged with its data; the original pointed at an absolute path and a deleted temporary extract |
| [Tidy data in pandas](exercises/tidy_data/tidy_data.ipynb): Pew, WHO tuberculosis, TWSE prices | Overlapping age groups that double-counted children; a total kept as an identifier; the stock data's period (2011-2015, not 2012-2017) |
| [Telecom churn schema](exercises/sql_schema/) | Foreign keys pointed the wrong way, so a zip code could hold only one customer; corrected schema tested in SQLite |

## 6. From the team project to this repository

| | Team project (January 2025) | This repository |
|---|---|---|
| Language | Chinese labels, sheet names and comments | English throughout |
| Data checks | none | provenance traced; duplicated years kept out of every test |
| RFM | recency scored backwards, frequency in order lines | recency 5 = most recent, frequency in orders |
| Customer types | one per order line, cut-offs over lines | one per customer, medians over customers |
| KPIs | order lines counted as orders; final return rate 100% | orders and customers counted as such; return rate with an interval |
| Discounts | discount vs profit by sub-category | margin by discount level, city discount policy |
| Returns | return counts and a return-profit ratio | rates by order size, size-stratified permutation tests |
| Basket | co-occurrence heatmap | lift, Fisher tests, false-discovery control, one copy of the data |
| Code | Tableau workbooks and notebooks | Python package, audit script, unit tests, CI |
| Workbooks | contained a teammate's Snowflake server and user name | unused connection removed, paths relative |

## 7. Limitations

- **Simulated data.** The patterns are properties of how the data was made, not of shoppers. The city discount policy comes from the Sample Superstore's construction, and the shopping-center regularities are its generator's rules. The analysis demonstrates methods and checks; it does not describe a market.
- **Associations, not effects.** Deep discounts go with losses, but this data cannot show what would happen without them. A discount cap should be tested on a holdout of stores or customers before it is rolled out.
- **Small samples for testing.** One copy of the data has 5,009 orders and 296 returns, so the return tests can detect only sizeable differences between sub-categories.
- **Conventions in the segmentation.** RFM quintiles and the 125-code segment table are common conventions, not estimates. Segment boundaries are arbitrary, and customers near them move with small changes in the data.
- **Workbooks not reopened.** The published `.twbx` files were edited as XML (translation, the removed connection, relative paths) and validated structurally, not reopened in Tableau.

## 8. Repository layout and reproduction

```
├── Makefile                          make all: audit → notebooks → exercises
├── src/retail_analytics/
│   ├── data.py                       loaders; the source of each order line
│   ├── kpis.py                       KPIs on the right unit (orders, customers)
│   ├── rfm.py                        RFM values, quintile scores, segment table, eight customer types
│   ├── basket.py                     support, confidence, lift, Fisher tests with FDR control
│   ├── returns.py                    return rates by order size, size-stratified permutation tests
│   ├── legacy.py                     the team's formulas as submitted (audit only)
│   ├── stats.py                      Wilson intervals, Benjamini-Hochberg q-values
│   └── plots.py                      figures
├── scripts/audit.py                  §2: every as-built number, into reports/results/audit.json
├── notebooks/
│   ├── superstore_tw_analysis.ipynb  §1, §3: provenance and the rebuilt analysis
│   └── shopping_center_eda.ipynb     §4: the first dataset
├── dashboards/                       the two Tableau workbooks, with a sheet-by-sheet audit
├── exercises/                        §5: R, Tableau, pandas and SQL practice
├── data/                             all inputs (data/README.md)
├── tests/                            unit tests on hand-checked examples and on the real data
└── reports/
    ├── results/                      every number in this README (csv and json)
    └── figures/
```

Requires Python ≥ 3.11. R with `rmarkdown`, `ggplot2` and `GGally` is needed only for the R exercise.

```bash
make setup      # virtual environment in .venv, installs the package with notebook and test tools
make all        # audit, both notebooks and the exercises (about a minute)
make test       # unit tests
make lint       # ruff
```

## Background

Course: NTHU Data Science Club, autumn 2024, virtual project with Deloitte, team project. The team's original files are not included, apart from the data and the two workbooks, which are published in translated form. [`src/retail_analytics/legacy.py`](src/retail_analytics/legacy.py) reproduces the dashboards' calculations, and [`dashboards/README.md`](dashboards/README.md) quotes each formula.

Related: [markowitz-portfolio-backtest](https://github.com/lyun59/markowitz-portfolio-backtest) and [coffee-quality-drivers](https://github.com/lyun59/coffee-quality-drivers) audit other course projects the same way.

## License

Code is licensed under the [MIT License](LICENSE). The data in `data/` is simulated case data from the project organisers and public teaching datasets (Tableau's Sample Superstore, the Pew and WHO tables from Wickham's "Tidy Data", Taiwan Stock Exchange prices), included for reproducibility; it is not covered by the code license.
