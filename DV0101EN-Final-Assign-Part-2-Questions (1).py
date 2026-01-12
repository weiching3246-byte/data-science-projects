#!/usr/bin/env python
# coding: utf-8

import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import pandas as pd
import plotly.express as px

# Load the data
data = pd.read_csv(
    "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/d51iMGfp_t0QpO30Lym-dw/automobile-sales.csv"
)

# Initialize Dash app
app = dash.Dash(__name__)
app.title = "Automobile Sales Statistics Dashboard"

# Dropdown options
dropdown_options = [
    {"label": "Yearly Statistics", "value": "Yearly Statistics"},
    {"label": "Recession Period Statistics", "value": "Recession Period Statistics"},
]

# Year list
year_list = list(range(1980, 2024))

# Layout
app.layout = html.Div(
    [
        # TASK 2.1 Title
        html.H1(
            "Automobile Sales Statistics Dashboard",
            style={"textAlign": "center", "color": "#503D36", "fontSize": 24},
        ),
        # TASK 2.2 Dropdowns
        html.Div(
            [
                html.Div(
                    [
                        html.Label("Select Statistics:"),
                        dcc.Dropdown(
                            id="select-statistics",
                            options=dropdown_options,
                            value="Yearly Statistics",
                            placeholder="Select a report type",
                            clearable=False,
                        ),
                    ],
                    style={"width": "48%", "display": "inline-block"},
                ),
                html.Div(
                    [
                        html.Label("Select Year:"),
                        dcc.Dropdown(
                            id="select-year",
                            options=[{"label": y, "value": y} for y in year_list],
                            value=2023,
                            placeholder="Select a year",
                            clearable=False,
                        ),
                    ],
                    style={"width": "48%", "display": "inline-block", "float": "right"},
                ),
            ],
            style={"padding": "10px"},
        ),
        # TASK 2.3 Output container
        html.Div(
            id="output-container",
            className="output-container",
            style={
                "display": "grid",
                "gridTemplateColumns": "1fr 1fr",  # 2 columns
                "gap": "12px",
                "padding": "12px",
            },
        ),
    ]
)

# TASK 2.4 Disable year dropdown when recession is selected
@app.callback(
    Output("select-year", "disabled"),
    Input("select-statistics", "value"),
)
def update_input_container(selected_statistics):
    return selected_statistics == "Recession Period Statistics"


# Plot callback
@app.callback(
    Output("output-container", "children"),
    [Input("select-statistics", "value"), Input("select-year", "value")],
)
def update_output_container(selected_statistics, input_year):

    # ---------------------------
    # Recession Period Statistics
    # ---------------------------
    if selected_statistics == "Recession Period Statistics":
        recession_data = data[data["Recession"] == 1]

        # Plot 1: Avg sales over recession years
        yearly_rec = recession_data.groupby("Year")["Automobile_Sales"].mean().reset_index()
        fig1 = px.line(
            yearly_rec,
            x="Year",
            y="Automobile_Sales",
            title="Average Automobile Sales fluctuation over Recession Period",
        )

        # Plot 2: Avg vehicles sold by vehicle type (recession)
        average_sales = recession_data.groupby("Vehicle_Type")["Automobile_Sales"].mean().reset_index()
        fig2 = px.bar(
            average_sales,
            x="Vehicle_Type",
            y="Automobile_Sales",
            title="Average Vehicles Sold by Vehicle Type during Recession Period",
        )

        # Plot 3: Ad expenditure share by vehicle type (recession)
        exp_rec = recession_data.groupby("Vehicle_Type")["Advertising_Expenditure"].sum().reset_index()
        fig3 = px.pie(
            exp_rec,
            values="Advertising_Expenditure",
            names="Vehicle_Type",
            title="Total Advertising Expenditure Share by Vehicle Type (Recession Period)",
        )

        # Plot 4: Unemployment rate effect on sales by vehicle type (recession)
        # IMPORTANT: dataset column is unemployment_rate (lowercase)
        unemp_data = (
            recession_data.groupby(["unemployment_rate", "Vehicle_Type"])["Automobile_Sales"]
            .mean()
            .reset_index()
        )
        fig4 = px.bar(
            unemp_data,
            x="unemployment_rate",
            y="Automobile_Sales",
            color="Vehicle_Type",
            barmode="group",
            labels={
                "unemployment_rate": "Unemployment Rate",
                "Automobile_Sales": "Average Automobile Sales",
            },
            title="Effect of Unemployment Rate on Vehicle Type and Sales (Recession Period)",
        )

        # Return 4 graphs in a 2x2 grid
        return [
            dcc.Graph(figure=fig1),
            dcc.Graph(figure=fig2),
            dcc.Graph(figure=fig3),
            dcc.Graph(figure=fig4),
        ]

    # ---------------------------
    # Yearly Statistics
    # ---------------------------
    if selected_statistics == "Yearly Statistics" and input_year is not None:
        yearly_data = data[data["Year"] == input_year]

        # Plot 1: Avg yearly sales (all years)
        yas = data.groupby("Year")["Automobile_Sales"].mean().reset_index()
        fig1 = px.line(
            yas,
            x="Year",
            y="Automobile_Sales",
            title="Average Automobile Sales by Year (1980–2023)",
        )

        # Plot 2: Total monthly sales for selected year
        mas = yearly_data.groupby("Month")["Automobile_Sales"].sum().reset_index().sort_values("Month")
        fig2 = px.line(
            mas,
            x="Month",
            y="Automobile_Sales",
            title=f"Total Monthly Automobile Sales in {input_year}",
        )

        # Plot 3: Avg vehicles sold by vehicle type in selected year
        avr_vdata = yearly_data.groupby("Vehicle_Type")["Automobile_Sales"].mean().reset_index()
        fig3 = px.bar(
            avr_vdata,
            x="Vehicle_Type",
            y="Automobile_Sales",
            title=f"Average Vehicles Sold by Vehicle Type in {input_year}",
        )

        # Plot 4: Total ad expenditure by vehicle type in selected year
        exp_data = yearly_data.groupby("Vehicle_Type")["Advertising_Expenditure"].sum().reset_index()
        fig4 = px.pie(
            exp_data,
            values="Advertising_Expenditure",
            names="Vehicle_Type",
            title=f"Total Advertising Expenditure by Vehicle Type in {input_year}",
        )

        return [
            dcc.Graph(figure=fig1),
            dcc.Graph(figure=fig2),
            dcc.Graph(figure=fig3),
            dcc.Graph(figure=fig4),
        ]

    return []


if __name__ == "__main__":
    app.run(debug=True)
