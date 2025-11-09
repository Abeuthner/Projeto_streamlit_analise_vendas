import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta, date
import locale


# Define a localização para Português do Brasil
# Isso faz com que todas as funções de formatação usem as regras brasileiras (ponto, vírgula, R$)
# Você só precisa fazer isso uma vez no início do seu script.
try:
    locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
except locale.Error:
    # Em alguns sistemas, o locale pode ser diferente. Tentamos uma alternativa.
    locale.setlocale(locale.LC_ALL, 'Portuguese_Brazil.1252')


st.set_page_config(
    page_title='Dados_Vendas',

)

# CONSTANTES PARA CALCULOS

COMISSAO = 0.08


# CAMINHOS ARQUIVOS
diretorio = Path(__file__).parent.parent / "datasets"

df_vendas = pd.read_csv(diretorio/'vendas.csv', sep=';',
                        decimal=',', parse_dates=True, index_col=0)
df_filial = pd.read_csv(diretorio/'filiais.csv',
                        sep=';', decimal=',', index_col=0)
df_produtos = pd.read_csv(diretorio/'produtos.csv',
                          sep=';', decimal=',', index_col=0)

# MANIPULAÇÃO DOS DADOS
df_filial = df_filial.rename(columns={'cidade': 'filial'})
df_filial = df_filial[['estado', 'filial']]

df_produtos = df_produtos.rename(columns={'nome': 'produto'})
df_produtos = df_produtos[['produto', 'preco']]

df_vendas = df_vendas.reset_index()


df_vendas = df_vendas.merge(right=df_filial,
                            on='filial',
                            how='left'
                            )
df_vendas = df_vendas.merge(right=df_produtos,
                            on='produto',
                            how='left'
                            )
df_vendas = df_vendas.set_index('data')

# CALCULOS
df_vendas['comissao'] = round(df_vendas['preco']*COMISSAO, 2)


# FILTROS

st.sidebar.write('Filtros')

data_unica = pd.Series(df_vendas.index.date).unique()
data_dafault = data_unica.max()

filtro_data_inicial = st.sidebar.date_input('Data Inicial',
                                            value=data_dafault -
                                            timedelta(days=6),
                                            format='DD/MM/YYYY')

filtro_data_final = st.sidebar.date_input('Data Final',
                                          value=data_dafault,
                                          format='DD/MM/YYYY')


df_vendas_filtrado = df_vendas[(df_vendas.index.date >= filtro_data_inicial) & (
    df_vendas.index.date < filtro_data_final + timedelta(days=1))]

if df_vendas_filtrado.empty:
    st.warning('Verifique o Intervalo de datas selecionadas. Não há dados aqui!')
else:

    st.markdown('# Numeros Gerais')

    col1, col2 = st.columns(2)

    valor_vendas = df_vendas_filtrado['preco'].sum()
    valor_vendas = locale.currency(valor_vendas, grouping=True)
    col1.metric('Valor da venda no período', valor_vendas)

    Qtd_vendas = df_vendas_filtrado['id_venda'].count()
    # numero_formatado = locale.format_string('%d', valor_inteiro, grouping=True)
    Qtd_vendas = f'{Qtd_vendas:n}'
    col2.metric('Quantidade de venda', Qtd_vendas)

    st.divider()

    principal_filial = df_vendas_filtrado['filial'].value_counts().index[0]
    st.markdown(f'# Filial Destaque de Vendas: {principal_filial}')

    col1, col2 = st.columns(2)
    valor_vendas_principal_filial = df_vendas_filtrado[df_vendas_filtrado['filial']
                                                    == principal_filial]['preco'].sum()
    valor_vendas_principal_filial = locale.currency(
        valor_vendas_principal_filial, grouping=True)
    col1.metric('Valor da venda no período', valor_vendas_principal_filial)

    Qtd_vendas_principal_filial = df_vendas_filtrado[df_vendas_filtrado['filial']
                                                    == principal_filial]['id_venda'].count()
    Qtd_vendas_principal_filial = f'{Qtd_vendas_principal_filial:n}'
    col2.metric('Quantidade de venda', Qtd_vendas_principal_filial)

    st.divider()

    principal_vendedor = df_vendas_filtrado['vendedor'].value_counts().index[0]
    st.markdown(f'## Vendedor Destaque: {principal_vendedor}')

    col1, col2 = st.columns(2)
    valor_vendas_vendedor_destaque = df_vendas_filtrado[df_vendas_filtrado['vendedor']
                                                        == principal_vendedor]['preco'].sum()
    valor_vendas_vendedor_destaque = locale.currency(
        valor_vendas_vendedor_destaque, grouping=True)
    col1.metric('Valor da venda no período', valor_vendas_vendedor_destaque)

    Comissao = df_vendas_filtrado[df_vendas_filtrado['vendedor']
                                == principal_vendedor]['comissao'].sum()
    Comissao = locale.currency(Comissao, grouping=True)
    col2.metric('Comissao', Comissao)
