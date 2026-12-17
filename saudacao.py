# Importar o Streamlit
import streamlit as st
from graficos import VIOLETA


# Título da página na cor VIOLETA
def titulo(texto):
    st.markdown(f'<h1 style="color: {VIOLETA};">{texto}</h1>', unsafe_allow_html=True)


# Subtítulo na cor VIOLETA
def subtitulo(texto):
    st.markdown(f'<h3 style="color: {VIOLETA};">{texto}</h3>', unsafe_allow_html=True)


# Saudação com o nome do usuário salvo na sessão (sem cor, padrão do Streamlit)
def saudacao():
    usuario = st.session_state.get('usuario', '')
    if usuario:
        st.subheader(f'Olá, {usuario}! 👋')
    else:
        st.info('Olá! Digite o seu nome na Página Inicial para personalizar o relatório.')