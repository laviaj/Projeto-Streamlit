# Importar as bibliotecas
import streamlit as st
from graficos import Graficos
from saudacao import saudacao
from carregar_dados import obter_dados
from saudacao import titulo

# Saudação ao usuário
saudacao()

# Título da página
titulo('Gráficos Estáticos')
st.write('Visão geral dos cancelamentos: quantos clientes cancelaram, por quais motivos e quais '
         'características do contrato e do perfil estão mais ligadas ao churn. '
         'Use as abas para navegar entre os temas.')
st.divider()

# Carregar os dados e instanciar a classe de gráficos
df = obter_dados()
graficos = Graficos(df)

abas = st.tabs(['Visão geral', 'Motivos', 'Contrato e serviços', 'Perfil do cliente', 'Receita'])

with abas[0]:
    colunas = st.columns(2, border=True)
    with colunas[0]:
        graficos.status_estatico()
    with colunas[1]:
        graficos.permanencia_estatico()

    colunas = st.columns(2, border=True)
    with colunas[0]:
        graficos.mensalidade_estatico()
    with colunas[1]:
        graficos.boxplot_estatico('Tenure in Months', 'Tempo de contrato: cancelou x não cancelou',
                                  'Tempo de contrato (meses)')

with abas[1]:
    colunas = st.columns(2, border=True)
    with colunas[0]:
        graficos.categorias_estatico()
    with colunas[1]:
        graficos.motivos_estatico()

with abas[2]:
    # O usuário escolhe qual característica do contrato/serviço quer ver
    opcao = st.selectbox(
        label='Escolha a característica:',
        options=['Tipo de contrato', 'Tipo de internet', 'Oferta', 'Forma de pagamento',
                 'Tempo de permanência', 'Faixa de mensalidade', 'Quantidade de serviços',
                 'Fatura digital', 'Segurança online', 'Suporte premium', 'Dados ilimitados',
                 'Contrato x tipo de internet (mapa de calor)'],
        key='opcao_contrato'
    )
    with st.container(border=True):
        if opcao == 'Contrato x tipo de internet (mapa de calor)':
            graficos.mapa_calor_estatico()
        else:
            graficos.taxa_destaque_estatico(opcao)

with abas[3]:
    # O usuário escolhe qual característica do perfil quer ver
    opcao = st.selectbox(
        label='Escolha a característica:',
        options=['Faixa etária', 'Nota de satisfação', 'Gênero', 'Idoso', 'Casado(a)',
                 'Possui dependentes', 'Indicou um amigo'],
        key='opcao_perfil'
    )
    with st.container(border=True):
        graficos.taxa_destaque_estatico(opcao)

with abas[4]:
    colunas = st.columns(2, border=True)
    with colunas[0]:
        graficos.receita_estatico()
    with colunas[1]:
        graficos.boxplot_estatico('Total Revenue', 'Receita total por cliente: cancelou x não cancelou',
                                  'Receita total (US$)')