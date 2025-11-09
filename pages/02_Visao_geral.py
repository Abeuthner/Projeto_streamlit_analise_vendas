import streamlit as st
import pandas as pd
from pathlib import Path
import os
from math import sqrt
import plotly.express as px
from datetime import datetime, date, timedelta
import locale
from fx_leitura_dados import leitura_dados, COMISSAO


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

st.set_page_config(layout= 'wide')
#recarregando dados 
leitura_dados()

df_vendas = st.session_state['dados']['df_vendas']
df_produtos = st.session_state['dados']['df_produtos']
df_filial = st.session_state['dados']['df_filial']
caminho = st.session_state['caminho']

selecao_keys = {'Filial': 'filial',
                'Vendedor': 'vendedor',
                'Produto': 'produto',
                'Forma de Pagamento': 'forma_pagamento',
                'Gênero Cliente': 'cliente_genero'}

#fazendo mergem, df_vendas, com df_produtos para pegar o preço 

df_produtos = df_produtos.rename(columns = {"nome" : 'produto'})
df_vendas = df_vendas.reset_index()
df_vendas = df_vendas.merge(df_produtos[['produto', 'preco']],
                            on= 'produto',
                            how = 'left')
df_vendas = df_vendas.set_index('data')
df_vendas['comissao'] = df_vendas['preco'] * COMISSAO

#Iniciando a construção do side_bar
data_final_def = df_vendas.index.date.max()
data_inicial_def = date(year= data_final_def.year, month= data_final_def.month, day= 1)

data_inicial = st.sidebar.date_input('Data_Inicial',
                               data_inicial_def,
                               format= "DD/MM/YYYY")
data_final = st.sidebar.date_input('Data_Final',
                               data_final_def,
                               format= "DD/MM/YYYY")

analise_selecionada = st.sidebar.selectbox('Analisar', list(selecao_keys.keys()))
analise_selecionada = selecao_keys[analise_selecionada]


#Iniciando o painel
st.markdown('# Dashboard Análises')

df_vendas_corte = df_vendas[(df_vendas.index.date >= data_inicial) & (df_vendas.index.date <= data_final)]
df_vendas_corte_mes_anterior = df_vendas[(df_vendas.index.date >= data_inicial - timedelta(days=30)) & (df_vendas.index.date <= data_final - timedelta(days=30))]
diff_vendas = df_vendas_corte['preco'].sum() - df_vendas_corte_mes_anterior['preco'].sum()

df_vendas_corte = df_vendas[(df_vendas.index.date >= data_inicial) & (df_vendas.index.date <= data_final)]
df_vendas_corte_mes_anterior = df_vendas[(df_vendas.index.date >= data_inicial - timedelta(days=30)) & (df_vendas.index.date <= data_final - timedelta(days=30))]
diff_qtd_vendas = df_vendas_corte['preco'].count() - df_vendas_corte_mes_anterior['preco'].count()

principal_filial = df_vendas_corte['filial'].value_counts().index[0]
principal_vendedor = df_vendas_corte['vendedor'].value_counts().index[0]



col1, col2, col3, col4 = st.columns(4)

col1.metric('Valor das Vendas no Período: ', locale.currency(df_vendas_corte['preco'].sum(), grouping= True), locale.currency(float(diff_vendas)))
col2.metric('Quantidade das Vendas no Período: ', locale.format_string("%.0f",df_vendas_corte['preco'].count(), grouping= True), locale.format_string("%.0f", int(diff_qtd_vendas), grouping=True))
col3.metric('Principal Filial: ',"🏙️ " + principal_filial)
col4.metric('Principal Vendedor: ', "🏃‍♂️ " + principal_vendedor)

st.divider()

col21, col22 = st.columns(2)

df_vendas_corte['dia'] = df_vendas_corte.index.date
venda_dia = df_vendas_corte.groupby('dia')['preco'].sum()
venda_dia.name = 'Valor Venda'

fig_line= px.line(venda_dia, title='Valor das Venda no Período Selecionado')\
    .update_layout(xaxis_title=None, 
                   yaxis_title=None,
                   showlegend =False
                  ).update_traces(line_color='green')

col21.plotly_chart(fig_line)

fig_pie = px.pie(df_vendas_corte,
                 names= analise_selecionada,
                 values='preco')

col22.plotly_chart(fig_pie)

st.divider()