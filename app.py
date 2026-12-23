import streamlit as st
import pandas as pd
import joblib

import dashboard as ui

st.set_page_config(
    page_title="SupplyIQ · Supply Chain Analytics",
    page_icon=ui.ASSETS / "mark.svg",
    layout="wide",
)

# LOAD DATA & MODEL
df = pd.read_csv("walmart_processed.csv")
model = joblib.load("xgboost_model.pkl")

page = ui.navigation(df)

if page == "Overview":
    df = ui.report_header(
        df,
        "Supply chain overview",
        "Sales performance across all Walmart stores.",
        "overview_dates",
    )

    total_sales = df["Weekly_Sales"].sum()
    avg_sales = df["Weekly_Sales"].mean()
    best_store = df.groupby("Store")["Weekly_Sales"].sum().idxmax()
    num_stores = df["Store"].nunique()
    sales_trend = df.groupby("Date")["Weekly_Sales"].sum()

    best_sales = df.loc[df.Store == best_store, "Weekly_Sales"].sum()
    ui.metrics(
        [
            (
                "money",
                "blue",
                "Total sales",
                f"${total_sales:,.0f}",
                f"Across {len(sales_trend)} reporting weeks",
            ),
            (
                "Forecasting",
                "green",
                "Avg. weekly sales",
                f"${avg_sales:,.0f}",
                "Per store, per week",
            ),
            (
                "trophy",
                "amber",
                "Top store",
                f"Store {int(best_store)}",
                f"${best_sales:,.0f} in sales",
            ),
            ("Store Analysis", "violet", "Stores", num_stores, f"{len(df):,} weekly records"),
        ]
    )
    ui.trend(sales_trend)
    ui.breakdown(df)

elif page == "Store Analysis":
    with st.container(key="store_picker"):
        selected_store = st.selectbox(
            "Select Store",
            sorted(df["Store"].unique()),
            format_func=lambda value: f"Store {value}",
            label_visibility="collapsed",
        )
    store_data = df[df["Store"] == selected_store]
    store_data = ui.report_header(
        store_data,
        "Store analysis",
        "Explore sales and weekly records for one store.",
        "store_dates",
    )
    store_sales = store_data["Weekly_Sales"].sum()
    store_trend = store_data.groupby("Date")["Weekly_Sales"].sum()
    peak = pd.Timestamp(store_trend.idxmax()).strftime("%b %d, %Y")
    ui.metrics(
        [
            ("money", "blue", "Total sales", f"${store_sales:,.0f}", f"Store {selected_store}"),
            (
                "Forecasting",
                "green",
                "Avg. weekly sales",
                f"${store_trend.mean():,.0f}",
                "Across selected weeks",
            ),
            ("trophy", "amber", "Best week", f"${store_trend.max():,.0f}", f"Week of {peak}"),
            (
                "calendar",
                "violet",
                "Reporting weeks",
                len(store_trend),
                f"{int(store_data.Holiday_Flag.sum())} holiday weeks",
            ),
        ]
    )
    ui.trend(store_trend)
    with st.container(border=True):
        ui.section(
            "Recent records",
            f"Last {min(len(store_data), 10)} weekly records for Store {selected_store}",
        )
        st.dataframe(
            store_data.tail(10),
            use_container_width=True,
            hide_index=True,
            column_config={
                "Weekly_Sales": st.column_config.NumberColumn("Weekly sales", format="dollar"),
                "Fuel_Price": "Fuel price",
                "Holiday_Flag": "Holiday week",
            },
        )

elif page == "Forecasting":
    ui.title("Sales forecasting", "Estimate weekly sales for a store using the XGBoost model.")
    with st.container(border=True):
        ui.section("Store and period")
        a, b, c = st.columns(3)
        store = a.number_input("Store", min_value=1, max_value=45, value=20)
        holiday = b.selectbox(
            "Holiday week", [0, 1], format_func=lambda value: "Yes" if value else "No"
        )
        year = c.selectbox("Year", [2010, 2011, 2012])
        a, b = st.columns(2)
        month = a.slider("Month", 1, 12, 6)
        week = b.slider("Week of year", 1, 52, 25)
    with st.container(border=True):
        ui.section("Local conditions")
        a, b = st.columns(2)
        temp = a.slider("Temperature (°F)", 0.0, 100.0, 60.0)
        fuel = b.slider("Fuel price ($)", 2.0, 5.0, 3.5)
        cpi = a.slider("Consumer price index", 120.0, 230.0, 180.0)
        unemployment = b.slider("Unemployment (%)", 3.0, 15.0, 8.0)
    if st.button("Predict weekly sales", icon=":material/trending_up:", type="primary"):
        input_data = pd.DataFrame(
            {
                "Store": [store],
                "Holiday_Flag": [holiday],
                "Temperature": [temp],
                "Fuel_Price": [fuel],
                "CPI": [cpi],
                "Unemployment": [unemployment],
                "Year": [year],
                "Month": [month],
                "Week": [week],
            }
        )

        prediction = model.predict(input_data)[0]
        with st.container(border=True, key="prediction"):
            ui.section(f"Store {store} · Week {week}, {year}")
            st.metric("Predicted weekly sales", f"${prediction:,.0f}")

elif page == "Model Insights":
    left, right = st.columns([5, 1], vertical_alignment="center")
    with left:
        ui.title(
            "Model insights", "See which inputs influence XGBoost and compare model performance."
        )
    with right:
        ui.download(df)
    feature_names = [
        "Store",
        "Holiday_Flag",
        "Temperature",
        "Fuel_Price",
        "CPI",
        "Unemployment",
        "Year",
        "Month",
        "Week",
    ]

    importance_df = pd.DataFrame(
        {"Feature": feature_names, "Importance": model.feature_importances_}
    )

    importance_df = importance_df.sort_values(by="Importance", ascending=False)

    with st.container(border=True):
        ui.section("Feature importance", "Relative weight of each input in the trained model.")
        ui.feature_bars(importance_df)
        with st.expander("View exact values"):
            st.dataframe(importance_df, use_container_width=True, hide_index=True)
    comparison = pd.DataFrame(
        {
            "Model": ["Random Forest", "XGBoost"],
            "MAE": [62007, 59128],
            "RMSE": [113945, 94826],
            "R²": [0.960, 0.972],
        }
    )
    with st.container(border=True):
        ui.section(
            "Model comparison",
            "Lower MAE and RMSE mean smaller errors. Higher R² indicates a closer fit.",
        )
        st.dataframe(
            comparison,
            hide_index=True,
            use_container_width=True,
            column_config={
                "MAE": st.column_config.NumberColumn(format="dollar"),
                "RMSE": st.column_config.NumberColumn(format="dollar"),
                "R²": st.column_config.NumberColumn(format="%.3f"),
            },
        )
