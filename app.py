# Importar as bibliotecas
import streamlit as st
from carregar_dados import carregar_arquivo, tratar_dados, colunas_faltando

# Configurações gerais do site (vale para todas as páginas)
st.set_page_config(
    page_title='Lavínia-Aranha-Jacometo..streamlit.app',
    page_icon=':chart_with_downwards_trend:',
    layout='wide'
)

# Salvar o nome do usuário na sessão
if 'usuario' not in st.session_state:
    st.session_state.usuario = ''
if 'campo_nome' not in st.session_state:
    st.session_state.campo_nome = st.session_state.usuario

#Copia o nome digitado no campo para a sessão.
def salvar_usuario():
    st.session_state.usuario = st.session_state.campo_nome.strip()


# Páginas de navegação (aparecem na sidebar)
pg = st.navigation(
    [
        st.Page('./pages/pagina_inicial.py', title='Página Inicial', icon=':material/home:'),
        st.Page('./pages/tabelas.py', title='Tabelas', icon=':material/table:'),
        st.Page('./pages/graficos_estaticos.py', title='Gráficos Estáticos', icon=':material/bar_chart:'),
        st.Page('./pages/graficos_interativos.py', title='Gráficos Interativos', icon=':material/monitoring:'),
        st.Page('./pages/relatorio.py', title='Relatório', icon=':material/description:')
    ]
)

# Criar na sessão as informações que precisam passar de uma página para outra
if 'usuario' not in st.session_state:
    st.session_state.usuario = ''          # nome do usuário (salvo na Página Inicial)
if 'df' not in st.session_state:
    st.session_state.df = None             # tabela tratada (enviada na página Tabelas)
if 'nome_arquivo' not in st.session_state:
    st.session_state.nome_arquivo = ''     # nome do arquivo enviado

pg.run()

