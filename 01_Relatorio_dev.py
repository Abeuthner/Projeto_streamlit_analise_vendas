import streamlit as st
import pandas as pd
from pathlib import Path
import os
from math import sqrt
from datetime import datetime

st.set_page_config(
    layout='wide'
)

  

diretorio = Path(__file__).parent.parent / "datasets"
Arquivo_vendas = diretorio/'vendas.csv'

df_vendas = pd.read_csv(Arquivo_vendas, sep=";", decimal=',')
df_vendas = df_vendas.reindex().set_index("id_venda")

df_vendas['data']= pd.to_datetime(df_vendas['data'], errors= 'coerce').dt.strftime('%d/%m/%Y')

st.markdown("<h2 style='text-align: center; color: red;'>Relatório Vendas</h2>",
            unsafe_allow_html=True)

#Configurando a sidbar. Usa o markdow para aplicar o CSS

st.markdown(
    """
    <style>
    section[data-testid="stSidebar"] {
        width: 400px !important; # Defina a largura que você deseja
    }
    </style>
    """,
    unsafe_allow_html=True,
)


colunas = list(df_vendas.columns)
selecao_colunas = st.sidebar.multiselect(
    "Selecione as Colunas", colunas, default=colunas)



st.sidebar.divider()
col1, col2 = st.sidebar.columns(2)

colunas_sem_vendas = [c for c in colunas if c != 'id_venda']
col_filtro = col1.selectbox('Filtro Colunas', colunas_sem_vendas)
valor_filtro = col2.selectbox('Filtro Valores', list(df_vendas[col_filtro].unique()))

st.divider()



status_filtrar = col1.button("Filtrar")
satus_limpar = col2.button("Limpar")

if status_filtrar:
    st.dataframe(df_vendas.loc[df_vendas[col_filtro]
                 == valor_filtro, selecao_colunas])
elif satus_limpar:
    st.dataframe(df_vendas[selecao_colunas])
else:
    st.dataframe(df_vendas[selecao_colunas])
