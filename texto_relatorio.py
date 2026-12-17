# Importar as bibliotecas
from datetime import datetime

import analises

#Formata um número no padrão brasileiro (1.234,56).
def num(valor, casas=0):

    texto = f'{valor:,.{casas}f}'
    return texto.replace(',', 'X').replace('.', ',').replace('X', '.')


def pct(valor):
    return f'{num(valor, 1)}%'

#Transforma uma tabela de taxa de churn em linhas de texto.
def linha_taxa(tabela, coluna_nome):

    linhas = []
    for _, r in tabela.iterrows():
        valor = r[coluna_nome]
        if isinstance(valor, float) and valor.is_integer():
            valor = int(valor)
        linhas.append(f'   - {str(valor):<22} {num(r["Clientes"]):>6} clientes | '
                      f'{num(r["Cancelaram"]):>5} cancelaram | churn de {pct(r["Taxa de churn (%)"])}')
    return '\n'.join(linhas)


def gerar_relatorio(df, usuario=''):
    #Gera o relatório completo de churn em texto puro (para mostrar no site e baixar em .txt).
    ind = analises.indicadores_gerais(df)
    categorias = analises.categorias_churn(df)
    motivos = analises.motivos_churn(df)
    comparativo = analises.comparativo_status(df)
    servicos = analises.adesao_servicos(df)
    cidades = analises.cidades(df)
    receita = analises.receita_por_contrato(df)

    def taxa(coluna, nome):
        return analises.taxa_churn_por(df, coluna, nome)

    contrato = taxa('Contract', 'Contrato').set_index('Contrato').loc[['Mensal', 'Anual', 'Bienal']].reset_index()
    internet = taxa('Internet Type', 'Internet').sort_values('Taxa de churn (%)', ascending=False)
    oferta = taxa('Offer', 'Oferta')
    pagamento = taxa('Payment Method', 'Pagamento').sort_values('Taxa de churn (%)', ascending=False)
    permanencia = taxa('Tenure Group', 'Permanência')
    idade = taxa('Age Group', 'Faixa etária')
    satisfacao = taxa('Satisfaction Score', 'Satisfação')

    pct_concorrencia = categorias.set_index('Categoria').loc['Concorrência', '% dos cancelamentos']
    pior_cidade = cidades.sort_values('Taxa de churn (%)', ascending=False).iloc[0]
    sat_baixa = df[df['Satisfaction Score'] <= 2]

    separador = '=' * 78
    sub = '-' * 78

    texto = f"""{separador}
RELATÓRIO DE CANCELAMENTOS (CHURN) - EMPRESA DE TELECOMUNICAÇÕES
{separador}
Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}
Gerado por: {usuario or 'Usuário não identificado'}
Base analisada: {num(ind['total_clientes'])} clientes (Califórnia/EUA, 3º trimestre)
Valores monetários em dólares (US$), como na base original.

{sub}
1. RESUMO EXECUTIVO
{sub}
- {num(ind['cancelaram'])} clientes cancelaram os serviços, o que representa uma
  taxa de churn de {pct(ind['taxa_churn'])} (cerca de 1 em cada 4 clientes).
- {num(ind['permaneceram'])} clientes permaneceram e {num(ind['novos'])} são clientes novos.
- A empresa perdeu US$ {num(ind['mensalidade_perdida'], 2)} por mês em mensalidades,
  {pct(ind['mensalidade_perdida'] / ind['receita_mensal_total'] * 100)} da receita mensal total da base.
- O principal motivo é a CONCORRÊNCIA ({pct(pct_concorrencia)} dos cancelamentos):
  aparelhos melhores, ofertas melhores, mais dados e mais velocidade.
- O cancelamento se concentra em clientes com contrato MENSAL ({pct(contrato.iloc[0]['Taxa de churn (%)'])}),
  internet de FIBRA ÓPTICA ({pct(internet.iloc[0]['Taxa de churn (%)'])}) e com até 6 meses de casa
  ({pct(permanencia.iloc[0]['Taxa de churn (%)'])}).
- {num(ind['cancelaram_1o_ano'])} dos cancelamentos ({pct(ind['cancelaram_1o_ano'] / ind['cancelaram'] * 100)}) aconteceram
  no primeiro ano de contrato.

{sub}
2. NÚMEROS GERAIS
{sub}
   Total de clientes ............................ {num(ind['total_clientes'])}
   Clientes que cancelaram ...................... {num(ind['cancelaram'])}
   Clientes que permaneceram .................... {num(ind['permaneceram'])}
   Clientes novos ............................... {num(ind['novos'])}
   Taxa de churn ................................ {pct(ind['taxa_churn'])}
   Receita mensal da base ....................... US$ {num(ind['receita_mensal_total'], 2)}
   Receita mensal perdida com cancelamentos ..... US$ {num(ind['mensalidade_perdida'], 2)}
   Receita acumulada dos clientes que saíram .... US$ {num(ind['receita_total_cancelados'], 2)}
   CLTV (valor de vida) dos clientes perdidos ... US$ {num(ind['cltv_perdido'])}

{sub}
3. POR QUE OS CLIENTES CANCELAM? - CATEGORIAS
{sub}
"""
    for _, r in categorias.iterrows():
        texto += (f'   - {r["Categoria"]:<14} {num(r["Clientes"]):>5} clientes '
                  f'({pct(r["% dos cancelamentos"])}) | mensalidade perdida: '
                  f'US$ {num(r["Mensalidade perdida (US$)"], 2)}\n')

    texto += f"""
{sub}
4. MOTIVOS DETALHADOS DE CANCELAMENTO
{sub}
"""
    for i, (_, r) in enumerate(motivos.iterrows(), start=1):
        texto += (f'   {i:>2}. {r["Motivo"]:<42} {num(r["Clientes"]):>4} '
                  f'({pct(r["% dos cancelamentos"])}) - {r["Categoria"]}\n')

    texto += f"""
{sub}
5. QUEM CANCELA x QUEM FICA (MÉDIAS)
{sub}
   {'Métrica':<36}{'Cancelou':>14}{'Não cancelou':>16}
"""
    for _, r in comparativo.iterrows():
        texto += f'   {r["Métrica (média)"]:<36}{num(r["Cancelou"], 2):>14}{num(r["Não cancelou"], 2):>16}\n'

    texto += f"""
   Destaques: quem cancela paga mais (US$ {num(ind['ticket_medio_cancelados'], 2)} x US$ {num(ind['ticket_medio_ativos'], 2)}),
   está há menos tempo na empresa ({num(ind['permanencia_media_cancelados'], 1)} x {num(ind['permanencia_media_ativos'], 1)} meses)
   e dá notas de satisfação bem menores ({num(ind['satisfacao_media_cancelados'], 2)} x {num(ind['satisfacao_media_ativos'], 2)}).

{sub}
6. TAXA DE CHURN POR CARACTERÍSTICA DO CONTRATO
{sub}
 6.1 Tipo de contrato
{linha_taxa(contrato, 'Contrato')}

 6.2 Tipo de internet
{linha_taxa(internet, 'Internet')}

 6.3 Oferta promocional
{linha_taxa(oferta, 'Oferta')}

 6.4 Forma de pagamento
{linha_taxa(pagamento, 'Pagamento')}

 6.5 Tempo de permanência
{linha_taxa(permanencia, 'Permanência')}

{sub}
7. TAXA DE CHURN POR PERFIL DO CLIENTE
{sub}
 7.1 Faixa etária
{linha_taxa(idade, 'Faixa etária')}

 7.2 Nota de satisfação (1 = muito insatisfeito, 5 = muito satisfeito)
{linha_taxa(satisfacao, 'Satisfação')}

   Todos os {num(len(sat_baixa))} clientes com nota 1 ou 2 cancelaram. Nenhum cliente com
   nota 4 ou 5 cancelou. A nota de satisfação é o melhor sinal de alerta.

{sub}
8. SERVIÇOS CONTRATADOS
{sub}
   {'Serviço':<22}{'Adesão':>10}{'Churn c/ serviço':>19}{'Churn s/ serviço':>19}
"""
    for _, r in servicos.iterrows():
        texto += (f'   {r["Serviço"]:<22}{pct(r["Adesão (%)"]):>10}'
                  f'{pct(r["Churn de quem tem (%)"]):>19}{pct(r["Churn de quem não tem (%)"]):>19}\n')

    texto += f"""
   Serviços de proteção e suporte (segurança online, suporte premium, backup e
   proteção do aparelho) estão ligados a um churn bem menor.

{sub}
9. OUTRAS ANÁLISES RELEVANTES
{sub}
 9.1 Receita por tipo de contrato
"""
    for _, r in receita.iterrows():
        texto += (f'   - {r["Contrato"]:<8} {num(r["Clientes"]):>6} clientes | receita mensal '
                  f'US$ {num(r["Receita mensal (US$)"], 2):>12} ({pct(r["% da receita mensal"])}) | '
                  f'ticket médio US$ {num(r["Ticket médio (US$)"], 2)}\n')

    texto += '\n 9.2 Cidades com mais clientes (mínimo de 30 clientes)\n'
    for _, r in cidades.head(10).iterrows():
        texto += (f'   - {r["Cidade"]:<18} {num(r["Clientes"]):>4} clientes | '
                  f'{num(r["Cancelaram"]):>4} cancelaram | churn de {pct(r["Taxa de churn (%)"])}\n')
    texto += (f'\n   Atenção: {pior_cidade["Cidade"]} tem a maior taxa de churn entre as cidades com mais de\n'
              f'   30 clientes: {pct(pior_cidade["Taxa de churn (%)"])} ({num(pior_cidade["Cancelaram"])} de '
              f'{num(pior_cidade["Clientes"])} clientes).\n')

    texto += f"""
{sub}
10. CONCLUSÕES E RECOMENDAÇÕES
{sub}
 1. Concorrência: quase metade dos cancelamentos vem de ofertas, aparelhos e
    planos melhores da concorrência. Revisar a competitividade dos planos e
    criar ofertas de retenção para quem pede cancelamento.
 2. Contratos mensais: incentivar a migração para contratos anuais/bienais com
    desconto ou benefícios (churn mensal {pct(contrato.iloc[0]['Taxa de churn (%)'])} x bienal {pct(contrato.iloc[2]['Taxa de churn (%)'])}).
 3. Primeiros meses: criar um programa de boas-vindas e acompanhamento nos 6
    primeiros meses, fase em que mais de metade dos clientes cancela.
 4. Fibra óptica: investigar qualidade e preço do serviço de fibra, que tem a
    maior taxa de churn e a maior mensalidade média.
 5. Oferta E: rever a Oferta E, cujo churn ({pct(oferta.set_index('Oferta').loc['Oferta E', 'Taxa de churn (%)'])}) é o dobro da média.
 6. Satisfação: acionar automaticamente a equipe de retenção quando o cliente
    der nota 1 ou 2 - nesses casos o cancelamento foi de 100%.
 7. Atendimento: treinar a equipe de suporte; "atitude do atendente" é o
    3º motivo mais citado.
 8. {pior_cidade["Cidade"]}: investigar a causa local da taxa de churn muito acima da média.
 9. Venda de serviços de proteção/suporte: clientes com esses serviços cancelam
    menos; vale oferecer em pacotes ou como bônus de retenção.

{separador}
Fim do relatório
{separador}
"""
    return texto
