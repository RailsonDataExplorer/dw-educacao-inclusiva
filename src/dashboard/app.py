# -*- coding: utf-8 -*-
import streamlit as st
import plotly.express as px
import pandas as pd
from queries import (
    evolucao_anual, distribuicao_deficiencia, cobertura_aee_regiao,
    gap_infraestrutura, comparativo_zona, recursos_escassos, kpis_gerais,
)

st.set_page_config(page_title='DW Educacao Inclusiva', layout='wide', page_icon='🎓')

st.sidebar.title('🎓 Educacao Inclusiva')
st.sidebar.markdown('**Municipio de Veropolis** *(dados sinteticos)*')
anos = list(range(2019, 2026))
ano = st.sidebar.selectbox('Ano de referencia', anos, index=len(anos)-1)
st.sidebar.markdown('---')
st.sidebar.markdown('📊 **Fontes:** dados sinteticos gerados com premissas documentadas.')

st.title(f'📊 Monitoramento da Educacao Inclusiva — {ano}')

kpis = kpis_gerais(ano)
c1, c2, c3, c4 = st.columns(4)
c1.metric('🎒 Matriculas inclusivas', f"{kpis['matriculas']:,}".replace(',', '.'))
c2.metric('🧑‍🏫 Alunos atendidos (AEE)', f"{kpis['atendidos_aee']:,}".replace(',', '.'))
c3.metric('🏫 Escolas com SRM', f"{kpis['escolas_com_srm']} / {kpis['total_escolas']}")
c4.metric('📐 Cobertura SRM', f"{kpis['cobertura_srm_pct']}%")

st.markdown('---')

tab1, tab2, tab3, tab4 = st.tabs(['📈 Evolucao','🧩 Por Deficiencia','🗺️ Cobertura Regional','⚠️ Gaps'])

with tab1:
    st.subheader('Evolucao anual de matriculas inclusivas')
    df_evol = evolucao_anual()
    fig = px.line(df_evol, x='ano', y='total', markers=True)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader('Comparativo Urbano vs Rural')
    df_zona = comparativo_zona()
    fig2 = px.line(df_zona, x='ano', y='matriculas', color='zona', markers=True)
    st.plotly_chart(fig2, use_container_width=True)

with tab2:
    st.subheader(f'Distribuicao por tipo de deficiencia — {ano}')
    df_def = distribuicao_deficiencia(ano)
    col_a, col_b = st.columns(2)
    with col_a:
        fig3 = px.pie(df_def, values='total', names='tipo', hole=0.4)
        st.plotly_chart(fig3, use_container_width=True)
    with col_b:
        fig4 = px.bar(df_def, x='tipo', y='total', color='categoria')
        st.plotly_chart(fig4, use_container_width=True)

with tab3:
    st.subheader(f'Taxa de cobertura de AEE por regiao — {ano}')
    df_cob = cobertura_aee_regiao(ano)
    fig5 = px.bar(df_cob, x='nome_regiao', y='taxa_pct', color='zona')
    st.plotly_chart(fig5, use_container_width=True)
    st.dataframe(df_cob, use_container_width=True, hide_index=True)

with tab4:
    st.subheader(f'⚠️ Escolas com alunos inclusos mas SEM SRM — {ano}')
    df_gap = gap_infraestrutura(ano)
    if df_gap.empty:
        st.success('✅ Nenhuma escola nessa condicao.')
    else:
        st.dataframe(df_gap, use_container_width=True, hide_index=True)

    st.markdown('---')
    st.subheader(f'Recursos mais escassos na rede — {ano}')
    df_rec = recursos_escassos(ano)
    fig6 = px.bar(df_rec, x='total', y='tipo_recurso', orientation='h', color='categoria')
    st.plotly_chart(fig6, use_container_width=True)

st.markdown('---')
st.caption('📌 **Aviso:** todos os dados sao sinteticos, gerados para fins academicos.')