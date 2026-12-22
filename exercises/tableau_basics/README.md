# Tableau basics

A practice workbook built on the 2024 edition of Sample Superstore (the US file in `data/exercises/`) while learning Tableau, before the team's own dataset arrived.

| Sheet | View |
|---|---|
| Sheet 1 | Sales by region and ship year, coloured by profit |
| Sheet 2 | Share of sales by category (pie) |
| Sheet 3 | Sales by month, one line per customer segment |
| Sheet 4 | Profit by category and sub-category, coloured by region, with a region filter |
| Sheet 5 | Sales by year, quarter and month (drill-down) |
| Sheet 6 | Profit by region and category (heatmap) |

`Dashboard 1` and `Story 1` combine them.

**Changes for publication.** The original `.twb` read the CSV from an absolute path on one laptop, through an extract saved in a temporary folder, so it could not open anywhere else. `superstore_practice.twbx` packages the CSV with the workbook, points to it by a relative path, and uses a live connection instead of the missing extract. The sheets themselves are unchanged. The edited file was checked structurally (the XML parses and the data file it references is in the package) but has not been opened in Tableau.
