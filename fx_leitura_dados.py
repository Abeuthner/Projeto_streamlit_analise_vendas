import streamlit as st
import pandas as pd
from pathlib import Path
import os
from math import sqrt
from datetime import datetime

COMISSAO = 0.08

def leitura_dados():
    if not 'dados' in st.session_state:
        diretorio = Path(__file__).parent / "datasets"
        df_vendas = pd.read_csv(diretorio/'vendas.csv', sep=";", decimal=',', index_col=0, parse_dates=True)
        df_produtos = pd.read_csv(diretorio/'produtos.csv', sep=";", decimal=',', index_col=0)
        df_filial = pd.read_csv(diretorio/'filiais.csv', sep=";", decimal=',', index_col=0)
        dados = {'df_vendas':df_vendas,
                'df_produtos': df_produtos,
                'df_filial': df_filial}
        st.session_state['caminho'] = diretorio
        st.session_state['dados'] = dados
        