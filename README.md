# Global Sustainable Energy: Descriptive Statistical Analysis

How do access to electricity and the use of renewable energy differ across the world's countries, and how did they change between 2000 and 2019? This project answers those questions with **descriptive statistics** in **Excel**, using live formulas and charts. A **Python** script reproduces every number in the report as an independent check.

> Integrated Project for the *Quantitative Analysis* module, Postgraduate Diploma in Business Analytics, Atlantic Technological University (ATU), 2026.

![Renewable share vs electricity access](figures/fig4_scatter_renewable_vs_access.png)

## Questions

1. How are electricity access and the renewable share of energy distributed across countries in 2019?
2. How do these two measures relate to each other, to national income and to geography?
3. How did they change between 2000 and 2019?

## Data

**Global Data on Sustainable Energy (2000–2020)**, a public dataset on Kaggle that combines country-level indicators from international agencies: 3,649 rows, 21 variables and 176 countries. Each row is one country in one year.

The analysis uses **2019** (175 countries) as its cross-section, because the 2020 data is almost empty.

### Data quality: 7 problems found and documented

| Problem | Treatment |
|---|---|
| 2020 almost empty (99.4% of renewables and 100% of CO₂ missing) | Used 2019 as the analysis year |
| Tuvalu shows 0 kWh of energy in every year | Treated as missing |
| 8 countries without GDP | Kept as missing; income groups cover 161 of 175 countries |
| Population density stored as text | Converted to a number in Excel |
| Countries with missing years | Yearly averages use the countries with data in each year |
| Bhutan shows 100.00001% low-carbon electricity | Rounding error, read as 100% |
| Two variables with more than 55% missing | Excluded |

The raw data stays unchanged in the `Raw_data` sheet, so every fix can be traced.

## Key findings

- **The data is skewed, so the median describes the typical country better than the mean.** Median electricity access is 99.8% (mean 84.8%), and 80 countries have full access.
- **The renewable share falls as countries get richer.** Its median drops from 73.0% in the poorest income quartile to 12.3% in the richest. Of the 36 countries with 60% or more renewables, 25 are in the poorest group.
- **Access and renewables move in opposite directions** (r = −0.71). The regression line is *renewables = 96.7 − 0.77 × access*, with r² = 0.50. This is an association, not a cause.
- **Pearson's r alone was misleading for income and access** (r = 0.39). The contingency table shows a strong, non-linear link: 100% of the richest countries have universal access, compared with 4.9% of the poorest.
- **From 2000 to 2019, average electricity access rose from 73.1% to 84.8%.** Over the same period, the renewable share of final energy fell from 34.5% to 31.3%, while renewables in electricity rose from 19.2% to 27.7%. A likely reason is that poorer countries move away from traditional biomass as they gain electricity.
- **China and the USA produce 52% of total CO₂ emissions**, and the top 10 emitters produce 75%.

| | |
|---|---|
| ![Distribution](figures/fig1_renewable_share_distribution.png) | ![Trends](figures/fig3_trends_2000_2019.png) |
| ![Box plot by income](figures/fig5_boxplot_renewable_by_income.png) | ![Access by income](figures/fig6_conditional_access_by_income.png) |

## Methods

Data quality checks · measures of central tendency and dispersion (mean, median, SD, IQR, CV) · skewness and kurtosis · frequency tables, histogram and ogive · z-scores, the empirical rule and IQR fences for outliers · five-number summary and box plots · time trends · Pearson correlation and simple linear regression · contingency tables and conditional probabilities

## Repository structure

```
├── report/Global_Sustainable_Energy_Descriptive_Analysis.pdf   # 12-page report
├── excel/Integrated_Project_Workings.xlsx                      # all calculations, live formulas and charts
├── analysis_and_figures.py                                     # Python cross-check of every number + figures
├── data/global-data-on-sustainable-energy.csv                  # source data (Kaggle)
└── figures/                                                    # charts produced by the script
```

## How to run the Python check

```bash
pip install pandas numpy matplotlib
python analysis_and_figures.py data/global-data-on-sustainable-energy.csv
```

The results are written to an `output/` folder (`results.json`, cleaned CSVs and PNG figures).

## Limitations

- Each country counts equally, so Tuvalu weighs the same as China.
- There is no population column, so results can't be population-weighted.
- Income groups are quartiles of GDP per capita, not the official World Bank classification.
- The results show associations, not causes.

## Skills shown

Excel (advanced formulas, descriptive statistics, charts) · Python (pandas, NumPy, Matplotlib) · data cleaning and data quality documentation · statistical reasoning · clear reporting of findings and limitations

---
**Author:** Hebert Frangiotti, Business & Data Analyst, Cork, Ireland
