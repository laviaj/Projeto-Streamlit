# Importar as bibliotecas
import streamlit as st
from analises import DIMENSOES
from graficos import Graficos
from saudacao import saudacao
from carregar_dados import obter_dados
from saudacao import titulo

# Saudação ao usuário
saudacao()

# Título da página
titulo('Gráficos Interativos')
st.write('Explore os dados de cancelamento de forma interativa: passe o mouse sobre os gráficos '
         'para ver os valores, clique na legenda para esconder ou mostrar itens e use o zoom '
         'para ver detalhes.')
st.divider()

# Carregar os dados e instanciar a classe de gráficos
df = obter_dados()
graficos = Graficos(df)

abas = st.tabs(['Visão geral', 'Motivos', 'Explorar taxa de churn', 'Distribuições', 'Cidades',
                'Outras análises'])

with abas[0]:
    colunas = st.columns(2, border=True)
    with colunas[0]:
        graficos.status_interativo()
    with colunas[1]:
        graficos.taxa_interativo('Tempo de permanência')

with abas[1]:
    with st.container(border=True):
        graficos.motivos_interativo()

with abas[2]:
    # O usuário escolhe a característica que quer analisar
    dimensao = st.selectbox(
        label='Escolha a característica:',
        options=list(DIMENSOES.keys()),
        index=0
    )
    with st.container(border=True):
        graficos.taxa_interativo(dimensao)

with abas[3]:
    metricas = {
        'Mensalidade (US$)': 'Monthly Charge',
        'Tempo de contrato (meses)': 'Tenure in Months',
        'Receita total (US$)': 'Total Revenue',
        'Idade': 'Age',
        'Download médio (GB/mês)': 'Avg Monthly GB Download',
        'CLTV (valor do cliente)': 'CLTV'
    }
    metrica = st.selectbox(label='Escolha a métrica:', options=list(metricas.keys()))
    colunas = st.columns(2, border=True)
    with colunas[0]:
        graficos.histograma_interativo(metricas[metrica], f'Histograma: {metrica}', metrica)
    with colunas[1]:
        graficos.boxplot_interativo(metricas[metrica], f'Boxplot: {metrica}', metrica)

    with st.container(border=True):
        graficos.dispersao_interativo()

with abas[4]:
    with st.container(border=True):
        graficos.mapa_interativo()
    with st.container(border=True):
        graficos.cidades_interativo()

with abas[5]:
    st.caption('Análises da base inteira de clientes (não só de quem cancelou): perfil, receita, '
               'serviços contratados, consumo de internet e indicações.')
    analise = st.radio(
        label='Escolha a análise:',
        options=['Perfil da base', 'Receita', 'Serviços contratados', 'Consumo de internet',
                 'Indicações de amigos'],
        horizontal=True,
        key='outras_analises'
    )
    with st.container(border=True):
        if analise == 'Perfil da base':
            caracteristica = st.selectbox(
                label='Característica:',
                options=['Tipo de contrato', 'Forma de pagamento', 'Tipo de internet', 'Oferta',
                         'Faixa etária', 'Gênero', 'Nota de satisfação', 'Quantidade de serviços',
                         'Tempo de permanência'],
                key='perfil_base'
            )
            graficos.clientes_por_interativo(caracteristica)
        elif analise == 'Receita':
            caracteristica = st.selectbox(
                label='Característica:',
                options=['Tipo de contrato', 'Tipo de internet', 'Forma de pagamento', 'Oferta',
                         'Faixa etária', 'Tempo de permanência'],
                key='receita_base'
            )
            graficos.receita_por_interativo(caracteristica)
        elif analise == 'Serviços contratados':
            graficos.adesao_servicos_interativo()
        elif analise == 'Consumo de internet':
            graficos.consumo_internet_interativo()
        else:
            graficos.indicacoes_interativo()