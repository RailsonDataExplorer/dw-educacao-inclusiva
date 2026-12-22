# -*- coding: utf-8 -*-
import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()
SCHEMA = os.getenv('SCHEMA', 'dw')
engine = create_engine(
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

def evolucao_anual():
    return pd.read_sql(f"""
        SELECT t.ano, SUM(fm.quantidade) AS total
        FROM {SCHEMA}.fato_matricula fm JOIN {SCHEMA}.dim_tempo t USING (sk_tempo)
        WHERE t.semestre = 1 GROUP BY t.ano ORDER BY t.ano
    """, engine)

def distribuicao_deficiencia(ano):
    return pd.read_sql(f"""
        SELECT d.tipo, d.categoria, SUM(fm.quantidade) AS total
        FROM {SCHEMA}.fato_matricula fm
        JOIN {SCHEMA}.dim_deficiencia d USING (sk_deficiencia)
        JOIN {SCHEMA}.dim_tempo t USING (sk_tempo)
        WHERE t.ano = {ano} GROUP BY d.tipo, d.categoria ORDER BY total DESC
    """, engine)

def cobertura_aee_regiao(ano):
    return pd.read_sql(f"""
        SELECT r.nome_regiao, r.zona,
               SUM(fa.vagas_ofertadas) AS vagas,
               SUM(fa.alunos_atendidos) AS atendidos,
               ROUND(SUM(fa.alunos_atendidos)::numeric / NULLIF(SUM(fa.vagas_ofertadas), 0) * 100, 2) AS taxa_pct
        FROM {SCHEMA}.fato_aee fa
        JOIN {SCHEMA}.dim_escola e USING (sk_escola)
        JOIN {SCHEMA}.dim_regiao r USING (sk_regiao)
        JOIN {SCHEMA}.dim_tempo t USING (sk_tempo)
        WHERE t.ano = {ano} GROUP BY r.nome_regiao, r.zona ORDER BY taxa_pct DESC
    """, engine)

def gap_infraestrutura(ano):
    return pd.read_sql(f"""
        SELECT e.nome, r.nome_regiao, e.etapa_ensino, SUM(fm.quantidade) AS alunos_inclusos
        FROM {SCHEMA}.dim_escola e
        JOIN {SCHEMA}.dim_regiao r USING (sk_regiao)
        JOIN {SCHEMA}.fato_matricula fm USING (sk_escola)
        JOIN {SCHEMA}.dim_tempo t USING (sk_tempo)
        WHERE t.ano = {ano}
          AND e.sk_escola NOT IN (
              SELECT fi.sk_escola FROM {SCHEMA}.fato_infraestrutura fi
              JOIN {SCHEMA}.dim_recurso dr USING (sk_recurso)
              WHERE dr.tipo_recurso = 'Sala de Recursos Multifuncionais'
                AND fi.quantidade > 0
                AND fi.sk_tempo IN (SELECT sk_tempo FROM {SCHEMA}.dim_tempo WHERE ano = {ano})
          )
        GROUP BY e.sk_escola, e.nome, r.nome_regiao, e.etapa_ensino
        ORDER BY alunos_inclusos DESC
    """, engine)

def comparativo_zona():
    return pd.read_sql(f"""
        SELECT r.zona, t.ano, SUM(fm.quantidade) AS matriculas
        FROM {SCHEMA}.fato_matricula fm
        JOIN {SCHEMA}.dim_escola e USING (sk_escola)
        JOIN {SCHEMA}.dim_regiao r USING (sk_regiao)
        JOIN {SCHEMA}.dim_tempo t USING (sk_tempo)
        WHERE t.semestre = 1 GROUP BY r.zona, t.ano ORDER BY r.zona, t.ano
    """, engine)

def recursos_escassos(ano):
    return pd.read_sql(f"""
        SELECT dr.categoria, dr.tipo_recurso, SUM(fi.quantidade) AS total,
               COUNT(DISTINCT fi.sk_escola) AS escolas
        FROM {SCHEMA}.fato_infraestrutura fi
        JOIN {SCHEMA}.dim_recurso dr USING (sk_recurso)
        JOIN {SCHEMA}.dim_tempo t USING (sk_tempo)
        WHERE t.ano = {ano} GROUP BY dr.categoria, dr.tipo_recurso ORDER BY total ASC
    """, engine)

def kpis_gerais(ano):
    total_mat = pd.read_sql(f"""
        SELECT COALESCE(SUM(quantidade), 0) FROM {SCHEMA}.fato_matricula fm
        JOIN {SCHEMA}.dim_tempo t USING (sk_tempo) WHERE t.ano = {ano}
    """, engine).iloc[0, 0]
    total_aee = pd.read_sql(f"""
        SELECT COALESCE(SUM(alunos_atendidos), 0) FROM {SCHEMA}.fato_aee fa
        JOIN {SCHEMA}.dim_tempo t USING (sk_tempo) WHERE t.ano = {ano}
    """, engine).iloc[0, 0]
    escolas_srm = pd.read_sql(f"""
        SELECT COUNT(DISTINCT sk_escola) FROM {SCHEMA}.fato_infraestrutura fi
        JOIN {SCHEMA}.dim_recurso dr USING (sk_recurso)
        JOIN {SCHEMA}.dim_tempo t USING (sk_tempo)
        WHERE dr.tipo_recurso = 'Sala de Recursos Multifuncionais'
          AND fi.quantidade > 0 AND t.ano = {ano}
    """, engine).iloc[0, 0]
    total_esc = pd.read_sql(f"SELECT COUNT(*) FROM {SCHEMA}.dim_escola", engine).iloc[0, 0]
    return {
        'matriculas': int(total_mat),
        'atendidos_aee': int(total_aee),
        'escolas_com_srm': int(escolas_srm),
        'total_escolas': int(total_esc),
        'cobertura_srm_pct': round(escolas_srm / max(total_esc, 1) * 100, 1),
    }