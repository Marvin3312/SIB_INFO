import streamlit as st
import pandas as pd
import os

# --- Configuración de la página ---
st.set_page_config(
    page_title="Dashboard de Análisis de Captaciones",
    page_icon="📊",
    layout="wide"
)

# --- Carga de Datos ---
@st.cache_data
def load_data():
    path = os.path.join("clean", "reporte_unificado.xlsx")
    if os.path.exists(path):
        df = pd.read_excel(path)
        # Asegurarse de que las columnas de valor son numéricas
        for col in ['Monetario Valor', 'De ahorro valor', 'A plazo valor']:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        df.dropna(subset=['Monetario Valor', 'De ahorro valor', 'A plazo valor'], inplace=True)
        return df
    return None

df = load_data()

# --- Título y UI Principal ---
st.title("📊 Dashboard de Análisis de Captaciones")

if df is None:
    st.error("No se encontró el archivo 'reporte_unificado.xlsx'. Por favor, ejecuta primero el script 'Formato.py' para generar el reporte.")
else:
    # --- Barra Lateral con Filtros ---
    st.sidebar.header("Filtros")
    
    bancos = sorted(df['Banco'].unique())
    selected_bancos = st.sidebar.multiselect(
        "Seleccionar Bancos",
        options=bancos,
        default=bancos
    )
    
    monedas = sorted(df['Moneda'].unique())
    selected_monedas = st.sidebar.multiselect(
        "Seleccionar Monedas",
        options=monedas,
        default=monedas
    )
    
    # Filtrar el DataFrame
    df_filtered = df[
        df['Banco'].isin(selected_bancos) &
        df['Moneda'].isin(selected_monedas)
    ]
    
    # --- KPI  ---

    st.header("Métricas Clave")
    total_monetario = df_filtered['Monetario Valor'].sum()
    total_ahorro = df_filtered['De ahorro valor'].sum()
    total_plazo = df_filtered['A plazo valor'].sum()
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Valor Monetario Total", f"{total_monetario:,.2f}")
    col2.metric("Valor de Ahorro Total", f"{total_ahorro:,.2f}")
    col3.metric("Valor a Plazo Total", f"{total_plazo:,.2f}")
    
    st.divider()
    
    # --- Gráficos ---
    st.header("Visualizaciones")
    
    # Calcular valor total por banco para el gráfico
    df_chart = df_filtered.copy()
    df_chart['Valor Total'] = df_chart['Monetario Valor'] + df_chart['De ahorro valor'] + df_chart['A plazo valor']
    total_por_banco = df_chart.groupby('Banco')['Valor Total'].sum().sort_values(ascending=False)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Valor Total por Banco")
        st.bar_chart(total_por_banco)
        
    with col2:
        st.subheader("Distribución por Tipo de Valor")
        totals = {
            'Monetario': total_monetario,
            'Ahorro': total_ahorro,
            'A Plazo': total_plazo
        }
        st.bar_chart(totals)

    st.divider()

    # --- Tabla de Datos ---
    st.header("Datos Filtrados")
    st.dataframe(df_filtered)
