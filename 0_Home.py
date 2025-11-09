import pandas as pd
import streamlit as st

st.set_page_config(layout='centered')

st.sidebar.markdown('Desenvolvimento: `Amanda Beuthner`')
st.markdown('<h2 style="color:red; text-align:center;"> Bem vindo ao Analisador de Vendas</h2>', unsafe_allow_html=True)

st.divider()

st.markdown('''
            Esse projeto foi desenvolvido para ***Usuários de Excel***.

            Principais bibliotecas de desenvolvimento:

            -`Pandas:` para manipulação de dados em tabela;  
            -`Plotly:` para geração de gráficos;  
            -`Streamlit:` para criação de WebApp.
            ''')



