# Importar o Pandas
import pandas as pd

# Dimensões que podem ser usadas para calcular a taxa de cancelamento
DIMENSOES = {
    'Tipo de contrato': 'Contract',
    'Tipo de internet': 'Internet Type',
    'Oferta': 'Offer',
    'Forma de pagamento': 'Payment Method',
    'Tempo de permanência': 'Tenure Group',
    'Faixa etária': 'Age Group',
    'Faixa de mensalidade': 'Monthly Charge Group',
    'Nota de satisfação': 'Satisfaction Score',
    'Quantidade de serviços': 'Number of Services',
    'Gênero': 'Gender',
    'Idoso': 'Senior Citizen',
    'Casado(a)': 'Married',
    'Possui dependentes': 'Dependents',
    'Indicou um amigo': 'Referred a Friend',
    'Fatura digital': 'Paperless Billing',
    'Segurança online': 'Online Security',
    'Suporte premium': 'Premium Tech Support',
    'Dados ilimitados': 'Unlimited Data'
}

#Retorna um dicionário com os principais números da base.
def indicadores_gerais(df):
    cancelados = df[df['Churn Flag'] == 1]
    ativos = df[df['Churn Flag'] == 0]

    return {
        'total_clientes': len(df),
        'cancelaram': len(cancelados),
        'permaneceram': int((df['Customer Status'] == 'Permaneceu').sum()),
        'novos': int((df['Customer Status'] == 'Novo cliente').sum()),
        'taxa_churn': len(cancelados) / len(df) * 100,
        'mensalidade_perdida': cancelados['Monthly Charge'].sum(),
        'receita_mensal_total': df['Monthly Charge'].sum(),
        'receita_total_cancelados': cancelados['Total Revenue'].sum(),
        'Total Revenue': df['Total Revenue'].sum(),
        'cltv_perdido': cancelados['CLTV'].sum(),
        'ticket_medio_cancelados': cancelados['Monthly Charge'].mean(),
        'ticket_medio_ativos': ativos['Monthly Charge'].mean(),
        'permanencia_media_cancelados': cancelados['Tenure in Months'].mean(),
        'permanencia_media_ativos': ativos['Tenure in Months'].mean(),
        'satisfacao_media_cancelados': cancelados['Satisfaction Score'].mean(),
        'satisfacao_media_ativos': ativos['Satisfaction Score'].mean(),
        'idade_media': df['Age'].mean(),
        'cancelaram_1o_ano': int((cancelados['Tenure in Months'] <= 12).sum())
    }

#Quantidade e percentual de clientes em cada status.
def resumo_status(df):
    tabela = df['Customer Status'].value_counts().to_frame('Clientes')
    tabela['% do total'] = tabela['Clientes'] / tabela['Clientes'].sum() * 100
    tabela.index.name = 'Status'
    return tabela.reset_index()

#Categorias de cancelamento (só clientes que cancelaram).
def categorias_churn(df):
    cancelados = df[df['Churn Flag'] == 1]
    tabela = cancelados['Churn Category'].value_counts().to_frame('Clientes')
    tabela['% dos cancelamentos'] = tabela['Clientes'] / tabela['Clientes'].sum() * 100
    tabela['Mensalidade perdida (US$)'] = cancelados.groupby('Churn Category')['Monthly Charge'].sum()
    tabela.index.name = 'Categoria'
    return tabela.reset_index()

#Motivos detalhados de cancelamento, do mais ao menos frequente.
def motivos_churn(df):
    cancelados = df[df['Churn Flag'] == 1]
    # Um mesmo motivo pode aparecer em mais de uma categoria; usamos a categoria mais frequente
    tabela = (cancelados.groupby('Churn Reason')
              .agg(categoria=('Churn Category', lambda x: x.mode()[0]),
                   Clientes=('Customer ID', 'count'),
                   mensalidade_perdida=('Monthly Charge', 'sum'))
              .reset_index()
              .sort_values('Clientes', ascending=False))
    tabela['% dos cancelamentos'] = tabela['Clientes'] / tabela['Clientes'].sum() * 100
    tabela = tabela.rename(columns={
        'Churn Reason': 'Motivo',
        'categoria': 'Categoria',
        'mensalidade_perdida': 'Mensalidade perdida (US$)'
    })
    return tabela[['Motivo', 'Categoria', 'Clientes', '% dos cancelamentos',
                   'Mensalidade perdida (US$)']]

#Clientes, cancelamentos e taxa de cancelamento (%) para cada valor de uma coluna.
def taxa_churn_por(df, coluna, nome=None):

    tabela = (df.groupby(coluna, observed=True)
              .agg(Clientes=('Customer ID', 'count'),
                   Cancelaram=('Churn Flag', 'sum'),
                   mensalidade_media=('Monthly Charge', 'mean'))
              .reset_index())
    tabela['Taxa de churn (%)'] = tabela['Cancelaram'] / tabela['Clientes'] * 100
    tabela = tabela.rename(columns={
        coluna: nome or coluna,
        'mensalidade_media': 'Mensalidade média (US$)'
    })
    return tabela

#Médias das principais métricas para quem cancelou x quem não cancelou.
def comparativo_status(df):
    tabela = df.pivot_table(
        index='Churn Label',
        values=['Age', 'Tenure in Months', 'Monthly Charge', 'Total Revenue', 'Satisfaction Score',
                'Number of Services', 'Number of Referrals', 'Avg Monthly GB Download', 'CLTV'],
        aggfunc='mean'
    ).T
    tabela = tabela.rename(index={
        'Age': 'Idade média',
        'Tenure in Months': 'Tempo de contrato (meses)',
        'Monthly Charge': 'Mensalidade (US$)',
        'Total Revenue': 'Receita total por cliente (US$)',
        'Satisfaction Score': 'Nota de satisfação (1 a 5)',
        'Number of Services': 'Quantidade de serviços',
        'Number of Referrals': 'Número de indicações',
        'Avg Monthly GB Download': 'Download médio (GB/mês)',
        'CLTV': 'CLTV (valor do cliente)'
    }, columns={'Sim': 'Cancelou', 'Não': 'Não cancelou'})
    tabela.index.name = 'Métrica (média)'
    return tabela[['Cancelou', 'Não cancelou']].reset_index()

#Taxa de churn (%) cruzando tipo de contrato e tipo de internet.
def churn_contrato_internet(df):
    tabela = df.pivot_table(
        index='Contract',
        columns='Internet Type',
        values='Churn Flag',
        aggfunc='mean'
    ) * 100
    tabela = tabela.reindex(['Mensal', 'Anual', 'Bienal'])
    tabela.index.name = 'Contrato'
    tabela.columns.name = None
    return tabela

#Receita por tipo de contrato.
def receita_por_contrato(df):
    tabela = (df.groupby('Contract')
              .agg(Clientes=('Customer ID', 'count'),
                   receita_mensal=('Monthly Charge', 'sum'),
                   receita_total=('Total Revenue', 'sum'),
                   ticket_medio=('Monthly Charge', 'mean'))
              .reindex(['Mensal', 'Anual', 'Bienal'])
              .reset_index())
    tabela['% da receita mensal'] = tabela['receita_mensal'] / tabela['receita_mensal'].sum() * 100
    return tabela.rename(columns={
        'Contract': 'Contrato',
        'receita_mensal': 'Receita mensal (US$)',
        'receita_total': 'Receita acumulada (US$)',
        'ticket_medio': 'Ticket médio (US$)'
    })

#Adesão a cada serviço e taxa de churn de quem tem x quem não tem.
def adesao_servicos(df):
    servicos = {
        'Telefone': 'Phone Service', 'Múltiplas linhas': 'Multiple Lines', 'Internet': 'Internet Service',
        'Segurança online': 'Online Security', 'Backup online': 'Online Backup',
        'Proteção do aparelho': 'Device Protection Plan', 'Suporte premium': 'Premium Tech Support',
        'Streaming de TV': 'Streaming TV', 'Streaming de filmes': 'Streaming Movies',
        'Streaming de música': 'Streaming Music', 'Dados ilimitados': 'Unlimited Data'
    }
    linhas = []
    for nome, coluna in servicos.items():
        tem = df[df[coluna] == 'Sim']
        nao_tem = df[df[coluna] == 'Não']
        linhas.append({
            'Serviço': nome,
            'Clientes com o serviço': len(tem),
            'Adesão (%)': len(tem) / len(df) * 100,
            'Churn de quem tem (%)': tem['Churn Flag'].mean() * 100,
            'Churn de quem não tem (%)': nao_tem['Churn Flag'].mean() * 100
        })
    return pd.DataFrame(linhas).sort_values('Adesão (%)', ascending=False)

#Cidades com mais clientes e sua taxa de churn.
def cidades(df, minimo_clientes=30):
    tabela = (df.groupby('City')
              .agg(Clientes=('Customer ID', 'count'),
                   Cancelaram=('Churn Flag', 'sum'),
                   receita_mensal=('Monthly Charge', 'sum'))
              .reset_index())
    tabela['Taxa de churn (%)'] = tabela['Cancelaram'] / tabela['Clientes'] * 100
    tabela = tabela[tabela['Clientes'] >= minimo_clientes]
    return tabela.rename(columns={'City': 'Cidade', 'receita_mensal': 'Receita mensal (US$)'}) \
                 .sort_values('Clientes', ascending=False)

#Distribuição geral do perfil dos clientes.
def perfil_clientes(df):
    linhas = []
    for nome, coluna in [('Gênero', 'Gender'), ('Idoso', 'Senior Citizen'), ('Casado(a)', 'Married'),
                         ('Possui dependentes', 'Dependents'), ('Faixa etária', 'Age Group')]:
        contagem = df[coluna].value_counts(sort=False)
        for valor, qtd in contagem.items():
            linhas.append({'Característica': nome, 'Valor': str(valor), 'Clientes': qtd,
                           '% do total': qtd / len(df) * 100})
    return pd.DataFrame(linhas)
