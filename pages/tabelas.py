# Importar as bibliotecas
import streamlit as st
import analises
from carregar_dados import obter_dados, enviar_tabela
from saudacao import saudacao, titulo, subtitulo

# Saudação ao usuário
saudacao()

# Título da página
titulo('Tabelas')
st.write('Todas as tabelas estão no modo estático (somente leitura).')
st.divider()

# Envio da tabela (só nesta página)
enviar_tabela()
if st.session_state.df is None:
    st.info('Envie a tabela acima para ver as análises em todas as páginas do site.')
    st.stop()
st.divider()

# Carregar os dados
df = obter_dados()


def mostrar_tabela(tabela, decimais=1):
    """Mostra a tabela estática com números no padrão brasileiro."""
    estilo = tabela.style.format(precision=decimais, thousands='.', decimal=',')
    st.dataframe(estilo, hide_index=True, width='stretch')


abas = st.tabs(['Cancelamentos', 'Motivos', 'Contrato e serviços', 'Perfil do cliente',
                'Receita e cidades', 'Base de dados'])

# Aba 1: visão geral dos cancelamentos
with abas[0]:
    subtitulo('Clientes por status')
    mostrar_tabela(analises.resumo_status(df))

    subtitulo('Quem cancela x quem fica (médias)')
    mostrar_tabela(analises.comparativo_status(df), 2)

# Aba 2: motivos
with abas[1]:
    subtitulo('Categorias de cancelamento')
    mostrar_tabela(analises.categorias_churn(df), 2)

    subtitulo('Motivos detalhados de cancelamento')
    mostrar_tabela(analises.motivos_churn(df), 2)

# Aba 3: contrato e serviços
with abas[2]:
    for nome in ['Tipo de contrato', 'Tipo de internet', 'Oferta', 'Forma de pagamento',
                 'Tempo de permanência', 'Quantidade de serviços']:
        subtitulo(f'Taxa de churn por {nome.lower()}')
        mostrar_tabela(analises.taxa_churn_por(df, analises.DIMENSOES[nome], nome), 2)

    subtitulo('Taxa de churn (%): contrato x tipo de internet')
    st.dataframe(analises.churn_contrato_internet(df).style.format(precision=1, decimal=','),
                 width='stretch')

    subtitulo('Adesão aos serviços e churn')
    mostrar_tabela(analises.adesao_servicos(df))

# Aba 4: perfil
with abas[3]:
    subtitulo('Perfil dos clientes')
    mostrar_tabela(analises.perfil_clientes(df))

    for nome in ['Faixa etária', 'Nota de satisfação', 'Idoso', 'Casado(a)', 'Possui dependentes',
                 'Indicou um amigo']:
        subtitulo(f'Taxa de churn por {nome.lower()}')
        mostrar_tabela(analises.taxa_churn_por(df, analises.DIMENSOES[nome], nome), 2)

# Aba 5: receita e cidades
with abas[4]:
    subtitulo('Receita por tipo de contrato')
    mostrar_tabela(analises.receita_por_contrato(df), 2)

    subtitulo('Cidades com pelo menos 30 clientes')
    mostrar_tabela(analises.cidades(df), 2)

# Aba 6: amostra da base tratada
with abas[5]:
    subtitulo('Base de dados tratada')
    st.write(f'{len(df):,} linhas e {df.shape[1]} colunas.'.replace(',', '.'))
    st.dataframe(df, hide_index=True, width='stretch')

    subtitulo('Estatísticas das colunas numéricas (describe)')
    st.dataframe(df.describe().T.style.format(precision=2, thousands='.', decimal=','),
                 width='stretch')
