# Dashboards

The team's two Tableau workbooks, as submitted in January 2025. Each is a packaged workbook (`.twbx`) with its data inside, saved in Tableau 2024.3. Open it in Tableau Desktop or the free Tableau Public desktop app.

| Workbook | Dashboards | Data inside |
|---|---|---|
| `kpi_and_customer_dashboards.twbx` | Dashboard 1 (customers), Dashboard 2 (KPIs), Dashboard 3 (purchasing habits) | `Order.csv` as delivered, `Budget.csv`, `Return.csv`, `Traffic.csv` |
| `home_product_basket_dashboards.twbx` | Home, Product Dashboard, Basket Dashboard | the team's `Order.csv` (with `Return` and `Region` added), `Customer.csv`, `Budget.csv`, `Traffic.csv` |

The layouts and formulas are unchanged, so every problem below is still in the files. The analysis in `notebooks/superstore_tw_analysis.ipynb` gives the corrected numbers, and `scripts/audit.py` measures each problem.

## What was changed for publication

- **Translated.** The KPI workbook had Chinese sheet names, field captions and customer-type labels. They are now in English: for example "Budget Efficiency", "Sales Achievement Rate", and the eight customer types from "Key Value" to "General Win-Back". The final workbook was already in English.
- **An unused data source removed.** The KPI workbook carried a leftover connection to a teammate's Snowflake account, with its server and user name. No sheet used it.
- **Sheet thumbnails removed.** They were stale previews with the old Chinese labels; Tableau rebuilds them on the next save.
- **Header logo removed.** The Home and Product dashboards showed the Deloitte logo in their header, and the Basket dashboard had an image object in the same place whose file was never packaged. All three are now blank objects of the same size, so nothing else on the dashboards moves, and the logo is no longer in the package. The back-arrow button's image is now `Image/back_arrow.png`.
- **Data folder renamed** from `Data/DeloiiteSupraStore_v2` to `Data/superstore_tw`.

These edits were made to the workbook XML and checked structurally: the XML parses, every data file and image it references is in the package, and no Chinese text or connection details remain. The edited files have not been opened in Tableau.

## Data model

Both workbooks use Tableau relationships on one data source ("Budget+"):

- `Order.csv` to `Budget.csv` on `YEAR([OrderDate]) = [Year]`
- `Order.csv` to `Traffic.csv` on `[OrderDate] = [Date]`
- KPI workbook only: `Order.csv` to `Return.csv` on `[OrderID]`
- Final workbook only: `Order.csv` to `Customer.csv` on `[CustomerID]`, and to a second copy of itself (`Order.csv1`) on `[OrderID] = [OrderID (Order.csv1)] AND [SubCategory] <= [SubCategory (Order.csv1)]`, which pairs every line with the lines of the same order for the basket view.

## The KPI and customer workbook

Dashboard 1 has the customer views: Customer Type (pie), FRM Score (customers by R, F and M score), FRM (customer detail), Customer Purchasing Habits and Basket. Dashboard 2 has the KPI tiles: Total Sales, Gross Profit, Gross Profit Margin, Average Order Value, Conversion Rate, Total Traffic, CLV, Return Rate and Budget Efficiency. Dashboard 3 repeats Customer Purchasing Habits. The other 14 of the 28 sheets are working sheets that appear on no dashboard.

| Field or view | Formula as built | Problem | Measured |
|---|---|---|---|
| Last Order Date, R | `{FIXED [OrderID]: MAX([OrderDate])}`; `DATEDIFF('day', [Last Order Date], TODAY())` | Fixed on the order, not the customer, so R is the age of each order. A customer's older and newer orders fall on different sides of the median. | 793 of 804 customers (98.6%) are placed in two Customer Types |
| R | `... TODAY()` | Counts to the day the workbook is opened, so R values drift. | The newest order shows R = 722 days on 22 Dec 2026 |
| R/F/M Score | `IF [F] >= {PERCENTILE([F], 0.8)} THEN '1' ...` | Table-scoped percentiles over order lines, not customers. | The F buckets hold 11% to 30% of customers instead of 20% each |
| Customer Type (pie) | wedge size `CNT([Customer Type])` | Counts order lines, not customers. | Slices are line shares |
| CLV | `[AOV] * [Average Purchase Frequency]` | Simplifies to `SUM([Sales]) / COUNTD([CustomerID])`: sales per customer, with no margin or customer lifetime. | 8,608 = sales per customer |
| Budget Efficiency | `SUM([Profit]) / SUM([Budget]) * 100` | Divides profit by a sales target. | 4.8% to 22.7% by year, with no clear meaning |
| Days Since Last IF THEN | days if under 365, else `-DATEDIFF(...)/365` | Mixes days and negative years in one measure. | 100 of 804 customers get negative values |
| No Discount to Discount Ratio | `COUNTD(IF [Discount] = 0 THEN [OrderID] END) / COUNTD([OrderID])` | Not the ratio its name describes: it is the share of orders with at least one full-price line. | 52.9%; orders entirely at full price are 41.0%, and full-price to discounted orders is 0.70 |
| High Volume, No Discount | `[Discount] = 0 AND [Quantity] > 50` | No order line has more than 14 units, so the condition is never true. Unused on the dashboards. | 0 lines |
| Basket, Basket 2 | `SubCategory` by `SubCategory (Order.csv1)` | Refer to the self-join copy `Order.csv1`, which this workbook's data model does not contain. The working basket view is in the final workbook. | n/a |
| Return Rate | `COUNTD([OrderID (Return.csv)]) / COUNTD([OrderID])` | Correct. | 5.88% |

## The final workbook

- **Home**: tiles for Sales, Profit and Order, the team's RFM scores (R, F, M), and the distribution of each.
- **Product Dashboard**: Sales Top 5, Profit Top 5, Return Top 3, Sales & Profit by Category, Return Profit Rate vs Category, Discount vs Profit.
- **Basket Dashboard**: the sub-category co-occurrence heatmap.

| Field or view | Formula as built | Problem | Measured |
|---|---|---|---|
| Return Rate (tooltip of Sales & Profit by Category) | `COUNTD([OrderID (Order.csv1)]) / COUNTD([OrderID])` | `OrderID (Order.csv1)` is the basket self-join's copy of the order ID, not a return, and every order matches itself. | 100% in all 33 year-by-category cells; the true rate is 5.88% (888 of 15,091 orders) |
| Order tile | `CNT(Order.csv)` | Counts rows, which are order lines. | 30,182, against 15,091 orders |
| R, F, M and their distributions | from `Customer.csv`; bars are `CNT([CustomerID])` of the order table | Recency is scored backwards (see below), F counts lines, and the bars count each customer once per order line. | The top F quintile is 17.5% of customers but 32.2% of the bar height |
| Return Profit Rate | `SUM(IF [Return] THEN [Profit] ELSE 0 END) / SUM([Profit])` | Divides by total profit, which is negative for three sub-categories, so the sign flips. | Bookcases -3.2% and Supplies -10.2% although their returned lines made money; Tables +5.9% although its returned lines lost money |
| Basket heatmap | `COUNTD([OrderID])` by `SubCategory` and `SubCategory (Order.csv1)` | Raw co-occurrence mostly measures how popular each sub-category is, and the diagonal counts orders paired with themselves. | Count vs product of popularities: r = 0.99. The ten darkest cells all have lift below 1 |

`Customer.csv`, the team's RFM table, scores recency in ascending order of days since the last order, so R = 5 marks the customers who bought *longest* ago. The standard segment table it is matched against reads R = 5 as the most recent. Every recency-based segment is therefore inverted: the 34 "Lost Customers" all bought within the last 32 days, and the 51 "Champions" had not bought for at least 109 days.
