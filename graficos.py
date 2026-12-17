# Importar as bibliotecas
import seaborn as sns
import streamlit as st
import plotly.express as px
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import analises

# Paleta de cores usada em todo o site
VERDE = '#88B2BA'      # não cancelou / quantidades
VERMELHO = '#FF936D'   # cancelou / taxa de churn
AMARELO = '#FFEA73'     # novos clientes
CINZA = '#393542'
CINZA_CLARO = '#b8bcc4'
VIOLETA = "#6969aa"
# Cores das barras em relação à média geral (estáticos e interativos).
# Para trocar as cores, mude só estas duas linhas.
COR_ACIMA = VERDE       # acima da média
COR_ABAIXO = VERMELHO   # abaixo da média

CORES_STATUS = {'Permaneceu': VERDE, 'Cancelou': VERMELHO, 'Novo cliente': AMARELO}
CORES_CANCELOU = {'Não': VERDE, 'Sim': VERMELHO}

# Ordem natural das categorias (para não ficar em ordem alfabética)
ORDEM_CONTRATO = ['Mensal', 'Anual', 'Bienal']

# Colunas que já têm uma ordem natural (não serão reordenadas pela taxa)
ORDEM_NATURAL = ['Tenure Group', 'Age Group', 'Monthly Charge Group', 'Satisfaction Score',
                 'Number of Services']

# Estilo dos gráficos estáticos
sns.set_theme(style='whitegrid', rc={
    'axes.edgecolor': '#cccccc',
    'grid.color': '#eeeeee',
    'axes.titleweight': 'bold',
    'axes.titlesize': 13,
    'axes.labelcolor': '#444444',
    'xtick.color': '#444444',
    'ytick.color': '#444444'
})

#Mostra o eixo como porcentagem.
def _formatar_eixo_pct(ax, eixo='y'):
    formato = mticker.FuncFormatter(lambda v, _: f'{v:.0f}%')
    if eixo == 'y':
        ax.yaxis.set_major_formatter(formato)
    else:
        ax.xaxis.set_major_formatter(formato)

#Ajusta e mostra a figura do Matplotlib no site.
def _mostrar(fig):
    sns.despine(fig=fig, left=True)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

#Gera os gráficos estáticos (Matplotlib/Seaborn) e interativos (Plotly) do relatório.
class Graficos:

    def __init__(self, df):
        self.df = df
        self.cancelados = df[df['Churn Flag'] == 1]

    # ------------------------------------------------------------------ #
    # GRÁFICOS ESTÁTICOS
    # ------------------------------------------------------------------ #
    def status_estatico(self):
        #Rosca com a divisão dos clientes por status.
        tabela = analises.resumo_status(self.df)
        fig, ax = plt.subplots(figsize=(8, 4.2))
        ax.pie(
            x=tabela['Clientes'],
            labels=[f'{s}\n{q:,} ({p:.1f}%)'.replace(',', '.')
                    for s, q, p in zip(tabela['Status'], tabela['Clientes'], tabela['% do total'])],
            colors=[CORES_STATUS[s] for s in tabela['Status']],
            startangle=90,
            counterclock=False,
            wedgeprops={'width': 0.38, 'edgecolor': 'white', 'linewidth': 2},
            textprops={'fontsize': 10, 'color': '#333333'}
        )
        ax.set_title('Clientes por status')
        _mostrar(fig)

    # Barras horizontais com as categorias de cancelamento.
    def categorias_estatico(self):
        tabela = analises.categorias_churn(self.df)
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.barplot(data=tabela, y='Categoria', x='Clientes', color=VERMELHO, ax=ax, width=0.6, saturation=1)
        ax.bar_label(ax.containers[0],
                     labels=[f'{q} ({p:.0f}%)' for q, p in
                             zip(tabela['Clientes'], tabela['% dos cancelamentos'])],
                     padding=4, fontsize=9, color='#333333')
        ax.set_title('Por que os clientes cancelam? (categorias)')
        ax.set_xlabel('Clientes que cancelaram')
        ax.set_ylabel('')
        ax.set_xlim(0, tabela['Clientes'].max() * 1.2)
        _mostrar(fig)

    # Barras horizontais com os principais motivos de cancelamento.
    def motivos_estatico(self, top=10):
        tabela = analises.motivos_churn(self.df).head(top)
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.barplot(data=tabela, y='Motivo', x='Clientes', color=VERMELHO, ax=ax, width=0.6, saturation=1)
        ax.bar_label(ax.containers[0], padding=4, fontsize=9, color='#333333')
        ax.set_title(f'Top {top} motivos de cancelamento')
        ax.set_xlabel('Clientes que cancelaram')
        ax.set_ylabel('')
        ax.set_xlim(0, tabela['Clientes'].max() * 1.15)
        _mostrar(fig)

    # Barras com a taxa de churn (%) para uma dimensão (contrato, internet, etc.).
    def taxa_estatico(self, nome_dimensao):
        coluna = analises.DIMENSOES[nome_dimensao]
        tabela = analises.taxa_churn_por(self.df, coluna, nome_dimensao)
        if coluna == 'Contract':
            tabela = tabela.set_index(nome_dimensao).loc[ORDEM_CONTRATO].reset_index()
        tabela[nome_dimensao] = tabela[nome_dimensao].astype(str)

        fig, ax = plt.subplots(figsize=(8, 4.2))
        sns.barplot(data=tabela, x=nome_dimensao, y='Taxa de churn (%)', color=VERMELHO,
                    ax=ax, width=0.6, saturation=1)
        ax.bar_label(ax.containers[0], labels=[f'{v:.1f}%' for v in tabela['Taxa de churn (%)']],
                     padding=3, fontsize=9, color='#333333')
        ax.axhline(self.df['Churn Flag'].mean() * 100, color=CINZA, linestyle='--', linewidth=1,
                   label=f'Média geral ({self.df["Churn Flag"].mean() * 100:.1f}%)')
        ax.legend(loc='best', fontsize=8, frameon=False)
        ax.set_title(f'Taxa de churn por {nome_dimensao.lower()}')
        ax.set_xlabel('')
        ax.set_ylabel('Taxa de churn')
        ax.set_ylim(0, tabela['Taxa de churn (%)'].max() * 1.18)
        _formatar_eixo_pct(ax)
        if len(tabela) > 5:
            ax.tick_params(axis='x', rotation=30)
        _mostrar(fig)

    # Taxa de churn (%) de uma característica escolhida pelo usuário.
    # Barras acima da média geral ficam em destaque; as demais ficam em cinza.
    def taxa_destaque_estatico(self, nome_dimensao):
        coluna = analises.DIMENSOES[nome_dimensao]
        tabela = analises.taxa_churn_por(self.df, coluna, nome_dimensao)

        # Características com ordem natural (faixas, notas, contrato) mantêm a ordem;
        # as demais são ordenadas da maior para a menor taxa
        if coluna == 'Contract':
            tabela = tabela.set_index(nome_dimensao).loc[ORDEM_CONTRATO].reset_index()
        elif coluna not in ORDEM_NATURAL:
            tabela = tabela.sort_values('Taxa de churn (%)', ascending=False)
        tabela[nome_dimensao] = tabela[nome_dimensao].astype(str)

        media = self.df['Churn Flag'].mean() * 100
        acima = tabela['Taxa de churn (%)'] > media
        cores = [COR_ACIMA if a else COR_ABAIXO for a in acima]

        fig, ax = plt.subplots(figsize=(10, 4.6))
        barras = ax.bar(tabela[nome_dimensao], tabela['Taxa de churn (%)'], color=cores, width=0.6,
                        zorder=2)
        ax.bar_label(barras, labels=[f'{v:.1f}%'.replace('.', ',') for v in tabela['Taxa de churn (%)']],
                     padding=3, fontsize=9, color='#333333',
                     bbox=dict(facecolor='white', edgecolor='none', pad=1))
        ax.axhline(media, color=CINZA, linestyle='--', linewidth=1, zorder=1)
        ax.set_title(f'Taxa de churn por {nome_dimensao.lower()}')
        ax.set_ylabel('Taxa de churn')
        ax.set_ylim(0, tabela['Taxa de churn (%)'].max() * 1.2)
        ax.grid(axis='x', visible=False)
        _formatar_eixo_pct(ax)
        ax.tick_params(axis='x', labelsize=9)

        # Legenda embaixo do gráfico, explicando as cores e a linha
        legenda = [
            Patch(color=COR_ACIMA, label='Acima da média'),
            Patch(color=COR_ABAIXO, label='Abaixo da média'),
            Line2D([0], [0], color=CINZA, linestyle='--', label=f'Média geral ({media:.1f}%)'.replace('.', ','))
        ]
        ax.legend(handles=legenda, loc='upper center', bbox_to_anchor=(0.5, -0.1),
                  ncol=3, frameon=False, fontsize=9)
        _mostrar(fig)

        # Leitura rápida, gerada a partir dos números
        maior = tabela.loc[tabela['Taxa de churn (%)'].idxmax()]
        menor = tabela.loc[tabela['Taxa de churn (%)'].idxmin()]

        def pct(v):
            return f'{v:.1f}%'.replace('.', ',')

        st.info(
            f'**Leitura rápida:** a maior taxa de churn é em **{maior[nome_dimensao]}** '
            f'({pct(maior["Taxa de churn (%)"])}) e a menor em **{menor[nome_dimensao]}** '
            f'({pct(menor["Taxa de churn (%)"])}). {int(acima.sum())} de {len(tabela)} grupos '
            f'ficam acima da média geral ({pct(media)}).'
        )

    def permanencia_estatico(self):
        """Linha da taxa de churn conforme o tempo de permanência."""
        tabela = analises.taxa_churn_por(self.df, 'Tenure Group', 'Permanência')
        tabela['Permanência'] = tabela['Permanência'].astype(str)
        fig, ax = plt.subplots(figsize=(8, 4.2))
        ax.plot(tabela['Permanência'], tabela['Taxa de churn (%)'], color=VERMELHO,
                linewidth=2, marker='o', markersize=7)
        for x, y in zip(tabela['Permanência'], tabela['Taxa de churn (%)']):
            ax.annotate(f'{y:.0f}%', (x, y), textcoords='offset points', xytext=(0, 8),
                        ha='center', fontsize=9, color='#333333')
        ax.set_title('Quanto mais tempo de casa, menor o cancelamento')
        ax.set_ylabel('Taxa de churn')
        ax.set_ylim(0, tabela['Taxa de churn (%)'].max() * 1.2)
        ax.tick_params(axis='x', rotation=30)
        _formatar_eixo_pct(ax)
        _mostrar(fig)

    def mensalidade_estatico(self):
        """Distribuição (densidade) da mensalidade de quem cancelou x quem não cancelou."""
        fig, ax = plt.subplots(figsize=(8, 4.2))
        sns.kdeplot(data=self.df, x='Monthly Charge', hue='Churn Label', palette=CORES_CANCELOU,
                    common_norm=False, fill=True, alpha=0.25, linewidth=2, ax=ax)
        ax.set_title('Distribuição da mensalidade: cancelou x não cancelou')
        ax.set_xlabel('Mensalidade (US$)')
        ax.set_ylabel('Densidade')
        ax.get_legend().set_title('Cancelou?')
        _mostrar(fig)

    def boxplot_estatico(self, coluna, titulo, rotulo):
        """Boxplot de uma métrica numérica separada por status de cancelamento."""
        fig, ax = plt.subplots(figsize=(8, 3.8))
        sns.boxplot(data=self.df, x=coluna, y='Churn Label', hue='Churn Label', order=['Sim', 'Não'],
                    palette=CORES_CANCELOU, width=0.5, saturation=1, linewidth=1.2, fliersize=2,
                    legend=False, ax=ax)
        ax.set_title(titulo)
        ax.set_xlabel(rotulo)
        ax.set_ylabel('Cancelou?')
        _mostrar(fig)

    def mapa_calor_estatico(self):
        """Mapa de calor: taxa de churn por contrato x tipo de internet."""
        tabela = analises.churn_contrato_internet(self.df)
        fig, ax = plt.subplots(figsize=(11, 3.4))
        sns.heatmap(tabela, annot=True, fmt='.1f', cmap='Oranges', linewidths=2,
                    linecolor='white', cbar_kws={'label': 'Taxa de churn (%)'}, ax=ax)
        ax.set_title('Taxa de churn (%): contrato x tipo de internet')
        ax.set_xlabel('')
        ax.set_ylabel('')
        ax.tick_params(axis='y', rotation=0)
        fig.tight_layout()
        st.pyplot(fig, width=1000)
        plt.close(fig)

    def receita_estatico(self):
        """Receita mensal por tipo de contrato (barras)."""
        tabela = analises.receita_por_contrato(self.df)
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.barplot(data=tabela, x='Contrato', y='Receita mensal (US$)', color=VERDE, ax=ax,
                    width=0.55, saturation=1)
        ax.bar_label(ax.containers[0],
                     labels=[f'US$ {v / 1000:.0f} mil' for v in tabela['Receita mensal (US$)']],
                     padding=3, fontsize=9, color='#333333')
        ax.set_title('Receita mensal por tipo de contrato')
        ax.set_xlabel('')
        ax.set_ylabel('Receita mensal (US$)')
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'{v / 1000:.0f} mil'))
        _mostrar(fig)

    # ------------------------------------------------------------------ #
    # GRÁFICOS INTERATIVOS
    # ------------------------------------------------------------------ #
    @staticmethod
    def _layout(fig, altura=420):
        fig.update_layout(
            height=altura,
            margin=dict(l=10, r=10, t=60, b=10),
            font=dict(size=13),
            hoverlabel=dict(bgcolor='white',font_color='#222222'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, x=1, xanchor='right')
        )
        return fig

    def status_interativo(self):
        tabela = analises.resumo_status(self.df)
        fig = px.pie(tabela, names='Status', values='Clientes', hole=0.45,
                     color='Status', color_discrete_map=CORES_STATUS,
                     title='Clientes por status')
        fig.update_traces(textinfo='percent+label', marker=dict(line=dict(color='white', width=2)),
                          hovertemplate='%{label}<br>%{value:,} clientes<br>%{percent}<extra></extra>')
        st.plotly_chart(self._layout(fig), width='stretch')

    def motivos_interativo(self):
        """Gráfico de sol: categoria -> motivo do cancelamento."""
        tabela = (self.cancelados.groupby(['Churn Category', 'Churn Reason'])
                  .size().reset_index(name='Clientes')
                  .rename(columns={'Churn Category': 'Categoria', 'Churn Reason': 'Motivo'}))
        fig = px.sunburst(tabela, path=['Categoria', 'Motivo'], values='Clientes',
                          color='Categoria', color_discrete_sequence=[
                              VERDE, VERMELHO, AMARELO, '#f2a600', '#D18BFF'],
                          title='Categorias e motivos de cancelamento (clique para expandir)')
        fig.update_traces(hovertemplate='<b>%{label}</b><br>%{value} clientes<br>'
                                        '%{percentRoot:.1%} dos cancelamentos<extra></extra>',
                          marker=dict(line=dict(color='white', width=1.5)))
        st.plotly_chart(self._layout(fig, 600), width='stretch')

    # Taxa de churn (%) de uma característica, com cores diferentes acima e abaixo da média.
    def taxa_interativo(self, nome_dimensao):
        coluna = analises.DIMENSOES[nome_dimensao]
        tabela = analises.taxa_churn_por(self.df, coluna, nome_dimensao)

        # Mesma ordem dos gráficos estáticos
        if coluna == 'Contract':
            tabela = tabela.set_index(nome_dimensao).loc[ORDEM_CONTRATO].reset_index()
        elif coluna not in ORDEM_NATURAL:
            tabela = tabela.sort_values('Taxa de churn (%)', ascending=False)
        tabela[nome_dimensao] = tabela[nome_dimensao].astype(str)

        # Classificar cada barra como acima ou abaixo da média
        media = self.df['Churn Flag'].mean() * 100
        tabela['Posição'] = tabela['Taxa de churn (%)'].apply(
            lambda v: 'Acima da média' if v > media else 'Abaixo da média')

        fig = px.bar(tabela, x=nome_dimensao, y='Taxa de churn (%)', color='Posição',
                     color_discrete_map={'Acima da média': COR_ACIMA, 'Abaixo da média': COR_ABAIXO},
                     category_orders={nome_dimensao: list(tabela[nome_dimensao]),
                                      'Posição': ['Acima da média', 'Abaixo da média']},
                     hover_data={'Clientes': ':,', 'Cancelaram': ':,',
                                 'Mensalidade média (US$)': ':.2f', 'Taxa de churn (%)': ':.1f',
                                 'Posição': False},
                     text=tabela['Taxa de churn (%)'].map(lambda v: f'{v:.1f}%'.replace('.', ',')),
                     title=f'Taxa de churn por {nome_dimensao.lower()}')
        fig.update_traces(textposition='outside', width=0.6)
        fig.add_hline(y=media, line_dash='dash', line_color=CINZA)
        # Item "Média geral" na legenda (linha tracejada), em vez de texto em cima das barras
        fig.add_scatter(x=[None], y=[None], mode='lines', line=dict(dash='dash', color=CINZA),
                        name=f'Média geral ({media:.1f}%)'.replace('.', ','))
        fig.update_xaxes(type='category', title='')
        fig.update_yaxes(ticksuffix='%', range=[0, tabela['Taxa de churn (%)'].max() * 1.2])
        fig = self._layout(fig, 460)
        # Legenda embaixo do gráfico (não briga com o título quando a coluna é estreita)
        fig.update_layout(legend=dict(title_text='', orientation='h', yanchor='top', y=-0.3,
                                      x=0.5, xanchor='center'))
        st.plotly_chart(fig, width='stretch')

    def histograma_interativo(self, coluna, titulo, rotulo):
        fig = px.histogram(self.df, x=coluna, color='Churn Label', barmode='overlay', nbins=36,
                           color_discrete_map=CORES_CANCELOU, opacity=0.65,
                           category_orders={'Churn Label': ['Não', 'Sim']},
                           labels={coluna: rotulo, 'Churn Label': 'Cancelou?'}, title=titulo)
        fig.update_yaxes(title='Clientes')
        st.plotly_chart(self._layout(fig), width='stretch')

    def dispersao_interativo(self):
        """Mensalidade x tempo de contrato, colorido pelo cancelamento."""
        fig = px.scatter(self.df, x='Tenure in Months', y='Monthly Charge', color='Churn Label',
                         color_discrete_map=CORES_CANCELOU, opacity=0.55,
                         category_orders={'Churn Label': ['Não', 'Sim']},
                         hover_data={'Customer ID': True, 'Contract': True, 'Satisfaction Score': True},
                         labels={'Tenure in Months': 'Tempo de contrato (meses)',
                                 'Monthly Charge': 'Mensalidade (US$)', 'Churn Label': 'Cancelou?',
                                 'Customer ID': 'Cliente', 'Contract': 'Contrato',
                                 'Satisfaction Score': 'Satisfação'},
                         title='Mensalidade x tempo de contrato')
        fig.update_traces(marker=dict(size=7, line=dict(color='white', width=0.5)))
        st.plotly_chart(self._layout(fig, 500), width='stretch')

    def boxplot_interativo(self, coluna, titulo, rotulo):
        fig = px.box(self.df, x=coluna, y='Churn Label', color='Churn Label',
                     color_discrete_map=CORES_CANCELOU,
                     category_orders={'Churn Label': ['Sim', 'Não']},
                     labels={coluna: rotulo, 'Churn Label': 'Cancelou?'}, title=titulo)
        fig.update_layout(showlegend=False)
        st.plotly_chart(self._layout(fig, 380), width='stretch')

    #Mapa das cidades: tamanho = clientes, cor = taxa de churn.
    def mapa_interativo(self):
        tabela = (self.df.groupby('City')
                  .agg(clientes=('Customer ID', 'count'), cancelaram=('Churn Flag', 'sum'),
                       lat=('Latitude', 'mean'), lon=('Longitude', 'mean'))
                  .reset_index())
        tabela['taxa'] = tabela['cancelaram'] / tabela['clientes'] * 100
        fig = px.scatter_geo(tabela, lat='lat', lon='lon', size='clientes',
                             color='taxa', color_continuous_scale='Oranges', size_max=30,
                             hover_name='City',
                             hover_data={'clientes': ':,', 'cancelaram': ':,', 'taxa': ':.1f',
                                         'lat': False, 'lon': False},
                             labels={'taxa': 'Churn (%)', 'clientes': 'Clientes',
                                     'cancelaram': 'Cancelaram'},
                             scope='usa',
                             title='Clientes e taxa de churn por cidade (Califórnia)')
        fig.update_geos(fitbounds='locations', showsubunits=True, subunitcolor='#bbbbbb',
                        landcolor='#f5f5f5', showlakes=False)
        fig.update_traces(marker=dict(line=dict(color='white', width=0.5)))
        st.plotly_chart(self._layout(fig, 650), width='stretch')

    #Barras com as cidades de mais clientes e sua taxa de churn.
    def cidades_interativo(self, top=15):
        tabela = analises.cidades(self.df).head(top).sort_values('Taxa de churn (%)')
        fig = px.bar(tabela, x='Taxa de churn (%)', y='Cidade', orientation='h',
                     hover_data={'Clientes': ':,', 'Cancelaram': ':,', 'Taxa de churn (%)': ':.1f'},
                     text=tabela['Taxa de churn (%)'].map(lambda v: f'{v:.1f}%'),
                     title=f'Taxa de churn nas {top} cidades com mais clientes')
        fig.update_traces(marker_color=VERMELHO, textposition='outside')
        fig.update_xaxes(ticksuffix='%', range=[0, tabela['Taxa de churn (%)'].max() * 1.15])
        fig.update_yaxes(title='')
        st.plotly_chart(self._layout(fig, 520), width='stretch')

    # ------------------------------------------------------------------ #
    # OUTRAS ANÁLISES (base inteira, não só cancelamentos)
    # ------------------------------------------------------------------ #
    # Quantidade e % de clientes em cada grupo de uma característica.
    def clientes_por_interativo(self, nome_dimensao):
        coluna = analises.DIMENSOES[nome_dimensao]
        tabela = (self.df[coluna].value_counts(sort=False).rename_axis(nome_dimensao)
                  .reset_index(name='Clientes'))
        if coluna == 'Contract':
            tabela = tabela.set_index(nome_dimensao).loc[ORDEM_CONTRATO].reset_index()
        elif coluna not in ORDEM_NATURAL:
            tabela = tabela.sort_values('Clientes', ascending=False)
        else:
            tabela = tabela.sort_values(nome_dimensao)
        tabela[nome_dimensao] = tabela[nome_dimensao].astype(str)
        tabela['% da base'] = tabela['Clientes'] / tabela['Clientes'].sum() * 100

        fig = px.bar(tabela, x=nome_dimensao, y='Clientes',
                     text=tabela['% da base'].map(lambda v: f'{v:.1f}%'.replace('.', ',')),
                     hover_data={'Clientes': ':,', '% da base': ':.1f'},
                     title=f'Clientes por {nome_dimensao.lower()}')
        fig.update_traces(marker_color=VERDE, textposition='outside', width=0.6)
        fig.update_xaxes(type='category', title='')
        fig.update_yaxes(range=[0, tabela['Clientes'].max() * 1.15])
        st.plotly_chart(self._layout(fig), width='stretch')

    # Receita mensal (soma das mensalidades) de cada grupo de uma característica.
    def receita_por_interativo(self, nome_dimensao):
        coluna = analises.DIMENSOES[nome_dimensao]
        tabela = (self.df.groupby(coluna, observed=True)
                  .agg(receita=('Monthly Charge', 'sum'), clientes=('Customer ID', 'count'),
                       ticket=('Monthly Charge', 'mean'))
                  .reset_index()
                  .rename(columns={coluna: nome_dimensao}))
        if coluna == 'Contract':
            tabela = tabela.set_index(nome_dimensao).loc[ORDEM_CONTRATO].reset_index()
        elif coluna not in ORDEM_NATURAL:
            tabela = tabela.sort_values('receita', ascending=False)
        tabela[nome_dimensao] = tabela[nome_dimensao].astype(str)
        tabela['pct'] = tabela['receita'] / tabela['receita'].sum() * 100

        fig = px.bar(tabela, x=nome_dimensao, y='receita',
                     text=tabela['pct'].map(lambda v: f'{v:.1f}%'.replace('.', ',')),
                     hover_data={'receita': ':,.2f', 'clientes': ':,', 'ticket': ':.2f', 'pct': ':.1f'},
                     labels={'receita': 'Receita mensal (US$)', 'clientes': 'Clientes',
                             'ticket': 'Ticket médio (US$)', 'pct': '% da receita'},
                     title=f'Receita mensal por {nome_dimensao.lower()} (% do total nas barras)')
        fig.update_traces(marker_color=VERDE, textposition='outside', width=0.6)
        fig.update_xaxes(type='category', title='')
        fig.update_yaxes(tickprefix='US$ ', range=[0, tabela['receita'].max() * 1.15])
        st.plotly_chart(self._layout(fig), width='stretch')

    # % de clientes que contratam cada serviço.
    def adesao_servicos_interativo(self):
        tabela = analises.adesao_servicos(self.df).sort_values('Adesão (%)')
        fig = px.bar(tabela, x='Adesão (%)', y='Serviço', orientation='h',
                     text=tabela['Adesão (%)'].map(lambda v: f'{v:.1f}%'.replace('.', ',')),
                     hover_data={'Clientes com o serviço': ':,', 'Adesão (%)': ':.1f'},
                     title='Quais serviços os clientes mais contratam')
        fig.update_traces(marker_color=VERDE, textposition='outside')
        fig.update_xaxes(ticksuffix='%', range=[0, 110], title='% dos clientes')
        fig.update_yaxes(title='')
        st.plotly_chart(self._layout(fig, 500), width='stretch')

    # Consumo de internet (GB por mês) por tipo de internet.
    def consumo_internet_interativo(self):
        dados = self.df[self.df['Internet Type'] != 'Sem internet']
        fig = px.box(dados, x='Internet Type', y='Avg Monthly GB Download', color='Internet Type',
                     color_discrete_sequence=[VERDE, VERMELHO, AMARELO],
                     labels={'Internet Type': 'Tipo de internet',
                             'Avg Monthly GB Download': 'Download médio (GB/mês)'},
                     title='Consumo de internet por tipo de conexão')
        fig.update_layout(showlegend=False)
        st.plotly_chart(self._layout(fig), width='stretch')

    # Quantos clientes fizeram 0, 1, 2... indicações de amigos.
    def indicacoes_interativo(self):
        tabela = (self.df['Number of Referrals'].value_counts().sort_index()
                  .rename_axis('Indicações').reset_index(name='Clientes'))
        tabela['% da base'] = tabela['Clientes'] / tabela['Clientes'].sum() * 100
        fig = px.bar(tabela, x='Indicações', y='Clientes',
                     text=tabela['% da base'].map(lambda v: f'{v:.1f}%'.replace('.', ',')),
                     hover_data={'Clientes': ':,', '% da base': ':.1f'},
                     title='Número de indicações de amigos por cliente')
        fig.update_traces(marker_color=VERDE, textposition='outside')
        fig.update_xaxes(type='category', title='Número de indicações')
        fig.update_yaxes(range=[0, tabela['Clientes'].max() * 1.15])
        st.plotly_chart(self._layout(fig), width='stretch')