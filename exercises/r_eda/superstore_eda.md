Sample Superstore (2024 edition): exploratory analysis in R
================
Doris Lee
Written 7 November 2024, revised December 2026

- [Data](#data)
- [Categorical variables](#categorical-variables)
- [Category vs segment](#category-vs-segment)
- [Region vs sales, discount and
  profit](#region-vs-sales-discount-and-profit)
- [Ship mode vs region](#ship-mode-vs-region)
- [Sub-category vs ship mode](#sub-category-vs-ship-mode)
- [Sales vs discount vs profit](#sales-vs-discount-vs-profit)
- [Days to ship](#days-to-ship)
- [What was fixed](#what-was-fixed)

An early exercise from the project: a first look in R at the 2024
edition of Tableau’s Sample Superstore, before the team received its own
dataset. The sections follow the original notebook, translated. Three
mistakes are fixed, and each fix is shown next to the original
behaviour; [What was fixed](#what-was-fixed) lists them.

## Data

The file is kept in `data/exercises/`. The original read it from an
absolute path on one laptop.

``` r
library(dplyr)
library(ggplot2)
library(knitr)

df <- read.csv("../../data/exercises/superstore_us_2024.csv")
dim(df)
```

    ## [1] 10194    21

``` r
summary(df[c("Sales", "Quantity", "Discount", "Profit")])
```

    ##      Sales              Quantity         Discount          Profit         
    ##  Min.   :    0.444   Min.   : 1.000   Min.   :0.0000   Min.   :-6599.978  
    ##  1st Qu.:   17.220   1st Qu.: 2.000   1st Qu.:0.0000   1st Qu.:    1.761  
    ##  Median :   53.910   Median : 3.000   Median :0.2000   Median :    8.690  
    ##  Mean   :  228.226   Mean   : 3.792   Mean   :0.1554   Mean   :   28.673  
    ##  3rd Qu.:  209.500   3rd Qu.: 5.000   3rd Qu.:0.2000   3rd Qu.:   29.298  
    ##  Max.   :22638.480   Max.   :14.000   Max.   :0.8000   Max.   : 8399.976

## Categorical variables

``` r
categorical_vars <- c("Ship.Mode", "Segment", "Country.Region", "Region", "Category", "Sub.Category")

category_summary <- lapply(categorical_vars, function(var) {
  data.frame(
    Variable = var,
    Category = names(table(df[[var]])),
    Count = as.numeric(table(df[[var]]))
  )
}) %>%
  bind_rows() %>%
  arrange(Variable)

kable(category_summary)
```

| Variable       | Category        | Count |
|:---------------|:----------------|------:|
| Category       | Furniture       |  2201 |
| Category       | Office Supplies |  6128 |
| Category       | Technology      |  1865 |
| Country.Region | Canada          |   200 |
| Country.Region | United States   |  9994 |
| Region         | Central         |  2335 |
| Region         | East            |  2986 |
| Region         | South           |  1620 |
| Region         | West            |  3253 |
| Segment        | Consumer        |  5281 |
| Segment        | Corporate       |  3090 |
| Segment        | Home Office     |  1823 |
| Ship.Mode      | First Class     |  1548 |
| Ship.Mode      | Same Day        |   547 |
| Ship.Mode      | Second Class    |  1979 |
| Ship.Mode      | Standard Class  |  6120 |
| Sub.Category   | Accessories     |   775 |
| Sub.Category   | Appliances      |   474 |
| Sub.Category   | Art             |   821 |
| Sub.Category   | Binders         |  1548 |
| Sub.Category   | Bookcases       |   232 |
| Sub.Category   | Chairs          |   634 |
| Sub.Category   | Copiers         |    70 |
| Sub.Category   | Envelopes       |   256 |
| Sub.Category   | Fasteners       |   229 |
| Sub.Category   | Furnishings     |  1009 |
| Sub.Category   | Labels          |   368 |
| Sub.Category   | Machines        |   117 |
| Sub.Category   | Paper           |  1384 |
| Sub.Category   | Phones          |   903 |
| Sub.Category   | Storage         |   856 |
| Sub.Category   | Supplies        |   192 |
| Sub.Category   | Tables          |   326 |

## Category vs segment

``` r
ggplot(df, aes(x = Category, fill = Segment)) +
  geom_bar(position = "stack", width = 0.6) +
  scale_fill_manual(values = palette) +
  labs(title = "Order lines by category and customer segment", x = NULL, y = "Order lines") +
  theme_minimal()
```

![](figures/category-segment-1.png)<!-- -->

## Region vs sales, discount and profit

Profit has a meaningful zero, so it gets a diverging scale centred on 0:
red for losses, blue for profits, grey near zero. Colours are capped at
±1,000 so that a few extreme lines do not wash out the rest.

``` r
ggplot(df, aes(x = Region, y = Sales, size = Discount, colour = Profit)) +
  geom_jitter(width = 0.25, height = 0, alpha = 0.6) +
  scale_size_continuous(name = "Discount", range = c(0.5, 5)) +
  scale_colour_gradient2(
    name = "Profit", low = "#ec4647", mid = "#d9d9d9", high = "#257de0", midpoint = 0,
    limits = c(-1000, 1000), oob = scales::squish
  ) +
  scale_y_log10(labels = scales::comma) +
  labs(title = "Sales of each order line by region", subtitle = "Sales on a log scale; size shows the discount, colour the profit", x = NULL, y = "Sales") +
  theme_minimal()
```

![](figures/region-sales-1.png)<!-- -->

A table says the same more precisely: the Central region gives the
deepest discounts and earns the thinnest margin.

``` r
df %>%
  group_by(Region) %>%
  summarise(lines = n(), sales = sum(Sales), profit = sum(Profit), mean_discount = mean(Discount)) %>%
  mutate(margin = profit / sales) %>%
  kable(digits = 3, format.args = list(big.mark = ","))
```

| Region  | lines |     sales |     profit | mean_discount | margin |
|:--------|------:|----------:|-----------:|--------------:|-------:|
| Central | 2,335 | 503,170.7 |  39,865.31 |         0.241 |  0.079 |
| East    | 2,986 | 691,828.2 |  94,883.26 |         0.143 |  0.137 |
| South   | 1,620 | 391,721.9 |  46,749.43 |         0.147 |  0.119 |
| West    | 3,253 | 739,813.6 | 110,798.82 |         0.109 |  0.150 |

## Ship mode vs region

``` r
ggplot(df, aes(x = Region, fill = Ship.Mode)) +
  geom_bar(position = "dodge", width = 0.7) +
  scale_fill_manual(values = palette, name = "Ship mode") +
  labs(title = "Order lines by region and ship mode", x = NULL, y = "Order lines") +
  theme_minimal()
```

![](figures/shipmode-region-1.png)<!-- -->

## Sub-category vs ship mode

``` r
ggplot(df, aes(x = Sub.Category, fill = Ship.Mode)) +
  geom_bar(position = "fill", width = 0.7) +
  scale_fill_manual(values = palette, name = "Ship mode") +
  scale_y_continuous(labels = scales::percent) +
  labs(title = "Ship mode mix within each sub-category", x = NULL, y = "Share of order lines") +
  theme_minimal() +
  theme(axis.text.x = element_text(angle = 45, hjust = 1))
```

![](figures/subcategory-shipmode-1.png)<!-- -->

## Sales vs discount vs profit

``` r
library(GGally)
ggpairs(df, columns = c("Sales", "Discount", "Profit"), title = "Sales, discount and profit")
```

![](figures/pairs-1.png)<!-- -->

Sales and profit move together (r = 0.48). Discount and profit move
apart (r = -0.22): deeper discounts go with lower profit.

## Days to ship

The original computed shipping time as
`as.Date(df$Ship.Date) - as.Date(df$Order.Date)`. The dates in this file
are written month/day/year, and `as.Date` without a format tries
year-month-day, so “1/7/2021” becomes 20 July of the year 1:

``` r
head(df$Order.Date, 3)
```

    ## [1] "1/3/2021" "1/4/2021" "1/4/2021"

``` r
as.Date("1/7/2021")
```

    ## [1] "0001-07-20"

``` r
as.Date("1/7/2021", format = "%m/%d/%Y")
```

    ## [1] "2021-01-07"

The original therefore produced mostly missing values, and the rest were
wrong:

``` r
original <- as.numeric(as.Date(df$Ship.Date) - as.Date(df$Order.Date))

df$Order.Date <- as.Date(df$Order.Date, format = "%m/%d/%Y")
df$Ship.Date <- as.Date(df$Ship.Date, format = "%m/%d/%Y")
df$Ship_Days <- as.numeric(df$Ship.Date - df$Order.Date)

c(
  rows = nrow(df),
  missing_in_original = sum(is.na(original)),
  original_equal_to_correct = sum(original == df$Ship_Days, na.rm = TRUE)
)
```

    ##                      rows       missing_in_original original_equal_to_correct 
    ##                     10194                      7385                       229

``` r
range(original, na.rm = TRUE)
```

    ## [1]   0 214

``` r
range(df$Ship_Days)
```

    ## [1]  0 11

``` r
df %>%
  group_by(Ship.Mode) %>%
  summarise(lines = n(), mean_days = mean(Ship_Days), min_days = min(Ship_Days), max_days = max(Ship_Days)) %>%
  arrange(mean_days) %>%
  kable(digits = 2)
```

| Ship.Mode      | lines | mean_days | min_days | max_days |
|:---------------|------:|----------:|---------:|---------:|
| Same Day       |   547 |      0.04 |        0 |        1 |
| First Class    |  1548 |      2.18 |        1 |        4 |
| Second Class   |  1979 |      3.24 |        1 |        5 |
| Standard Class |  6120 |      5.00 |        3 |       11 |

The original plot also set
`scale_y_continuous(limits = c(-1000, 1000))`. In ggplot2 that removes
every point outside the limits before drawing, with only a warning; here
65 lines. `coord_cartesian()` zooms the view and keeps all the data.

``` r
ggplot(df, aes(x = Ship_Days, y = Profit)) +
  geom_jitter(width = 0.15, height = 0, alpha = 0.25, size = 1, colour = "#257de0") +
  coord_cartesian(ylim = c(-1000, 1000)) +
  scale_x_continuous(breaks = 0:11) +
  labs(
    title = "Days to ship vs profit",
    subtitle = paste0("View limited to profits between -1,000 and 1,000 (", sum(abs(df$Profit) > 1000), " lines lie outside)"),
    x = "Days to ship", y = "Profit"
  ) +
  theme_minimal()
```

![](figures/ship-days-profit-1.png)<!-- -->

Shipping time depends on the ship mode (table above) and shows no
relation to profit (r = -0.004).

## What was fixed

1.  **Dates.** `as.Date()` now gets the file’s format, `"%m/%d/%Y"`.
    Before, 7385 of 10194 shipping times were missing and only 229 of
    the rest were right. Correct shipping times run from 0 to 11 days,
    not up to 214.
2.  **Axis limits.** `coord_cartesian()` replaces
    `scale_y_continuous(limits = ...)`, which silently dropped 65 lines.
3.  **Profit colours.** A diverging scale centred on zero replaces the
    blue-to-red gradient, which coloured break-even lines an arbitrary
    purple.

Also changed: the absolute file path is now relative to the repository,
the author field shows a name instead of a student number, and the
comments are in English.
