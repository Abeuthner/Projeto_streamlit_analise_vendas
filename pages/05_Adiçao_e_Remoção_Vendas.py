import streamlit as st
import pandas as pd
from pathlib import Path
import os
from math import sqrt
from datetime import datetime
from fx_leitura_dados import leitura_dados

st.set_page_config(layout='wide')

# Adicione este bloco:
if 'success_message' in st.session_state and st.session_state.success_message:
    st.success(st.session_state.success_message)
    # Limpa o estado
    st.session_state.success_message = ''

leitura_dados()

df_vendas = st.session_state['dados']['df_vendas']
df_produtos = st.session_state['dados']['df_produtos']
df_filial = st.session_state['dados']['df_filial']
caminho = st.session_state['caminho']

#sidebar
st.sidebar.markdown('## Adição de Vendas')

df_filial["cidade/Estado"] = df_filial['cidade'] +"/ "+ df_filial['estado']

filial = sorted(df_filial["cidade/Estado"].unique())
selecao_filial = st.sidebar.selectbox('Selecione a filial desejada:', filial)

Vendedor = df_filial.loc[df_filial['cidade/Estado'] == selecao_filial, 'vendedores'].iloc[0]
Vendedor = Vendedor.strip('][').replace("'","").split(",")
vendedor_selecionado =st.sidebar.selectbox('Selecione o vendedor:', Vendedor)

produto = sorted(df_produtos['nome'].unique())
produto_selecionado = st.sidebar.selectbox('Selecione o produto:', produto)

#incluindo dados da nova linha
Cliente_informado = st.sidebar.text_input('Informe o Nome do Cliente: ')

genero = ['masculino', 'feminino']
Genero_Selecionado = st.sidebar.selectbox('Selecione o genero:', genero)

forma_pgt = ['boleto', 'credito', 'pix']
forma_pgto_selecionada = st.sidebar.selectbox('Selecione a Forma Pgto:', forma_pgt)

#botao_adicionar_venda
botao_adiciona_venda = st.sidebar.button('Adicionar Venda')

if botao_adiciona_venda:
    nova_data_index = pd.Timestamp.now()
    prox_id = (df_vendas['id_venda'].max() + 1) if not df_vendas.empty else 1
    lista_adcionar = [prox_id ,
                      selecao_filial.split('/')[0],
                      vendedor_selecionado,
                      produto_selecionado,
                      Cliente_informado,
                      Genero_Selecionado,
                      forma_pgto_selecionada
                      ]
    
    df_vendas.loc[nova_data_index ] = lista_adcionar
    df_vendas.to_csv(caminho/ 'vendas.csv', decimal = ',', sep = ';')
    st.success(f'Vendas Adicionadas - Novo_Id: {prox_id}')
    

# Removendo linhas
st.sidebar.divider()
st.sidebar.markdown('## Venda a Excluir: ')

unique_dates = sorted(pd.Series(df_vendas.index.date).unique(), reverse=True)
Data_Selecionada = st.sidebar.selectbox(label="Selecione uma data",
                                        options=unique_dates,
                                        index=None,
                                        placeholder="Selecione uma data",
                                        format_func=lambda date: date.strftime('%d/%m/%Y'))

# Mostrar o DataFrame filtrado na tela
if Data_Selecionada is None:
    st.dataframe(df_vendas, height= 800)
elif Data_Selecionada:
    df_filtered = df_vendas[df_vendas.index.date == Data_Selecionada]

    #filtrando o Index 
    Id_filtered = df_filtered['id_venda'].to_list()
    selecao_id_excluir = st.sidebar.selectbox("Selecione o Id_Venda a ser Excluido:", Id_filtered, index=None)

    if selecao_id_excluir is None:
        st.dataframe(df_filtered)
    elif selecao_id_excluir:
        df_filtered = df_filtered[df_filtered['id_venda'] == selecao_id_excluir]
        

        # inserindo o botao
        botao_excluir = st.sidebar.button('Excluir Venda', type= 'primary')

        if botao_excluir:
            Id_para_excluir = df_vendas.loc[(df_vendas['id_venda'] == selecao_id_excluir)].index
            df_vendas.drop(Id_para_excluir, inplace=True)
            df_vendas.to_csv(caminho/"vendas.csv", sep=';', decimal=',')
            st.session_state.success_message = f"Venda com ID {selecao_id_excluir} foi excluída com sucesso!"
            st.rerun()
        else:
           st.dataframe(df_filtered)



          
            

    

    
    

   
   






     

