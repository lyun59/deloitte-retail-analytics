# Data

All data here is simulated or public teaching data. None of it describes a real business or real customers.

## `superstore_tw/`: the dashboards' dataset (project version 2)

Supplied by the organisers as a fictional Taiwanese retailer. Section 1 of [`notebooks/superstore_tw_analysis.ipynb`](../notebooks/superstore_tw_analysis.ipynb) shows where it comes from. It is Tableau's Sample Superstore with the US states renamed as Taiwanese cities, followed by a copy of 2014-2017 moved forward four years and by the 2024 edition of the same sample.

| File | Rows | Contents |
|---|---:|---|
| `orders.csv` | 30,182 | One row per order line, 2014-2024: `OrderID`, `OrderDate`, `ShipDate`, `ShipMode`, `CustomerID`, `CustomerName`, `Segment`, `City`, `ProductID`, `Category`, `SubCategory`, `ProductName`, `Sales`, `Quantity`, `Discount`, `Profit`. As delivered (the team's copy added `Return` and `Region`; `retail_analytics.data.load_orders` derives both). |
| `returns.csv` | 1,896 | One row per returned order line; 888 distinct orders |
| `budget.csv` | 11 | Annual budget (a sales target), 2014-2024 |
| `traffic.csv` | 4,018 | Daily site visits, 1 January 2014 to 31 December 2024 |
| `customer_rfm_team.csv` | 804 | The team's RFM table (`Customer.csv` in the dashboards): R, F and M values, their 1-5 scores, the RFM code and the segment |

## `shopping_center/`: the first dataset (project version 1)

A simulated department store, supplied by the organisers, analysed in [`notebooks/shopping_center_eda.ipynb`](../notebooks/shopping_center_eda.ipynb). Vendor and counter names use real brand names, but the data is synthetic.

| File | Rows | Contents |
|---|---:|---|
| `sales.csv.gz` | 3,965,328 | Transactions, 2022-2024: date, counter, member (missing for one in five), amount, payment method. The original 199 MB CSV, gzipped |
| `counters.csv` | 200 | Counter, vendor, floor, sub-category, size (S/M/L) and base rent |
| `vendors.csv` | 100 | International or domestic, contract dates, payment terms, commission rate |
| `members.csv` | 10,000 | Tier, join date, gender, age group, active flag |
| `floors.csv`, `categories.csv`, `subcategories.csv` | 5, 7, 28 | Lookup tables |

## `exercises/`: data for the practice exercises

| File | Source |
|---|---|
| `superstore_us_2024.csv` | Tableau's Sample Superstore, 2024 edition: 10,194 order lines in the US and Canada |
| `pew.txt` | Pew Research Center survey of religion and income, in the untidy layout used by Wickham's "Tidy Data" paper |
| `tb.csv` | WHO tuberculosis case counts by country, year, sex and age, 1980-2008, in the layout used by the same paper |
| `twse_prices_2011_2015.csv` | Daily open and close prices of 48 large Taiwan Stock Exchange securities, 3 January 2011 to 31 December 2015. Converted from Big5 to UTF-8, with security names in English |
| `twse_securities.csv` | Code and English name of the 48 securities |
