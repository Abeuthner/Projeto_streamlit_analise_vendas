import streamlit as st
import pandas as pd
from pathlib import Path
import datetime as dt
import numpy as np
import plotly.express as px
import locale

try:
    locale.setlocale(locale.LC_ALL, '')
except locale.Error:
    # Se o '' falhar (comum em alguns ambientes de servidor/docker)
    # tente um locale específico do Windows para Português-Brasil
    try:
        locale.setlocale(locale.LC_ALL, 'Portuguese_Brazil')
    except locale.Error:
        # Ou o padrão Linux/macOS
        locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')

PERCENTUAL_COMISSAO = 0.08
COLUNAS_ANALISE = ["filial", "vendedor", "produto"]

st.set_page_config(layout="wide")

diretorio = Path(__file__).parent.parent / "datasets"

df_vendas = pd.read_csv(diretorio / "vendas.csv", sep=";", decimal=",")
df_produtos = pd.read_csv(diretorio / "produtos.csv", sep=";", decimal=",")

df_produtos = df_produtos.rename(columns={"nome": "produto"})
df_produtos = df_produtos[["produto", "preco"]]

df_vendas_merge = df_vendas.merge(df_produtos,
                                  on="produto",
                                  how='left')

df_vendas_merge['data'] = pd.to_datetime(df_vendas_merge["data"])
df_vendas_merge['dia']= df_vendas_merge["data"].dt.date
df_vendas_merge['comissao'] = df_vendas_merge['preco']*PERCENTUAL_COMISSAO
df_vendas_merge = df_vendas_merge.set_index('data')

dt_inicio = st.sidebar.date_input('Data Inicial', df_vendas_merge['dia'].max()-dt.timedelta(days=365))
dt_final = st.sidebar.date_input('Data Final', df_vendas_merge['dia'].max() )


df_vendas_merge_corte = df_vendas_merge[(df_vendas_merge['dia']>=dt_inicio) & (df_vendas_merge['dia'] <= dt_final)]

valor_vendas = df_vendas_merge_corte['preco'].sum() 
valor_vendas = locale.currency(valor_vendas, grouping=True)

qtd_vendas = df_vendas_merge_corte['preco'].count()
qtd_vendas = locale.format_string("%.0f", qtd_vendas, grouping=True)


col1, col2, col3 = st.columns([0.5, 0.25, 0.25])
col1.markdown('# Números Gerais')
col2.metric('Valor de Vendas no período:', valor_vendas)
col3.metric('Qtd Vendas no período:', qtd_vendas)

st.divider()

vendas_dia = df_vendas_merge_corte.groupby('dia').agg({'preco':'sum'})
fig_line = px.line(vendas_dia, title="Preço").update_layout(xaxis_title=None, 
                                                       yaxis_title=None,
                                                       showlegend =False)

Analise_selecionada = st.sidebar.selectbox('Analisar:', COLUNAS_ANALISE, index=0)
fig_pie = px.pie(df_vendas_merge_corte, values= 'preco', names= Analise_selecionada)


col21,col22 = st.columns(2)

col21.plotly_chart(fig_line)
col22.plotly_chart(fig_pie)
st.divider()




