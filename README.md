# SupplyIQ · Supply Chain Analytics

Explore weekly Walmart sales across 45 stores from February 2010 to October 2012. The dashboard uses the bundled XGBoost model to estimate sales for a selected store and week.

![SupplyIQ dashboard showing sales, trends, and store rankings](images/Overview.png)

## Run locally

From the repository root, run the following commands in a Python environment.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Explore the dashboard

- **Overview** shows total sales, average sales per store per week, top stores, and the share of sales recorded in each year.
- **Store Analysis** shows one store’s sales history and its ten most recent records in the selected period.
- **Forecasting** estimates weekly sales from the original nine model inputs. Select a month and week of year that describe the same period.
- **Model Insights** shows feature importance and the recorded XGBoost and Random Forest comparison.

The trend line sums sales across the selected stores for each week or month. The dashed line marks the average of those totals. Monthly totals include only weeks in the selected range. The first and last years have partial coverage.

**Export CSV** downloads the displayed reporting period and store selection. On Model Insights it downloads the full processed dataset.

[Live demo](https://supply-chain-analytics-dashboard-wvnulyhjcuy9zrjgszskdv.streamlit.app/) · [GitHub repository](https://github.com/arshakroshan12/supply-chain-analytics-dashboard)

The bundled Inter typeface is distributed under the [SIL Open Font License](assets/inter-LICENSE.txt).
