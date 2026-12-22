# Exercises

Practice work from the club's course during the project (autumn 2024), kept for completeness. Each one is translated and corrected where it went wrong, and each folder explains what changed.

| Folder | Tool | What it is | What was fixed |
|---|---|---|---|
| [`r_eda/`](r_eda/superstore_eda.md) | R, ggplot2 | A first look at the 2024 edition of Sample Superstore | Dates parsed with the file's format (the original lost 72% of shipping times and got most of the rest wrong); axis limits that silently dropped 65 rows; a diverging colour scale for profit |
| [`tableau_basics/`](tableau_basics/) | Tableau | Six practice sheets, a dashboard and a story on the same data | Packaged with its data so it opens anywhere: relative file path, live connection instead of a temporary extract |
| [`tidy_data/`](tidy_data/tidy_data.ipynb) | Python, pandas | Reshaping three untidy tables (Pew survey, WHO tuberculosis counts, Taiwan Stock Exchange prices) | Overlapping age groups that double-counted children; a total stored as an identifier; the stock data's period (2011-2015, not 2012-2017); dates left as text |
| [`sql_schema/`](sql_schema/) | MySQL Workbench, SQL | A schema for a telecom churn dataset | Foreign keys pointing the wrong way, so a zip code could hold only one customer; tested in SQLite |
