# Importar as bibliotecas
import pandas as pd
import streamlit as st

# Colunas do arquivo original que o relatório usa para poder importar ele sem erro
COLUNAS_NECESSARIAS = [
    'Customer ID', 'Gender', 'Age', 'Senior Citizen', 'Married', 'Dependents', 'City',
    'Latitude', 'Longitude', 'Referred a Friend', 'Number of Referrals', 'Tenure in Months',
    'Offer', 'Phone Service', 'Multiple Lines', 'Internet Service', 'Internet Type',
    'Avg Monthly GB Download', 'Online Security', 'Online Backup', 'Device Protection Plan',
    'Premium Tech Support', 'Streaming TV', 'Streaming Movies', 'Streaming Music',
    'Unlimited Data', 'Contract', 'Paperless Billing', 'Payment Method', 'Monthly Charge',
    'Total Charges', 'Total Refunds', 'Total Revenue', 'Satisfaction Score', 'Customer Status',
    'Churn Label', 'Churn Score', 'CLTV', 'Churn Category', 'Churn Reason'
]

# Traduções dos valores
SIM_NAO = {'Yes': 'Sim', 'No': 'Não'}

STATUS = {'Stayed': 'Permaneceu', 'Churned': 'Cancelou', 'Joined': 'Novo cliente'}

GENERO = {'Male': 'Masculino', 'Female': 'Feminino'}

CONTRATO = {'Month-to-Month': 'Mensal', 'One Year': 'Anual', 'Two Year': 'Bienal'}

TIPO_INTERNET = {'Fiber Optic': 'Fibra óptica', 'DSL': 'DSL', 'Cable': 'Cabo'}

PAGAMENTO = {
    'Bank Withdrawal': 'Débito em conta',
    'Credit Card': 'Cartão de crédito',
    'Mailed Check': 'Boleto/cheque'
}

CATEGORIA_CHURN = {
    'Competitor': 'Concorrência',
    'Attitude': 'Atendimento',
    'Dissatisfaction': 'Insatisfação',
    'Price': 'Preço',
    'Other': 'Outros'
}

MOTIVO_CHURN = {
    'Competitor had better devices': 'Concorrente tinha aparelhos melhores',
    'Competitor made better offer': 'Concorrente fez oferta melhor',
    'Attitude of support person': 'Atitude do atendente de suporte',
    "Don't know": 'Não sabe',
    'Competitor offered more data': 'Concorrente ofereceu mais dados',
    'Competitor offered higher download speeds': 'Concorrente ofereceu mais velocidade',
    'Attitude of service provider': 'Atitude da empresa',
    'Price too high': 'Preço muito alto',
    'Product dissatisfaction': 'Insatisfação com o produto',
    'Network reliability': 'Instabilidade da rede',
    'Long distance charges': 'Tarifas de longa distância',
    'Service dissatisfaction': 'Insatisfação com o serviço',
    'Moved': 'Mudou de endereço',
    'Extra data charges': 'Cobrança de dados extras',
    'Limited range of services': 'Poucas opções de serviço',
    'Poor expertise of online support': 'Suporte online pouco preparado',
    'Lack of affordable download/upload speed': 'Falta de velocidade a preço acessível',
    'Lack of self-service on Website': 'Falta de autoatendimento no site',
    'Poor expertise of phone support': 'Suporte por telefone pouco preparado',
    'Deceased': 'Falecimento'
}

# Serviços adicionais (usados para contar quantos serviços o cliente tem)
SERVICOS = [
    'Phone Service', 'Multiple Lines', 'Internet Service', 'Online Security', 'Online Backup',
    'Device Protection Plan', 'Premium Tech Support', 'Streaming TV', 'Streaming Movies',
    'Streaming Music', 'Unlimited Data'
]

# Retorna a lista de colunas necessárias que não estão na tabela enviada.
def colunas_faltando(df):
    return [coluna for coluna in COLUNAS_NECESSARIAS if coluna not in df.columns]

#Lê o arquivo enviado (CSV ou Excel)
@st.cache_data(show_spinner='Processando arquivo...')
def carregar_arquivo(upload):
    if upload.name.endswith('.csv'):
        df = pd.read_csv(upload)
    else:
        df = pd.read_excel(upload)
    return df

#Traduz os valores, trata os ausentes e cria colunas de apoio.
@st.cache_data(show_spinner='Tratando a base de dados...')
def tratar_dados(df):
    df = df.copy()
    # Traduzir os valores Yes/No
    colunas_sim_nao = SERVICOS + ['Senior Citizen', 'Married', 'Dependents', 'Referred a Friend',
                                  'Paperless Billing', 'Churn Label']
    for coluna in colunas_sim_nao:
        df[coluna] = df[coluna].replace(SIM_NAO)

    # Traduzir os valores das demais colunas categóricas
    df['Customer Status'] = df['Customer Status'].replace(STATUS)
    df['Gender'] = df['Gender'].replace(GENERO)
    df['Contract'] = df['Contract'].replace(CONTRATO)
    df['Internet Type'] = df['Internet Type'].replace(TIPO_INTERNET)
    df['Payment Method'] = df['Payment Method'].replace(PAGAMENTO)
    df['Churn Category'] = df['Churn Category'].replace(CATEGORIA_CHURN)
    df['Churn Reason'] = df['Churn Reason'].replace(MOTIVO_CHURN)

    # Tratar valores ausentes (fillna)
    df['Offer'] = df['Offer'].fillna('Sem oferta').str.replace('Offer', 'Oferta')
    df['Internet Type'] = df['Internet Type'].fillna('Sem internet')
    # Categoria e motivo só existem para quem cancelou; os demais ficam como "Não se aplica"
    df['Churn Category'] = df['Churn Category'].fillna('Não se aplica')
    df['Churn Reason'] = df['Churn Reason'].fillna('Não se aplica')

    # Colunas de apoio (novas)
    df['Churn Flag'] = (df['Churn Label'] == 'Sim').astype(int)  # 1 = cancelou, 0 = não cancelou
    df['Number of Services'] = (df[SERVICOS] == 'Sim').sum(axis=1)

    df['Age Group'] = pd.cut(
        df['Age'],
        bins=[0, 29, 39, 49, 59, 69, 120],
        labels=['Até 29', '30 a 39', '40 a 49', '50 a 59', '60 a 69', '70 ou mais']
    )
    df['Tenure Group'] = pd.cut(
        df['Tenure in Months'],
        bins=[0, 6, 12, 24, 36, 48, 60, 72],
        labels=['Até 6 meses', '7 a 12 meses', '13 a 24 meses', '25 a 36 meses',
                '37 a 48 meses', '49 a 60 meses', '61 a 72 meses']
    )
    df['Monthly Charge Group'] = pd.cut(
        df['Monthly Charge'],
        bins=[0, 30, 50, 70, 90, 200],
        labels=['Até 30', '30 a 50', '50 a 70', '70 a 90', 'Acima de 90']
    )

    return df

#Usado no começo das páginas: devolve a tabela tratada ou para a página com um aviso.
def obter_dados():
    df = st.session_state.get('df')
    if df is None:
        st.warning('Nenhuma tabela foi enviada ainda. Envie o arquivo na página Tabelas.')
        st.page_link('./pages/tabelas.py', label='Ir para a página Tabelas', icon=':material/table:')
        st.stop()
    return df

#Usado no começo das páginas: devolve a tabela tratada ou para a página com um aviso.
def enviar_tabela():
    # Esconder o texto padrão " CSV, XLSX" do campo de envio
    st.markdown(
        '<style>[data-testid="stFileUploaderDropzoneInstructions"] {display: none;}</style>',
        unsafe_allow_html=True
    )

    upload = st.file_uploader(
        label='Enviar a tabela (CSV ou XLSX):',
        type=['csv', 'xlsx'],
        help='Envie o arquivo '
    )

    # Se um arquivo foi enviado, ler, conferir as colunas e salvar na sessão
    if upload is not None:
        df_original = carregar_arquivo(upload)
        faltando = colunas_faltando(df_original)
        if faltando:
            st.error('A tabela enviada não tem estas colunas: ' + ', '.join(faltando))
        else:
            st.session_state.df = tratar_dados(df_original)
            st.session_state.nome_arquivo = upload.name

    # Mostrar qual tabela está em uso (ela continua salva mesmo trocando de página)
    if st.session_state.get('df') is not None:
        st.success(f'Tabela em uso: {st.session_state.nome_arquivo} '
                   f'({len(st.session_state.df):,} linhas)'.replace(',', '.'))
