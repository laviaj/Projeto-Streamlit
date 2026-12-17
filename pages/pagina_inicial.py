# Importar as bibliotecas
import streamlit as st
from carregar_dados import obter_dados
from analises import indicadores_gerais, adesao_servicos, receita_por_contrato
from texto_relatorio  import num, pct
from graficos import VERDE, VERMELHO, AMARELO  # mesmas cores dos gráficos
from saudacao import titulo

# Campo do nome na sidebar (só nesta página).
# O valor inicial do campo é o nome já salvo, para não sumir ao voltar para esta página.
if 'campo_nome' not in st.session_state:
    st.session_state.campo_nome = st.session_state.usuario


def salvar_usuario():
    """Copia o nome digitado no campo para a sessão."""
    st.session_state.usuario = st.session_state.campo_nome.strip()


st.sidebar.text_input(
    label='Seu nome:',
    placeholder='Digite o seu nome',
    key='campo_nome',
    on_change=salvar_usuario,
    help='Aperte ENTER para salvar o nome na sessão'
)
if st.session_state.usuario:
    st.sidebar.success(f'Nome salvo: {st.session_state.usuario}')

# Estilo dos cartões (CSS). A cor de cada cartão é passada na função cartao().
st.markdown('''
<style>
.cartao {
    border: 1px solid rgba(128, 128, 128, 0.25);
    border-left: 6px solid var(--cor);
    border-radius: 10px;
    padding: 14px 16px;
    background: color-mix(in srgb, var(--cor) 12%, transparent);
    min-height: 128px;
}
.cartao .titulo  { font-size: 0.85rem; opacity: 0.8; margin-bottom: 4px; }
.cartao .valor   { font-size: 1.9rem; font-weight: 700; line-height: 1.2; }
.cartao .detalhe { font-size: 0.8rem; opacity: 0.7; margin-top: 4px; }
.cartao.pagina { min-height: 0; height: 100px; margin-bottom: 8px; }
.cartao.pagina .valor { font-size: 1.15rem; }
.cartao.pagina .detalhe { font-size: 0.85rem; }
.secao {
    font-size: 1.35rem; font-weight: 700; margin: 18px 0 10px 0;
    padding-left: 10px; border-left: 6px solid var(--cor);
}
</style>
''', unsafe_allow_html=True)


def cartao(coluna, titulo, valor, cor, detalhe=''):
    """Mostra um cartão colorido com um indicador dentro de uma coluna."""
    coluna.markdown(
        f'<div class="cartao" style="--cor: {cor};">'
        f'<div class="titulo">{titulo}</div>'
        f'<div class="valor">{valor}</div>'
        f'<div class="detalhe">{detalhe}</div>'
        f'</div>',
        unsafe_allow_html=True
    )


def titulo_secao(texto, cor):
    """Título de seção com uma barra colorida do lado."""
    st.markdown(f'<div class="secao" style="--cor: {cor};">{texto}</div>', unsafe_allow_html=True)


# Título da página
titulo('Relatório de Cancelamentos (Churn)')
st.markdown('Análise da base de clientes de uma empresa de telecomunicações para entender '
            '**quantos clientes cancelaram, por que cancelaram e quem tem mais risco de cancelar**, '
            'além de outras análises de receita, serviços e perfil dos clientes.')

# Carregar os dados (se a tabela ainda não foi enviada, a página para aqui com um aviso)
df = obter_dados()
ind = indicadores_gerais(df)

# ---------------------------------------------------------------------------
# Cálculos extras para a visão geral da empresa
# ---------------------------------------------------------------------------
receita = receita_por_contrato(df)
servicos = adesao_servicos(df)
contrato_top = df['Contract'].value_counts()
internet_pct = (df['Internet Service'] == 'Sim').mean() * 100
indicou_pct = (df['Number of Referrals'] > 0).mean() * 100
servico_extra = servicos[~servicos['Serviço'].isin(['Telefone', 'Internet'])].iloc[0]

# ---------------------------------------------------------------------------
# Visão geral da empresa
# ---------------------------------------------------------------------------
titulo_secao('Visão geral da empresa', VERDE)
colunas = st.columns(4)
cartao(colunas[0], 'Total de clientes', num(ind['total_clientes']), VERDE, 'base analisada')
cartao(colunas[1], 'Receita mensal', f'US$ {num(ind["receita_mensal_total"] / 1000, 1)} mil', VERDE,
       'soma das mensalidades')
cartao(colunas[2], 'Ticket médio', f'US$ {num(df["Monthly Charge"].mean(), 2)}', VERDE,
       'mensalidade média por cliente')
cartao(colunas[3], 'Receita acumulada', f'US$ {num(df["Total Revenue"].sum() / 1_000_000, 1)} mi', VERDE,
       'total já faturado com a base')

st.write('')
colunas = st.columns(4)
cartao(colunas[0], 'Contrato mais comum', contrato_top.index[0], AMARELO,
       f'{pct(contrato_top.iloc[0] / len(df) * 100)} dos clientes')
cartao(colunas[1], 'Clientes com internet', pct(internet_pct), AMARELO,
       'dos clientes contratam internet')
cartao(colunas[2], 'Idade média', f'{num(ind["idade_media"])} anos', AMARELO,
       f'{pct((df["Senior Citizen"] == "Sim").mean() * 100)} são idosos')
cartao(colunas[3], 'Indicaram amigos', pct(indicou_pct), AMARELO,
       'clientes com pelo menos 1 indicação')

# ---------------------------------------------------------------------------
# Botões para acessar as páginas
# ---------------------------------------------------------------------------
titulo_secao('Páginas do relatório', VERMELHO)
colunas = st.columns(4)
paginas = [
    ('Tabelas', 'Números detalhados em tabelas', './pages/tabelas.py'),
    ('Gráficos Estáticos', 'Visão geral, motivos, contrato, perfil e receita',
     './pages/graficos_estaticos.py'),
    ('Gráficos Interativos', 'Explore os dados e veja outras análises',
     './pages/graficos_interativos.py'),
    ('Relatório', 'Relatório completo e download em .txt', './pages/relatorio.py')
]
cor = VERMELHO  # todos os cartões de página no tom coral
for coluna, (titulo, descricao, caminho) in zip(colunas, paginas):
    with coluna:
        # Cartão colorido com o nome e a descrição da página
        st.markdown(
            f'<div class="cartao pagina" style="--cor: {cor};">'
            f'<div class="valor">{titulo}</div>'
            f'<div class="detalhe">{descricao}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
        if st.button('Acessar', width='stretch', key=caminho):
            st.switch_page(caminho)

st.caption(f'Base enviada: {len(df):,} clientes. Valores monetários em US$.'.replace(',', '.'))