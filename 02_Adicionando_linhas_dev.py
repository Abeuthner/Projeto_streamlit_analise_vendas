import streamlit as st
import pandas as pd
from pathlib import Path
import os
from math import sqrt
import datetime as dt



# Bloco para exibir mensagens salvas na "memória" da sessão
if 'success_message' in st.session_state:
    st.success(st.session_state.success_message)
    # Limpa a mensagem para não exibi-la novamente em futuras interações
    del st.session_state.success_message

st.set_page_config(
    layout='wide',
    page_title='Dashboar Vendas',
    page_icon="📊"
)


# --- Título do Dashboard ---
st.title("📊 Dashboard de Vendas")
st.markdown("---")

diretorio = Path(__file__).parent.parent / "datasets"

df_vendas = pd.read_csv(diretorio/"vendas.csv",
                        sep=";", decimal=",")

df_vendas['data'] = pd.to_datetime(df_vendas['data'])
df_vendas.set_index('data', inplace=True)


# --- Sidebar para Filtros ---
st.sidebar.header('Filtros')

df_filiais = pd.read_csv(diretorio/"filiais.csv",
                         sep=";", decimal=",", index_col=0)
df_produtos = pd.read_csv(diretorio/"produtos.csv",sep=";", decimal=",", index_col=0)


df_filiais['cidade/estado'] = df_filiais["cidade"] + \
    "/ " + df_filiais["estado"]


filtro_filial = sorted(df_filiais['cidade/estado'].to_list())
filial_selecionada = st.sidebar.selectbox('Filial: ', filtro_filial)

filtro_vendedor = df_filiais.loc[df_filiais["cidade/estado"]
                                 == filial_selecionada, 'vendedores'].iloc[0]
filtro_vendedor = filtro_vendedor.strip('][').replace("'", " ").split(', ')
vendedor_selecionado = st.sidebar.selectbox('Vendedor', filtro_vendedor)

filtro_produtos = df_produtos["nome"].to_list()
produto_selecionado = st.sidebar.selectbox('Produtos', filtro_produtos)

# Input de novas linhas
Nome_cliente = st.sidebar.text_input('Nome de Cliente')
genero = list(df_vendas['cliente_genero'].unique())
Genero_cliente = st.sidebar.selectbox('Genero Cliente', genero)
forma_pagamento = st.sidebar.selectbox(
    'Forma Pagamento', ['Boleto', 'Credito', 'Pix'], index=2)

# inserindo o botao para adicionar nova linha na lista

if st.sidebar.button('Adicionar nova venda'):
    nova_data_index = pd.Timestamp.now()
    prox_id = (df_vendas['id_venda'].max() + 1) if not df_vendas.empty else 1
    adicionar_venda = [prox_id,
                       filial_selecionada,
                       vendedor_selecionado,
                       produto_selecionado,
                       Nome_cliente,
                       Genero_cliente,
                       forma_pagamento]
    df_vendas.loc[nova_data_index] = adicionar_venda
    df_vendas.to_csv(diretorio/"vendas.csv", decimal=',', sep=';')
    st.success(f'Vendas Adicionadas - Novo_Id: {prox_id}')


# iniciando o painel de excluir linhas

# Filtro para selecionar a data a ser excluida
st.sidebar.divider()


st.sidebar.write('Excluir Linha')
unique_dates = sorted(pd.Series(df_vendas.index.date).unique(), reverse=True)
Data_Selecionada = st.sidebar.selectbox(label="Selecione uma data",
                                        options=unique_dates,
                                        index=None,
                                        placeholder="Selecione uma data",
                                        format_func=lambda date: date.strftime('%d/%m/%Y'))


# Mostrar o DataFrame filtrado na tela
if Data_Selecionada is None:
    st.dataframe(df_vendas)
elif Data_Selecionada:
    df_filtered = df_vendas[df_vendas.index.date == Data_Selecionada]

    # --- NOVO: Filtro de ID e Botão de Exclusão ---
    lista_id = df_filtered['id_venda'].tolist()
    filtro_id = st.sidebar.selectbox('Selecione um Id a ser excluido',
                                     options=lista_id,
                                     index=None,
                                     placeholder='Selecione um Id a ser excluido')

    if filtro_id:
        df_filtered_id = df_filtered.loc[(
            df_filtered['id_venda'] == filtro_id), :]
        st.dataframe(df_filtered_id)

        if st.sidebar.button('Exclui ID', type='primary'):
            Id_para_excluir = df_vendas.loc[(
                df_vendas['id_venda'] == filtro_id)].index
            df_vendas.drop(Id_para_excluir, inplace=True)
            df_vendas.to_csv(diretorio/"vendas.csv", sep=';', decimal=',')
            st.session_state.success_message = f"Venda com ID {Id_para_excluir} foi excluída com sucesso!"
            st.rerun()

    else:
        st.dataframe(df_filtered)




