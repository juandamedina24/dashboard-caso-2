import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(
    page_title="FarmaPlus Intelligence",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #020617 0%, #0f172a 45%, #042f2e 100%);
        color: white;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #020617 0%, #064e3b 100%);
        border-right: 1px solid rgba(255,255,255,0.12);
    }

    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2rem;
    }

    h1, h2, h3 {
        color: #ecfeff;
    }

    .hero {
        background: radial-gradient(circle at top left, #14b8a6 0%, transparent 35%),
                    linear-gradient(135deg, rgba(15,118,110,0.95), rgba(2,6,23,0.96));
        padding: 2rem;
        border-radius: 28px;
        border: 1px solid rgba(255,255,255,0.18);
        box-shadow: 0 20px 60px rgba(0,0,0,0.45);
        margin-bottom: 1.5rem;
    }

    .hero-title {
        font-size: 2.6rem;
        font-weight: 900;
        margin-bottom: 0.3rem;
    }

    .hero-subtitle {
        font-size: 1rem;
        color: #ccfbf1;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(20,184,166,0.22), rgba(15,23,42,0.95));
        border: 1px solid rgba(94,234,212,0.28);
        border-radius: 22px;
        padding: 1.1rem;
        box-shadow: 0 16px 40px rgba(0,0,0,0.35);
    }

    div[data-testid="stMetricLabel"] {
        color: #99f6e4;
        font-weight: 700;
    }

    div[data-testid="stMetricValue"] {
        color: #ffffff;
        font-size: 1.8rem;
        font-weight: 900;
    }

    .chart-card {
        background: rgba(15,23,42,0.72);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 24px;
        padding: 1rem;
        box-shadow: 0 18px 45px rgba(0,0,0,0.32);
        margin-bottom: 1rem;
    }

    .section-title {
        font-size: 1.35rem;
        font-weight: 900;
        margin: 1.2rem 0 0.8rem 0;
        color: #5eead4;
    }

    .small-note {
        color: #a7f3d0;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def cargar_datos():
    ruta = os.path.join(os.path.dirname(__file__), "caso2_farmacia_dataset.csv")
    df = pd.read_csv(ruta)
    df["fecha_venta"] = pd.to_datetime(df["fecha_venta"])
    return df


df = cargar_datos()

with st.sidebar:
    st.markdown("## 💊 FarmaPlus")
    st.markdown("### Intelligence Panel")
    st.markdown("---")

    ciudad_sel = st.multiselect(
        "🌎 Ciudad",
        options=sorted(df["ciudad"].unique()),
        default=list(df["ciudad"].unique())
    )

    categoria_sel = st.multiselect(
        "🧪 Categoría",
        options=sorted(df["categoria"].unique()),
        default=list(df["categoria"].unique())
    )

    regimen_sel = st.multiselect(
        "🏥 Régimen",
        options=sorted(df["regimen"].unique()),
        default=list(df["regimen"].unique())
    )

    farmacia_sel = st.multiselect(
        "🏬 Farmacia",
        options=sorted(df["farmacia"].unique()),
        default=list(df["farmacia"].unique())
    )

    mostrar_stock_critico = st.checkbox("⚠️ Solo stock crítico")

    st.markdown("---")
    st.caption("Dashboard comercial, operativo y de inventario")


df_f = df.copy()
df_f = df_f[df_f["ciudad"].isin(ciudad_sel)]
df_f = df_f[df_f["categoria"].isin(categoria_sel)]
df_f = df_f[df_f["regimen"].isin(regimen_sel)]
df_f = df_f[df_f["farmacia"].isin(farmacia_sel)]

if mostrar_stock_critico:
    df_f = df_f[
        (df_f["dias_vencimiento"] < 90) &
        (df_f["stock_disponible"] < 50)
    ]

st.markdown("""
<div class="hero">
    <div class="hero-title">💊 FarmaPlus Intelligence</div>
    <div class="hero-subtitle">
        Dashboard disruptivo para analizar ventas, medicamentos, categorías, ciudades y alertas críticas de inventario.
    </div>
</div>
""", unsafe_allow_html=True)

total_ventas = df_f["total_venta_cop"].sum()
venta_promedio = df_f["total_venta_cop"].mean() if len(df_f) > 0 else 0
total_unidades = df_f["cantidad_unidades"].sum()
ticket_maximo = df_f["total_venta_cop"].max() if len(df_f) > 0 else 0
stock_critico = len(df_f[(df_f["dias_vencimiento"] < 90) & (df_f["stock_disponible"] < 50)])

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric("💰 Ventas Totales", f"${total_ventas:,.0f}")
k2.metric("🧾 Venta Promedio", f"${venta_promedio:,.0f}")
k3.metric("📦 Unidades", f"{total_unidades:,.0f}")
k4.metric("🔥 Ticket Máximo", f"${ticket_maximo:,.0f}")
k5.metric("⚠️ Stock Crítico", f"{stock_critico}")

st.markdown('<div class="section-title">📊 Vista ejecutiva del negocio</div>', unsafe_allow_html=True)

col1, col2 = st.columns([1.45, 1])

with col1:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)

    ventas_mes = (
        df_f.groupby(df_f["fecha_venta"].dt.to_period("M"))["total_venta_cop"]
        .sum()
        .reset_index()
    )
    ventas_mes["fecha_venta"] = ventas_mes["fecha_venta"].astype(str)

    fig_line = px.area(
        ventas_mes,
        x="fecha_venta",
        y="total_venta_cop",
        title="📈 Evolución mensual de ventas",
        markers=True,
        labels={"fecha_venta": "Mes", "total_venta_cop": "Ventas COP"},
        color_discrete_sequence=["#14b8a6"]
    )
    fig_line.update_layout(
        template="plotly_dark",
        height=390,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig_line, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)

    ventas_categoria = (
        df_f.groupby("categoria")["total_venta_cop"]
        .sum()
        .reset_index()
        .sort_values("total_venta_cop", ascending=False)
    )

    fig_donut = px.pie(
        ventas_categoria,
        names="categoria",
        values="total_venta_cop",
        hole=0.55,
        title="🧪 Mix de ventas por categoría",
        color_discrete_sequence=px.colors.sequential.Teal
    )
    fig_donut.update_layout(
        template="plotly_dark",
        height=390,
        paper_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig_donut, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

col3, col4 = st.columns([1, 1.45])

with col3:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)

    ventas_ciudad = (
        df_f.groupby("ciudad")
        .agg(total_ventas=("total_venta_cop", "sum"))
        .reset_index()
        .sort_values("total_ventas", ascending=True)
    )

    fig_city = px.bar(
        ventas_ciudad,
        x="total_ventas",
        y="ciudad",
        orientation="h",
        title="🏙️ Potencia comercial por ciudad",
        labels={"total_ventas": "Ventas COP", "ciudad": ""},
        color="total_ventas",
        color_continuous_scale="Teal"
    )
    fig_city.update_layout(
        template="plotly_dark",
        height=390,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False
    )
    st.plotly_chart(fig_city, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

with col4:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)

    top_meds = (
        df_f.groupby("medicamento")
        .agg(
            ventas_totales=("total_venta_cop", "sum"),
            unidades=("cantidad_unidades", "sum")
        )
        .sort_values("ventas_totales", ascending=False)
        .head(10)
        .reset_index()
    )

    fig_top = px.bar(
        top_meds,
        x="medicamento",
        y="ventas_totales",
        title="🏆 Top 10 medicamentos por ventas",
        labels={"medicamento": "Medicamento", "ventas_totales": "Ventas COP"},
        color="ventas_totales",
        color_continuous_scale="Mint",
        text_auto=".2s"
    )
    fig_top.update_layout(
        template="plotly_dark",
        height=390,
        xaxis_tickangle=-35,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False
    )
    st.plotly_chart(fig_top, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="section-title">🧠 Lectura avanzada</div>', unsafe_allow_html=True)

col5, col6 = st.columns([1.35, 1])

with col5:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)

    fig_scatter = px.scatter(
        df_f,
        x="precio_unitario_cop",
        y="cantidad_unidades",
        size="total_venta_cop",
        color="categoria",
        hover_data=["medicamento", "farmacia", "ciudad"],
        title="💎 Precio unitario vs cantidad vendida",
        labels={
            "precio_unitario_cop": "Precio Unitario COP",
            "cantidad_unidades": "Cantidad Vendida"
        },
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig_scatter.update_layout(
        template="plotly_dark",
        height=430,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

with col6:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)

    pivot = df_f.pivot_table(
        values="total_venta_cop",
        index="ciudad",
        columns="trimestre",
        aggfunc="sum"
    ).round(0)

    fig_heat = px.imshow(
        pivot,
        title="🌡️ Heatmap de ventas por ciudad y trimestre",
        color_continuous_scale="Teal",
        text_auto=True
    )
    fig_heat.update_layout(
        template="plotly_dark",
        height=430,
        paper_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig_heat, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="section-title">🚨 Zona crítica de inventario</div>', unsafe_allow_html=True)

stock_critico_df = df_f[
    (df_f["dias_vencimiento"] < 90) &
    (df_f["stock_disponible"] < 50)
][[
    "medicamento",
    "farmacia",
    "ciudad",
    "categoria",
    "stock_disponible",
    "dias_vencimiento"
]].sort_values("dias_vencimiento")

if len(stock_critico_df) > 0:
    st.dataframe(stock_critico_df, use_container_width=True)
else:
    st.success("✅ No hay medicamentos en condición crítica con los filtros actuales.")

with st.expander("📋 Base de datos filtrada"):
    st.dataframe(df_f, use_container_width=True)

    st.download_button(
        "⬇️ Descargar CSV filtrado",
        df_f.to_csv(index=False),
        "farmacia_filtrado.csv",
        mime="text/csv"
    )

st.markdown("""
<div class="small-note">
🔧 Desarrollado con Streamlit + Plotly · Caso 2 FarmaPlus Intelligence
</div>
""", unsafe_allow_html=True)