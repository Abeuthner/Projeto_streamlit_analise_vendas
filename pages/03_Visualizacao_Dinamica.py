import streamlit as st
import pandas as pd
from pathlib import Path
import os
from math import sqrt
from datetime import datetime
import locale
from fx_leitura_dados import leitura_dados, COMISSAO

# Define a localização para Português do Brasil
# Isso faz com que todas as funções de formatação usem as regras brasileiras (ponto, vírgula, R$)
# Você só precisa fazer isso uma vez no início do seu script.
try:
    locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
except locale.Error:
    # Em alguns sistemas, o locale pode ser diferente. Tentamos uma alternativa.
    locale.setlocale(locale.LC_ALL, 'Portuguese_Brazil.1252')

COLUNAS_ANALISES = ['filial', 'vendedor', 'produto', 'cliente_genero', 'forma_pagamento']
COLUNAS_VALOR = ['preco', 'comissao']
FUNCOES_AGG = {'soma': 'sum', 'contagem': 'count'}

st.set_page_config(layout='wide')

#recarregando dados 
leitura_dados()

df_vendas = st.session_state['dados']['df_vendas']
df_produtos = st.session_state['dados']['df_produtos']
df_filial = st.session_state['dados']['df_filial']
caminho = st.session_state['caminho']

#fazendo mergem, df_vendas, com df_produtos para pegar o preço 

df_produtos = df_produtos.rename(columns = {"nome" : 'produto'})
df_vendas = df_vendas.reset_index()
df_vendas = df_vendas.merge(df_produtos[['produto', 'preco']],
                            on= 'produto',
                            how = 'left')
df_vendas = df_vendas.set_index('data')
df_vendas['comissao'] = df_vendas['preco'] * COMISSAO

#sidebar
Selecao_indices = st.sidebar.multiselect('Selecione o Índice', COLUNAS_ANALISES)
selecao_colunas_analises = st.sidebar.multiselect('Selecione as Colunas que deseja Analisar: ', [x for x in COLUNAS_ANALISES if x not in Selecao_indices])

selecao_valores_a_analisar = st.sidebar.selectbox('Selecione os Valores: ', COLUNAS_VALOR)

selecione_funcao_agregacao = st.sidebar.selectbox('Selecione a função Agregação: ', list(FUNCOES_AGG.keys()))

# [INÍCIO DA CORREÇÃO]

# --- Correção da Lógica ---
# Verificamos se as listas dos 'multiselect' NÃO estão vazias.
# A forma mais limpa de verificar se uma lista está vazia é usando 'not'.
# Se 'Selecao_indices' ESTIVER VAZIA ou 'selecao_colunas_analises' ESTIVER VAZIA:
if not Selecao_indices or not selecao_colunas_analises:
    st.info('ℹ️ Por favor, selecione os itens na barra lateral para gerar a análise.')

# 'elif' vira 'else', pois é a única outra possibilidade (ambas as listas estão preenchidas)
else:
    # Pega o nome da função real (ex: 'sum')
    nome_funcao_agg = FUNCOES_AGG[selecione_funcao_agregacao]
    
    vendas_pivotadas = pd.pivot_table(df_vendas,
                                      index=Selecao_indices,
                                      columns=selecao_colunas_analises,
                                      values=selecao_valores_a_analisar,
                                      aggfunc=nome_funcao_agg)
    
    # Adiciona a coluna e linha de 'TOTAL GERAL' (Calcula ANTES de formatar)
    vendas_pivotadas['TOTAL GERAL'] = vendas_pivotadas.sum(axis=1)
    vendas_pivotadas.loc['TOTAL GERAL'] = vendas_pivotadas.sum(axis=0).to_list()

    # --- Bloco de Formatação (da pergunta anterior) ---
    
    # Verificamos qual função de agregação foi usada ('sum' ou 'count')
    if nome_funcao_agg == 'sum':
        # Se for 'soma', formatamos como MOEDA (R$)
        df_formatado = vendas_pivotadas.applymap(lambda x: locale.currency(x, grouping=True))

    elif nome_funcao_agg == 'count':
        # Se for 'contagem', formatamos como NÚMERO INTEIRO
        df_formatado = vendas_pivotadas.applymap(lambda x: locale.format_string("%d", x, grouping=True))

    else:
        df_formatado = vendas_pivotadas

    # Exibe o DataFrame JÁ FORMATADO
    st.dataframe(df_formatado)

# [FIM DA CORREÇÃO]
   

  
  