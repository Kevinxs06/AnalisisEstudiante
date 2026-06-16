import pandas as pd
import plotly.express as px
import dash
from dash import html, dcc, Input, Output, dash_table
from database import obtenerestudiantes


def creartablero(server):

    # ===================== Cargar datos =====================
    dataf = obtenerestudiantes()

    # ===================== Iniciar app =====================
    appnotas = dash.Dash(
        __name__,
        server=server,
        url_base_pathname="/dashprincipal/",
        suppress_callback_exceptions=True
    )

    # ===================== Layout =====================
    appnotas.layout = html.Div([

        html.H1("Dashboard de Notas", style={
            "textAlign": "center",
            "backgroundColor": "#1F2022",
            "color": "white",
            "padding": "20px",
            "borderRadius": "10px"
        }),

        # ===================== FILTROS =====================
        html.Div([

            html.Label("Seleccionar carrera:", style={"fontWeight": "bold"}),
            dcc.Dropdown(
                id="filtro_carrera",
                options=[{"label": ca, "value": ca} for ca in sorted(dataf["Carrera"].unique())],
                value=dataf["Carrera"].unique()[0]
            ),

            html.Br(),

            html.Label("Rango de edad:", style={"fontWeight": "bold"}),
            dcc.RangeSlider(
                id="slider_edad",
                min=dataf["Edad"].min(),
                max=dataf["Edad"].max(),
                step=1,
                value=[dataf["Edad"].min(), dataf["Edad"].max()],
                tooltip={"placement": "bottom", "always_visible": True}
            ),

            html.Br(),

            html.Label("Rango promedio:", style={"fontWeight": "bold"}),
            dcc.RangeSlider(
                id="slider_promedio",
                min=dataf["Promedio"].min(),
                max=dataf["Promedio"].max(),
                step=0.1,
                value=[dataf["Promedio"].min(), dataf["Promedio"].max()],
                tooltip={"placement": "bottom", "always_visible": True}
            )

        ], style={"width": "80%", "margin": "auto"}),

        html.Br(),

        # ===================== KPIs =====================
        html.Div(id="kpis", style={
            "display": "flex",
            "justifyContent": "space-around"
        }),

        html.Br(),

        # ===================== TABLA =====================
        dash_table.DataTable(
            id="Tabla",
            page_size=8,
            filter_action="native",
            sort_action="native",
            row_selectable="multi",
            selected_rows=[],
            style_table={"overflowX": "auto"},
            style_cell={"textAlign": "center"},
        ),

        html.Br(),

        dcc.Graph(id="gran_detallado"),

        # ===================== TABS =====================
        dcc.Tabs([
            dcc.Tab(label="Histograma", children=[dcc.Graph(id="histograma")]),
            dcc.Tab(label="Dispersión", children=[dcc.Graph(id="dispersion")]),
            dcc.Tab(label="Desempeño", children=[dcc.Graph(id="pie")]),
            dcc.Tab(label="Promedio por Carrera", children=[dcc.Graph(id="promedio_carrera")])
        ])

    ])

    # ===================== FUNCIÓN DE FILTRADO GENERAL =====================
    def filtrar_datos(carrera, rangoedad, rangoprome):
        return dataf[
            (dataf["Carrera"] == carrera) &
            (dataf["Edad"] >= rangoedad[0]) &
            (dataf["Edad"] <= rangoedad[1]) &
            (dataf["Promedio"] >= rangoprome[0]) &
            (dataf["Promedio"] <= rangoprome[1])
        ]

    # ===================== TABLA + KPIs =====================
    @appnotas.callback(
        Output("Tabla", "data"),
        Output("Tabla", "columns"),
        Output("kpis", "children"),
        Input("filtro_carrera", "value"),
        Input("slider_edad", "value"),
        Input("slider_promedio", "value"),
    )
    def actualizar_comp(carrera, rangoedad, rangoprome):

        filtro = filtrar_datos(carrera, rangoedad, rangoprome)

        if filtro.empty:
            promedio = total = maximo = 0
        else:
            promedio = round(filtro["Promedio"].mean(), 2)
            total = len(filtro)
            maximo = round(filtro["Promedio"].max(), 2)

        estilo_kpi = {
            "backgroundColor": "#1F2022",
            "color": "white",
            "padding": "20px",
            "borderRadius": "10px",
            "textAlign": "center",
            "width": "25%"
        }

        kpis = [
            html.Div([html.H4("Promedio"), html.H2(promedio)], style=estilo_kpi),
            html.Div([html.H4("Total"), html.H2(total)], style=estilo_kpi),
            html.Div([html.H4("Máximo"), html.H2(maximo)], style=estilo_kpi),
        ]

        return filtro.to_dict("records"), [{"name": i, "id": i} for i in filtro.columns], kpis

    # ===================== GRÁFICOS =====================
    @appnotas.callback(
        Output("histograma", "figure"),
        Output("dispersion", "figure"),
        Output("pie", "figure"),
        Output("promedio_carrera", "figure"),
        Input("filtro_carrera", "value"),
        Input("slider_edad", "value"),
        Input("slider_promedio", "value"),
    )
    def actualizar_graficos(carrera, rangoedad, rangoprome):

        filtro = filtrar_datos(carrera, rangoedad, rangoprome)

        if filtro.empty:
            fig_vacio = px.scatter(title="Sin datos con filtros seleccionados")
            return fig_vacio, fig_vacio, fig_vacio, fig_vacio

        fig_hist = px.histogram(filtro, x="Promedio", title="Distribución de Promedios")
        fig_disp = px.scatter(filtro, x="Edad", y="Promedio", color="Desempeño")
        fig_pie = px.pie(filtro, names="Desempeño", title="Proporción por Desempeño")
        fig_prom = px.bar(filtro, x="Carrera", y="Promedio", title="Promedio por Carrera")

        return fig_hist, fig_disp, fig_pie, fig_prom

    # ===================== GRÁFICO DETALLADO =====================
    @appnotas.callback(
        Output("gran_detallado", "figure"),
        Input("Tabla", "derived_virtual_data"),
        Input("Tabla", "derived_virtual_selected_rows")
    )
    def actualizar_detalle(rows, selected_rows):

        if rows is None or len(rows) == 0:
            return px.scatter(title="Sin datos")

        dff = pd.DataFrame(rows)

        if selected_rows:
            dff = dff.iloc[selected_rows]

        fig = px.scatter(
            dff,
            x="Edad",
            y="Promedio",
            color="Desempeño",
            size="Promedio",
            title="Análisis Detallado"
        )

        return fig

    return appnotas