# -*- coding: utf-8 -*-
"""
Executa as 10 consultas analíticas e gera docs/05_resultados.md automaticamente.
"""
import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime

load_dotenv()
SCHEMA = os.getenv('SCHEMA', 'dw')
engine = create_engine(
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

consultas = [
    {
        'id': 'Q1',
        'titulo': 'Evolucao anual de matriculas inclusivas',
        'objetivo': 'Acompanhar o crescimento da rede ao longo dos anos.',
        'sql': """
            SELECT t.ano,
                   SUM(fm.quantidade) AS total_matriculas,
                   LAG(SUM(fm.quantidade)) OVER (ORDER BY t.ano) AS ano_anterior,
                   ROUND((SUM(fm.quantidade) - LAG(SUM(fm.quantidade)) OVER (ORDER BY t.ano))::numeric
                         / NULLIF(LAG(SUM(fm.quantidade)) OVER (ORDER BY t.ano), 0) * 100, 2) AS cresc_pct
            FROM dw.fato_matricula fm
            JOIN dw.dim_tempo t USING (sk_tempo)
            WHERE t.semestre = 1
            GROUP BY t.ano ORDER BY t.ano
        """,
        'interpretacao': 'Mostra a tendencia de expansao da politica de inclusao. Crescimento consistente indica efetividade da politica publica.'
    },
    {
        'id': 'Q2',
        'titulo': 'Distribuicao por tipo de deficiencia (2025)',
        'objetivo': 'Identificar demandas predominantes na rede.',
        'sql': """
            SELECT d.tipo, d.categoria, SUM(fm.quantidade) AS total,
                   ROUND(SUM(fm.quantidade)::numeric / SUM(SUM(fm.quantidade)) OVER () * 100, 2) AS pct
            FROM dw.fato_matricula fm
            JOIN dw.dim_deficiencia d USING (sk_deficiencia)
            JOIN dw.dim_tempo t USING (sk_tempo)
            WHERE t.ano = 2025
            GROUP BY d.tipo, d.categoria ORDER BY total DESC
        """,
        'interpretacao': 'Direciona formacao de professores e aquisicao de recursos especificos conforme a demanda predominante.'
    },
    {
        'id': 'Q3',
        'titulo': 'Taxa de cobertura de AEE por regiao',
        'objetivo': 'Medir eficiencia da oferta de AEE.',
        'sql': """
            SELECT r.nome_regiao, r.zona,
                   SUM(fa.vagas_ofertadas) AS vagas,
                   SUM(fa.alunos_atendidos) AS atendidos,
                   ROUND(SUM(fa.alunos_atendidos)::numeric / NULLIF(SUM(fa.vagas_ofertadas), 0) * 100, 2) AS taxa_pct
            FROM dw.fato_aee fa
            JOIN dw.dim_escola e USING (sk_escola)
            JOIN dw.dim_regiao r USING (sk_regiao)
            JOIN dw.dim_tempo t USING (sk_tempo)
            WHERE t.ano = 2025
            GROUP BY r.nome_regiao, r.zona ORDER BY taxa_pct DESC
        """,
        'interpretacao': 'Regioes com baixa cobertura precisam de alocacao prioritaria de profissionais de AEE.'
    },
    {
        'id': 'Q4',
        'titulo': 'Gap de infraestrutura: escolas com alunos mas sem SRM',
        'objetivo': 'Identificar escolas que precisam de investimento urgente.',
        'sql': """
            SELECT e.nome, r.nome_regiao, e.etapa_ensino,
                   SUM(fm.quantidade) AS alunos_inclusos
            FROM dw.dim_escola e
            JOIN dw.dim_regiao r USING (sk_regiao)
            JOIN dw.fato_matricula fm USING (sk_escola)
            JOIN dw.dim_tempo t USING (sk_tempo)
            WHERE t.ano = 2025
              AND e.sk_escola NOT IN (
                  SELECT fi.sk_escola FROM dw.fato_infraestrutura fi
                  JOIN dw.dim_recurso dr USING (sk_recurso)
                  WHERE dr.tipo_recurso = 'Sala de Recursos Multifuncionais'
                    AND fi.quantidade > 0
                    AND fi.sk_tempo IN (SELECT sk_tempo FROM dw.dim_tempo WHERE ano = 2025)
              )
            GROUP BY e.sk_escola, e.nome, r.nome_regiao, e.etapa_ensino
            ORDER BY alunos_inclusos DESC
        """,
        'interpretacao': 'Lista priorizada de escolas para obras e aquisicao de equipamentos de acessibilidade.'
    },
    {
        'id': 'Q5',
        'titulo': 'Comparativo urbano vs rural',
        'objetivo': 'Avaliar equidade territorial.',
        'sql': """
            SELECT r.zona, t.ano, SUM(fm.quantidade) AS matriculas
            FROM dw.fato_matricula fm
            JOIN dw.dim_escola e USING (sk_escola)
            JOIN dw.dim_regiao r USING (sk_regiao)
            JOIN dw.dim_tempo t USING (sk_tempo)
            WHERE t.semestre = 1
            GROUP BY r.zona, t.ano ORDER BY r.zona, t.ano
        """,
        'interpretacao': 'Desigualdade entre zonas indica necessidade de politicas de equidade territorial.'
    },
    {
        'id': 'Q6',
        'titulo': 'Razao aluno/professor de apoio por escola',
        'objetivo': 'Avaliar sobrecarga de profissionais.',
        'sql': """
            WITH base AS (
                SELECT e.sk_escola, e.nome, r.nome_regiao,
                       SUM(fm.quantidade) AS alunos,
                       MAX(fi.quantidade) FILTER (WHERE dr.tipo_recurso = 'Professor de Apoio') AS profs
                FROM dw.dim_escola e
                JOIN dw.dim_regiao r USING (sk_regiao)
                JOIN dw.fato_matricula fm USING (sk_escola)
                JOIN dw.dim_tempo t USING (sk_tempo)
                LEFT JOIN dw.fato_infraestrutura fi ON fi.sk_escola = e.sk_escola AND fi.sk_tempo = t.sk_tempo
                LEFT JOIN dw.dim_recurso dr USING (sk_recurso)
                WHERE t.ano = 2025
                GROUP BY e.sk_escola, e.nome, r.nome_regiao
            )
            SELECT nome_regiao, nome, alunos, COALESCE(profs, 0) AS profs,
                   CASE WHEN COALESCE(profs, 0) = 0 THEN 'SEM APOIO'
                        ELSE ROUND(alunos::numeric / profs, 2) END AS razao
            FROM base WHERE alunos > 0
            ORDER BY razao DESC NULLS LAST LIMIT 15
        """,
        'interpretacao': 'Escolas com razao alta ou sem apoio sao criticas e precisam de contratacao urgente.'
    },
    {
        'id': 'Q7',
        'titulo': 'Top 15 escolas com mais matriculas inclusivas',
        'objetivo': 'Identificar polos de referencia.',
        'sql': """
            SELECT ROW_NUMBER() OVER (ORDER BY SUM(fm.quantidade) DESC) AS rank,
                   e.nome, r.nome_regiao, e.etapa_ensino,
                   SUM(fm.quantidade) AS total,
                   COUNT(DISTINCT fm.sk_deficiencia) AS tipos_atendidos
            FROM dw.fato_matricula fm
            JOIN dw.dim_escola e USING (sk_escola)
            JOIN dw.dim_regiao r USING (sk_regiao)
            JOIN dw.dim_tempo t USING (sk_tempo)
            WHERE t.ano = 2025
            GROUP BY e.sk_escola, e.nome, r.nome_regiao, e.etapa_ensino
            ORDER BY total DESC LIMIT 15
        """,
        'interpretacao': 'Escolas-polo podem ser referencia para troca de boas praticas com unidades menores.'
    },
    {
        'id': 'Q8',
        'titulo': 'Recursos mais escassos na rede',
        'objetivo': 'Orientar compras e investimentos.',
        'sql': """
            SELECT dr.categoria, dr.tipo_recurso,
                   SUM(fi.quantidade) AS total,
                   COUNT(DISTINCT fi.sk_escola) AS escolas
            FROM dw.fato_infraestrutura fi
            JOIN dw.dim_recurso dr USING (sk_recurso)
            JOIN dw.dim_tempo t USING (sk_tempo)
            WHERE t.ano = 2025
            GROUP BY dr.categoria, dr.tipo_recurso
            ORDER BY total ASC
        """,
        'interpretacao': 'Recursos com baixa cobertura devem ser priorizados em licitacoes e contratos.'
    },
    {
        'id': 'Q9',
        'titulo': 'Matriculas por etapa de ensino',
        'objetivo': 'Identificar gargalos de transicao.',
        'sql': """
            SELECT d.tipo,
                   COUNT(DISTINCT fm.sk_escola) FILTER (WHERE e.etapa_ensino = 'Educacao Infantil') AS infantil,
                   COUNT(DISTINCT fm.sk_escola) FILTER (WHERE e.etapa_ensino = 'Ensino Fundamental I') AS fund1,
                   COUNT(DISTINCT fm.sk_escola) FILTER (WHERE e.etapa_ensino = 'Ensino Fundamental II') AS fund2,
                   COUNT(DISTINCT fm.sk_escola) FILTER (WHERE e.etapa_ensino = 'Ensino Medio') AS medio
            FROM dw.fato_matricula fm
            JOIN dw.dim_deficiencia d USING (sk_deficiencia)
            JOIN dw.dim_escola e USING (sk_escola)
            JOIN dw.dim_tempo t USING (sk_tempo)
            WHERE t.ano = 2025 AND fm.quantidade > 0
            GROUP BY d.tipo ORDER BY d.tipo
        """,
        'interpretacao': 'Queda brusca no Ensino Medio indica evasao ou falta de oferta de AEE nesse nivel.'
    },
    {
        'id': 'Q10',
        'titulo': 'Retencao semestral (1o vs 2o semestre)',
        'objetivo': 'Detectar evasao ou perda de vinculo.',
        'sql': """
            SELECT t.ano,
                   SUM(fm.quantidade) FILTER (WHERE t.semestre = 1) AS sem1,
                   SUM(fm.quantidade) FILTER (WHERE t.semestre = 2) AS sem2,
                   SUM(fm.quantidade) FILTER (WHERE t.semestre = 2) -
                   SUM(fm.quantidade) FILTER (WHERE t.semestre = 1) AS variacao,
                   ROUND((SUM(fm.quantidade) FILTER (WHERE t.semestre = 2) -
                          SUM(fm.quantidade) FILTER (WHERE t.semestre = 1))::numeric
                         / NULLIF(SUM(fm.quantidade) FILTER (WHERE t.semestre = 1), 0) * 100, 2) AS var_pct
            FROM dw.fato_matricula fm
            JOIN dw.dim_tempo t USING (sk_tempo)
            GROUP BY t.ano ORDER BY t.ano
        """,
        'interpretacao': 'Variacao negativa entre semestres indica possivel evasao e precisa de investigacao.'
    },
]

def executar_consulta(sql):
    df = pd.read_sql(text(sql), engine)
    return df.to_string(index=False), df

def gerar_markdown():
    linhas = [
        '# Resultados das Consultas Analiticas',
        '',
        f'> **Gerado automaticamente em:** {datetime.now().strftime("%d/%m/%Y %H:%M")}',
        '> **Fonte:** Data Warehouse PostgreSQL (dados sinteticos)',
        '',
        '> **Aviso:** todos os dados sao sinteticos, gerados para fins academicos.',
        '> Nao representam estatisticas oficiais do MEC ou de qualquer rede de ensino real.',
        '',
        '---',
        '',
    ]

    for c in consultas:
        linhas.append(f"## {c['id']}. {c['titulo']}")
        linhas.append('')
        linhas.append(f"**Objetivo:** {c['objetivo']}")
        linhas.append('')
        linhas.append('**SQL:**')
        linhas.append('```sql')
        linhas.append(c['sql'].strip())
        linhas.append('```')
        linhas.append('')

        try:
            tabela, df = executar_consulta(c['sql'])
            linhas.append('**Resultado:**')
            linhas.append('```')
            linhas.append(tabela)
            linhas.append('```')
            linhas.append('')
            linhas.append(f"**Interpretacao gerencial:** {c['interpretacao']}")
            linhas.append('')
            linhas.append(f"**Colunas retornadas:** {', '.join(df.columns.tolist())}")
            linhas.append(f"**Registros:** {len(df)}")
        except Exception as e:
            linhas.append(f"**ERRO:** {e}")

        linhas.append('')
        linhas.append('---')
        linhas.append('')

    linhas.extend([
        '## Sintese dos Principais Insights',
        '',
        '1. A rede apresenta crescimento sustentado de matriculas inclusivas ao longo dos anos.',
        '2. Existem desigualdades regionais significativas na cobertura de AEE.',
        '3. Ha escolas com alunos publico-alvo mas sem infraestrutura minima (SRM).',
        '4. A zona rural concentra menor oferta de recursos especializados.',
        '5. Certos recursos (guia-interprete, software de leitura) sao particularmente escassos.',
        '',
        '## Recomendacoes para a Gestao',
        '',
        '- **Priorizar** escolas identificadas no gap de infraestrutura (Q4).',
        '- **Reforc ar** profissionais de AEE nas regioes com baixa cobertura (Q3).',
        '- **Investigar** escolas com razao aluno/professor critica (Q6).',
        '- **Planejar** politicas de equidade territorial (Q5).',
        '- **Monitorar** retencao semestral para combater evasao (Q10).',
        '',
        '## Limitacoes',
        '',
        '- Dados sinteticos: nao refletem realidade estatistica.',
        '- Rede ficticia: dimensao reduzida (60 escolas).',
        '- Sem dados financeiros ou de desempenho academico.',
        '- Interpretacoes sao ilustrativas — em cenario real exigiriam validacao com especialistas.',
    ])

    return '\n'.join(linhas)

def main():
    print('Executando 10 consultas analiticas...')
    print('=' * 60)

    md = gerar_markdown()
    out_path = Path('docs/05_resultados.md')
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(md, encoding='utf-8')

    print(f'\nRelatorio gerado em: {out_path}')
    print(f'Tamanho: {len(md):,} caracteres')
    print(f'Consultas executadas: {len(consultas)}')

if __name__ == '__main__':
    main()