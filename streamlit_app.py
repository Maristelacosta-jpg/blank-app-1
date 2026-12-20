import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Configuração inicial da página
st.set_page_config(
    page_title="Painel de Cibersegurança",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Monitoramento de Cibersegurança")
st.caption("Visão geral de métricas, eventos e alertas recentes (dados simulados)")

# --- Geração de dados simulados ---
@st.cache_data
def carregar_dados():
    np.random.seed(42)
    n = 120
    agora = datetime.now()
    
    datas = [agora - timedelta(hours=int(x)) for x in np.random.randint(0, 72, size=n)]
    severidades = np.random.choice(["Baixa", "Média", "Alta", "Crítica"], size=n, p=[0.45, 0.30, 0.18, 0.07])
    tipos = np.random.choice(
        ["Tentativa de Login (Força Bruta)", "Tráfego Anômalo", "Acesso Não Autorizado", "Malware Bloqueado", "Scan de Portas"],
        size=n
    )
    status = np.random.choice(["Aberto", "Em Análise", "Resolvido"], size=n, p=[0.25, 0.35, 0.40])
    ips = [f"192.168.{np.random.randint(1, 255)}.{np.random.randint(1, 255)}" for _ in range(n)]

    df = pd.DataFrame({
        "Data/Hora": datas,
        "Tipo de Evento": tipos,
        "Severidade": severidades,
        "Status": status,
        "IP de Origem": ips
    })
    return df.sort_values("Data/Hora", ascending=False).reset_index(drop=True)

df = carregar_dados()

# --- Barra lateral de filtros ---
st.sidebar.header("Filtros")

filtro_severidade = st.sidebar.multiselect(
    "Severidade",
    options=["Crítica", "Alta", "Média", "Baixa"],
    default=["Crítica", "Alta", "Média", "Baixa"]
)

filtro_status = st.sidebar.multiselect(
    "Status do Alerta",
    options=["Aberto", "Em Análise", "Resolvido"],
    default=["Aberto", "Em Análise", "Resolvido"]
)

# Aplica os filtros
df_filtrado = df[
    (df["Severidade"].isin(filtro_severidade)) &
    (df["Status"].isin(filtro_status))
]

# --- KPIs (Métricas principais) ---
col1, col2, col3, col4 = st.columns(4)

total_alertas = len(df_filtrado)
criticos = len(df_filtrado[df_filtrado["Severidade"] == "Crítica"])
abertos = len(df_filtrado[df_filtrado["Status"] == "Aberto"])
resolvidos = len(df_filtrado[df_filtrado["Status"] == "Resolvido"])

col1.metric("Total de Alertas", total_alertas)
col2.metric("Alertas Críticos", criticos, delta_color="inverse")
col3.metric("Alertas Abertos", abertos)
col4.metric("Taxa de Resolução", f"{(resolvidos / total_alertas * 100):.1f}%" if total_alertas > 0 else "0%")

st.divider()

# --- Gráficos ---
graf1, graf2 = st.columns(2)

with graf1:
    st.subheader("Alertas por Severidade")
    contagem_sev = df_filtrado["Severidade"].value_counts().reindex(["Crítica", "Alta", "Média", "Baixa"], fill_value=0)
    st.bar_chart(contagem_sev)

with graf2:
    st.subheader("Alertas ao Longo do Tempo (Últimas 72h)")
    df_tempo = df_filtrado.set_index("Data/Hora").resample("6h").size()
    st.line_chart(df_tempo)

st.divider()

# --- Tabela de Alertas Recentes ---
st.subheader("Alertas Recentes")

if df_filtrado.empty:
    st.info("Nenhum alerta encontrado para os filtros selecionados.")
else:
    st.dataframe(
        df_filtrado,
        use_container_width=True,
        hide_index=True
    )
