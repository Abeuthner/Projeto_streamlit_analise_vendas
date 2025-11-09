import streamlit as st
import pandas as pd
from pathlib import Path
import os
from math import sqrt
from datetime import datetime
from fx_leitura_dados import leitura_dados

st.set_page_config(layout='wide')

#recarregando dados 
leitura_dados()

df_vendas = st.session_state['dados']['df_vendas']
df_produtos = st.session_state['dados']['df_produtos']
df_filial = st.session_state['dados']['df_filial']

#Sidebar
st.sidebar.markdown('## Seleção Tabelas')

Tabela_Selecionada = st.sidebar.selectbox('Selecione uma Tabela', options = ['Filial', 'Produtos', 'Vendas'], index = 2)


def mostra_tabelas_produtos():
    st.dataframe(df_produtos)

def mostra_tabelas_filial():
    st.dataframe(df_filial)

def mostra_tabelas_vendas():
    st.sidebar.divider()
    st.sidebar.markdown('### Seleção Colunas')
    colunas_df_vendas = [x for x in list( df_vendas.columns)]
    Colunas_Selecionadas = st.sidebar.multiselect('Selecione as Colunas desejadas', options= colunas_df_vendas, default=colunas_df_vendas)
  

    col1, col2 = st.sidebar.columns(2)
    filtro_colunas = col1.selectbox('Filtrar Colunas', Colunas_Selecionadas )
    botao_filtrar = col1.button('Filtrar')

    valor_coluna_Filtro = list(df_vendas[filtro_colunas].unique())
    filtro_valores = col2.selectbox('Filtrar Valores Colunas', valor_coluna_Filtro )
    botao_limpar = col2.button('Limpar')

    if botao_filtrar:
         st.dataframe(df_vendas.loc[df_vendas[filtro_colunas]== filtro_valores, Colunas_Selecionadas], height= 800)
    elif botao_limpar:
         st.dataframe(df_vendas[Colunas_Selecionadas], height= 800)
    else:
         st.dataframe(df_vendas[Colunas_Selecionadas], height= 800)

    

    
    
    

if Tabela_Selecionada == 'Filial':
    mostra_tabelas_filial()
elif Tabela_Selecionada == 'Produtos':
    mostra_tabelas_produtos()   
else:
    mostra_tabelas_vendas()
    




