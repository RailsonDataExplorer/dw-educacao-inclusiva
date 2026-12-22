SET search_path TO dw;

-- Q1. Evolucao anual
SELECT t.ano, SUM(fm.quantidade) AS total_matriculas,
       LAG(SUM(fm.quantidade)) OVER (ORDER BY t.ano) AS ano_anterior,
       ROUND((SUM(fm.quantidade) - LAG(SUM(fm.quantidade)) OVER (ORDER BY t.ano))::numeric
             / NULLIF(LAG(SUM(fm.quantidade)) OVER (ORDER BY t.ano), 0) * 100, 2) AS cresc_pct
FROM dw.fato_matricula fm JOIN dw.dim_tempo t USING (sk_tempo)
WHERE t.semestre = 1 GROUP BY t.ano ORDER BY t.ano;

-- Q2. Distribuicao por tipo de deficiencia (2025)
SELECT d.tipo, d.categoria, SUM(fm.quantidade) AS total,
       ROUND(SUM(fm.quantidade)::numeric / SUM(SUM(fm.quantidade)) OVER () * 100, 2) AS pct
FROM dw.fato_matricula fm
JOIN dw.dim_deficiencia d USING (sk_deficiencia)
JOIN dw.dim_tempo t USING (sk_tempo)
WHERE t.ano = 2025 GROUP BY d.tipo, d.categoria ORDER BY total DESC;

-- Q3. Taxa de cobertura de AEE por regiao
SELECT r.nome_regiao, r.zona,
       SUM(fa.vagas_ofertadas) AS vagas,
       SUM(fa.alunos_atendidos) AS atendidos,
       ROUND(SUM(fa.alunos_atendidos)::numeric / NULLIF(SUM(fa.vagas_ofertadas), 0) * 100, 2) AS taxa_pct
FROM dw.fato_aee fa
JOIN dw.dim_escola e USING (sk_escola)
JOIN dw.dim_regiao r USING (sk_regiao)
JOIN dw.dim_tempo t USING (sk_tempo)
WHERE t.ano = 2025 GROUP BY r.nome_regiao, r.zona ORDER BY taxa_pct DESC;

-- Q4. Gap de infraestrutura: escolas com alunos mas sem SRM
SELECT e.nome, r.nome_regiao, e.etapa_ensino, SUM(fm.quantidade) AS alunos_inclusos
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
ORDER BY alunos_inclusos DESC;

-- Q5. Comparativo urbano vs rural
SELECT r.zona, t.ano, SUM(fm.quantidade) AS matriculas
FROM dw.fato_matricula fm
JOIN dw.dim_escola e USING (sk_escola)
JOIN dw.dim_regiao r USING (sk_regiao)
JOIN dw.dim_tempo t USING (sk_tempo)
WHERE t.semestre = 1 GROUP BY r.zona, t.ano ORDER BY r.zona, t.ano;

-- Q6. Razao aluno/professor de apoio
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
ORDER BY razao DESC NULLS LAST LIMIT 15;

-- Q7. Top 15 escolas com mais matriculas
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
ORDER BY total DESC LIMIT 15;

-- Q8. Recursos mais escassos
SELECT dr.categoria, dr.tipo_recurso,
       SUM(fi.quantidade) AS total,
       COUNT(DISTINCT fi.sk_escola) AS escolas
FROM dw.fato_infraestrutura fi
JOIN dw.dim_recurso dr USING (sk_recurso)
JOIN dw.dim_tempo t USING (sk_tempo)
WHERE t.ano = 2025
GROUP BY dr.categoria, dr.tipo_recurso ORDER BY total ASC;

-- Q9. Matriculas por etapa de ensino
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
GROUP BY d.tipo ORDER BY d.tipo;

-- Q10. Retencao semestral
SELECT t.ano,
       SUM(fm.quantidade) FILTER (WHERE t.semestre = 1) AS sem1,
       SUM(fm.quantidade) FILTER (WHERE t.semestre = 2) AS sem2,
       SUM(fm.quantidade) FILTER (WHERE t.semestre = 2) - SUM(fm.quantidade) FILTER (WHERE t.semestre = 1) AS variacao,
       ROUND((SUM(fm.quantidade) FILTER (WHERE t.semestre = 2) - SUM(fm.quantidade) FILTER (WHERE t.semestre = 1))::numeric
             / NULLIF(SUM(fm.quantidade) FILTER (WHERE t.semestre = 1), 0) * 100, 2) AS var_pct
FROM dw.fato_matricula fm JOIN dw.dim_tempo t USING (sk_tempo)
GROUP BY t.ano ORDER BY t.ano;