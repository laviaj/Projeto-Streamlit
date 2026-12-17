# Importar as bibliotecas
import streamlit as st
from saudacao import saudacao
from texto_relatorio import gerar_relatorio
from carregar_dados import obter_dados
from saudacao import titulo

# Saudação ao usuário
saudacao()

# Título da página
titulo('Relatório')
st.write('Relatório completo dos cancelamentos. Leia abaixo ou baixe em um arquivo de texto.')
st.divider()

# Carregar os dados e gerar o relatório
df = obter_dados()
texto = gerar_relatorio(df, st.session_state.get('usuario', ''))

# Campo para o usuário escolher o nome do arquivo
nome_arquivo = st.text_input(
    label='Nome do arquivo:',
    value='relatorio_churn',          # nome que já vem preenchido
    help='Digite o nome sem a extensão. O arquivo será salvo como .txt'
)

# Se o campo ficar vazio, usa o nome padrão
if not nome_arquivo.strip():
    nome_arquivo = 'relatorio_churn'

# Botão de download do relatório (.txt)
st.download_button(
    label='Baixar relatório (.txt)',
    data=texto.encode('utf-8'),
    file_name=f'{nome_arquivo}.txt',
    mime='text/plain',
    icon=':material/download:',
    type='primary',
    width='stretch'
)

# Mostrar o mesmo relatório no site
with st.container(border=True):
    st.code(texto, language=None)
