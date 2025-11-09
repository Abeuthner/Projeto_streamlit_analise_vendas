import streamlit as st
import pandas as pd
from pathlib import Path
import datetime as dt
import numpy as np

st.set_page_config(
    page_title='Dados_Vendas',
    layout='wide',

)

# CAMINHOS ARQUIVOS
diretorio = Path(__file__).parent.parent / "datasets"

df_vendas = pd.read_csv(diretorio/'vendas.csv', sep=';',
                        decimal=',', parse_dates=True, index_col=0)
df_filial = pd.read_csv(diretorio/'filiais.csv',
                        sep=';', decimal=',', index_col=0)
df_produtos = pd.read_csv(diretorio/'produtos.csv',
                          sep=';', decimal=',', index_col=0)

PERCENTUAL_COMISSAO = 0.08

# Mesclando as tabelas
df_filial_mescla = df_filial[["estado", "cidade"]]
df_filial_mescla = df_filial_mescla.rename(columns={'cidade': 'filial'})

df_produtos_mescla = df_produtos[["nome", "preco"]]
df_produtos_mescla = df_produtos_mescla.rename(columns={'nome': 'produto'})

df_vendas_mesclada = df_vendas.reset_index()

df_vendas_mesclada = df_vendas_mesclada.merge(
    right=df_filial_mescla,
    on='filial',
    how='left'
)

df_vendas_mesclada = df_vendas_mesclada.merge(
    right=df_produtos_mescla,
    on='produto',
    how='left')

df_vendas_mesclada['comissao'] = df_vendas_mesclada['preco'] * \
    PERCENTUAL_COMISSAO
df_vendas_mesclada = df_vendas_mesclada.set_index('data')


# Filtro dos indice
COLUNAS_NAO_NUMERICAS = [c for c in df_vendas.columns if c not in ['id_venda']]
indice_dinamico = st.sidebar.multiselect(
    'Selecione os indices: ', COLUNAS_NAO_NUMERICAS)

# filtro das colunas - não podem conter os indice
colunas_filtradas = [
    c for c in COLUNAS_NAO_NUMERICAS if c not in indice_dinamico]
coluna_dinamica = st.sidebar.multiselect(
    'Selecione as colunas: ', colunas_filtradas)

# Filtro coluna Valor
COLUNAS_VALORES = [c for c in df_vendas_mesclada.select_dtypes(
    include=np.number).columns if c not in ['id_venda']]
coluna_Valores_dinamica = st.sidebar.multiselect(
    'Selecione a coluna que deseja calcular: ', COLUNAS_VALORES)

# Filtro funcao analise
FUNCAO_AGREGACAO = {"Soma": "sum", "Contagem": "count"}
funcao_dinamicos = st.sidebar.selectbox(
    'Selecione a métrica: ', list(FUNCAO_AGREGACAO.keys()))

# pivotando as tabelas
if len(indice_dinamico) > 0 and len(coluna_dinamica) > 0:
    metrica = FUNCAO_AGREGACAO[funcao_dinamicos]

    vendas_dinamica = df_vendas_mesclada.pivot_table(values=coluna_Valores_dinamica,
                                                     index=indice_dinamico,
                                                     columns=coluna_dinamica,
                                                     aggfunc=metrica)
    vendas_dinamica["Total_Geral"] = vendas_dinamica.sum(axis=1)
    vendas_dinamica.loc["Total_Geral"] = vendas_dinamica.sum(axis=0).to_list()

    st.dataframe(vendas_dinamica, height=550)
