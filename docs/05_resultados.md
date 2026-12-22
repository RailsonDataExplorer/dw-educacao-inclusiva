# Resultados das Consultas Analiticas

> **Gerado automaticamente em:** 21/12/2026 23:52
> **Fonte:** Data Warehouse PostgreSQL (dados sinteticos)

> **Aviso:** todos os dados sao sinteticos, gerados para fins academicos.
> Nao representam estatisticas oficiais do MEC ou de qualquer rede de ensino real.

---

## Q1. Evolucao anual de matriculas inclusivas

**Objetivo:** Acompanhar o crescimento da rede ao longo dos anos.

**SQL:**
```sql
SELECT t.ano, SUM(fm.quantidade) AS total_matriculas, LAG(SUM(fm.quantidade)) OVER (ORDER BY t.ano) AS ano_anterior, ROUND((SUM(fm.quantidade) - LAG(SUM(fm.quantidade)) OVER (ORDER BY t.ano))::numeric / NULLIF(LAG(SUM(fm.quantidade)) OVER (ORDER BY t.ano), 0) * 100, 2) AS cresc_pct FROM dw.fato_matricula fm JOIN dw.dim_tempo t USING (sk_tempo) WHERE t.semestre = 1 GROUP BY t.ano ORDER BY t.ano
```

**Resultado:**
```
 ano  total_matriculas  ano_anterior  cresc_pct
2019              1815           NaN        NaN
2020              1957        1815.0       7.82
2021              2119        1957.0       8.28
2022              2299        2119.0       8.49
2023              2481        2299.0       7.92
2024              2485        2481.0       0.16
2025              2660        2485.0       7.04
```

**Interpretacao gerencial:** Mostra a tendencia de expansao da politica de inclusao. Crescimento consistente indica efetividade da politica publica.

**Colunas retornadas:** ano, total_matriculas, ano_anterior, cresc_pct
**Registros:** 7

---

## Q2. Distribuicao por tipo de deficiencia (2025)

**Objetivo:** Identificar demandas predominantes na rede.

**SQL:**
```sql
SELECT d.tipo, d.categoria, SUM(fm.quantidade) AS total, ROUND(SUM(fm.quantidade)::numeric / SUM(SUM(fm.quantidade)) OVER () * 100, 2) AS pct FROM dw.fato_matricula fm JOIN dw.dim_deficiencia d USING (sk_deficiencia) JOIN dw.dim_tempo t USING (sk_tempo) WHERE t.ano = 2025 GROUP BY d.tipo, d.categoria ORDER BY total DESC
```

**Resultado:**
```
                          tipo       categoria  total   pct
       Deficiencia Intelectual     deficiencia    693 13.11
            Deficiencia Fisica     deficiencia    673 12.73
          Deficiencia Auditiva     deficiencia    671 12.69
          Deficiencia Multipla        multipla    667 12.62
Transtorno do Espectro Autista             tea    656 12.41
            Deficiencia Visual     deficiencia    656 12.41
Altas Habilidades/Superdotacao ah_superdotacao    636 12.03
                 Surdocegueira        multipla    634 11.99
```

**Interpretacao gerencial:** Direciona formacao de professores e aquisicao de recursos especificos conforme a demanda predominante.

**Colunas retornadas:** tipo, categoria, total, pct
**Registros:** 8

---

## Q3. Taxa de cobertura de AEE por regiao

**Objetivo:** Medir eficiencia da oferta de AEE.

**SQL:**
```sql
SELECT r.nome_regiao, r.zona, SUM(fa.vagas_ofertadas) AS vagas, SUM(fa.alunos_atendidos) AS atendidos, ROUND(SUM(fa.alunos_atendidos)::numeric / NULLIF(SUM(fa.vagas_ofertadas), 0) * 100, 2) AS taxa_pct FROM dw.fato_aee fa JOIN dw.dim_escola e USING (sk_escola) JOIN dw.dim_regiao r USING (sk_regiao) JOIN dw.dim_tempo t USING (sk_tempo) WHERE t.ano = 2025 GROUP BY r.nome_regiao, r.zona ORDER BY taxa_pct DESC
```

**Resultado:**
```
     nome_regiao   zona  vagas  atendidos  taxa_pct
           Leste urbana    922        645     69.96
          Centro urbana   1020        713     69.90
           Norte urbana    990        689     69.60
             Sul urbana    973        675     69.37
           Oeste urbana    841        575     68.37
  Zona Rural Sul  rural    331        185     55.89
Zona Rural Norte  rural    320        176     55.00
```

**Interpretacao gerencial:** Regioes com baixa cobertura precisam de alocacao prioritaria de profissionais de AEE.

**Colunas retornadas:** nome_regiao, zona, vagas, atendidos, taxa_pct
**Registros:** 7

---

## Q4. Gap de infraestrutura: escolas com alunos mas sem SRM

**Objetivo:** Identificar escolas que precisam de investimento urgente.

**SQL:**
```sql
SELECT e.nome, r.nome_regiao, e.etapa_ensino, SUM(fm.quantidade) AS alunos_inclusos FROM dw.dim_escola e JOIN dw.dim_regiao r USING (sk_regiao) JOIN dw.fato_matricula fm USING (sk_escola) JOIN dw.dim_tempo t USING (sk_tempo) WHERE t.ano = 2025 AND e.sk_escola NOT IN (SELECT fi.sk_escola FROM dw.fato_infraestrutura fi JOIN dw.dim_recurso dr USING (sk_recurso) WHERE dr.tipo_recurso = 'Sala de Recursos Multifuncionais' AND fi.quantidade > 0 AND fi.sk_tempo IN (SELECT sk_tempo FROM dw.dim_tempo WHERE ano = 2025)) GROUP BY e.sk_escola, e.nome, r.nome_regiao, e.etapa_ensino ORDER BY alunos_inclusos DESC
```

**Resultado:**
```
                                     nome      nome_regiao          etapa_ensino  alunos_inclusos
           Escola Municipal Santa Maria 1           Centro  Ensino Fundamental I              125
     Escola Municipal Cecilia Meireles 59              Sul                   EJA              122
     Escola Municipal Cecilia Meireles 19            Oeste                   EJA              119
     Escola Municipal Cecilia Meireles 39            Leste                   EJA              118
            Escola Municipal Dom Pedro 22           Centro Ensino Fundamental II              118
            Escola Municipal Dom Pedro 52              Sul Ensino Fundamental II              115
             Escola Municipal Sao Jose 40            Oeste     Educacao Infantil              113
     Escola Municipal Cecilia Meireles 29           Centro                   EJA              112
 Escola Municipal Prof. Anisio Teixeira 3              Sul          Ensino Medio              108
        Escola Municipal Darci Ribeiro 37            Norte Ensino Fundamental II              106
             Escola Municipal Dom Pedro 2            Norte Ensino Fundamental II              105
        Escola Municipal Analia Franco 16            Norte  Ensino Fundamental I              104
        Escola Municipal Analia Franco 26            Oeste  Ensino Fundamental I              103
            Escola Municipal Dom Pedro 32            Leste Ensino Fundamental II              103
      Escola Municipal Cecilia Meireles 9            Norte                   EJA              101
          Escola Municipal Santa Maria 31              Sul  Ensino Fundamental I              101
        Escola Municipal Darci Ribeiro 47            Oeste Ensino Fundamental II               97
         Escola Municipal Paulo Freire 15           Centro     Educacao Infantil               96
          Escola Municipal Maria Clara 54            Oeste                   EJA               92
          Escola Municipal Maria Clara 24              Sul                   EJA               89
Escola Municipal Prof. Anisio Teixeira 53            Leste          Ensino Medio               88
          Escola Municipal Santa Maria 11            Leste  Ensino Fundamental I               77
Escola Municipal Prof. Anisio Teixeira 13 Zona Rural Norte          Ensino Medio               47
          Escola Municipal Santa Maria 41 Zona Rural Norte  Ensino Fundamental I               46
          Escola Municipal Santa Maria 21   Zona Rural Sul  Ensino Fundamental I               45
            Escola Municipal Dom Pedro 42   Zona Rural Sul Ensino Fundamental II               43
          Escola Municipal Maria Clara 14   Zona Rural Sul                   EJA               42
         Escola Municipal Analia Franco 6 Zona Rural Norte  Ensino Fundamental I               42
        Escola Municipal Helena Keller 28   Zona Rural Sul          Ensino Medio               41
         Escola Municipal Paulo Freire 35   Zona Rural Sul     Educacao Infantil               40
          Escola Municipal Maria Clara 34 Zona Rural Norte                   EJA               30
```

**Interpretacao gerencial:** Lista priorizada de escolas para obras e aquisicao de equipamentos de acessibilidade.

**Colunas retornadas:** nome, nome_regiao, etapa_ensino, alunos_inclusos
**Registros:** 31

---

## Q5. Comparativo urbano vs rural

**Objetivo:** Avaliar equidade territorial.

**SQL:**
```sql
SELECT r.zona, t.ano, SUM(fm.quantidade) AS matriculas FROM dw.fato_matricula fm JOIN dw.dim_escola e USING (sk_escola) JOIN dw.dim_regiao r USING (sk_regiao) JOIN dw.dim_tempo t USING (sk_tempo) WHERE t.semestre = 1 GROUP BY r.zona, t.ano ORDER BY r.zona, t.ano
```

**Resultado:**
```
  zona  ano  matriculas
 rural 2019         257
 rural 2020         227
 rural 2021         263
 rural 2022         263
 rural 2023         311
 rural 2024         329
 rural 2025         328
urbana 2019        1558
urbana 2020        1730
urbana 2021        1856
urbana 2022        2036
urbana 2023        2170
urbana 2024        2156
urbana 2025        2332
```

**Interpretacao gerencial:** Desigualdade entre zonas indica necessidade de politicas de equidade territorial.

**Colunas retornadas:** zona, ano, matriculas
**Registros:** 14

---

## Q6. Razao aluno/professor de apoio por escola

**Objetivo:** Avaliar sobrecarga de profissionais.

**SQL:**
```sql
WITH base AS (SELECT e.sk_escola, e.nome, r.nome_regiao, SUM(fm.quantidade) AS alunos, MAX(fi.quantidade) FILTER (WHERE dr.tipo_recurso = 'Professor de Apoio') AS profs FROM dw.dim_escola e JOIN dw.dim_regiao r USING (sk_regiao) JOIN dw.fato_matricula fm USING (sk_escola) JOIN dw.dim_tempo t USING (sk_tempo) LEFT JOIN dw.fato_infraestrutura fi ON fi.sk_escola = e.sk_escola AND fi.sk_tempo = t.sk_tempo LEFT JOIN dw.dim_recurso dr USING (sk_recurso) WHERE t.ano = 2025 GROUP BY e.sk_escola, e.nome, r.nome_regiao) SELECT nome_regiao, nome, alunos, COALESCE(profs, 0) AS profs, CASE WHEN COALESCE(profs, 0) = 0 THEN 'SEM APOIO' ELSE ROUND(alunos::numeric / profs, 2) END AS razao FROM base WHERE alunos > 0 ORDER BY razao DESC NULLS LAST LIMIT 15
```

**ERRO:** Execution failed on sql 'WITH base AS (SELECT e.sk_escola, e.nome, r.nome_regiao, SUM(fm.quantidade) AS alunos, MAX(fi.quantidade) FILTER (WHERE dr.tipo_recurso = 'Professor de Apoio') AS profs FROM dw.dim_escola e JOIN dw.dim_regiao r USING (sk_regiao) JOIN dw.fato_matricula fm USING (sk_escola) JOIN dw.dim_tempo t USING (sk_tempo) LEFT JOIN dw.fato_infraestrutura fi ON fi.sk_escola = e.sk_escola AND fi.sk_tempo = t.sk_tempo LEFT JOIN dw.dim_recurso dr USING (sk_recurso) WHERE t.ano = 2025 GROUP BY e.sk_escola, e.nome, r.nome_regiao) SELECT nome_regiao, nome, alunos, COALESCE(profs, 0) AS profs, CASE WHEN COALESCE(profs, 0) = 0 THEN 'SEM APOIO' ELSE ROUND(alunos::numeric / profs, 2) END AS razao FROM base WHERE alunos > 0 ORDER BY razao DESC NULLS LAST LIMIT 15': (psycopg.errors.InvalidTextRepresentation) invalid input syntax for type numeric: "SEM APOIO"
LINE 1: ...) AS profs, CASE WHEN COALESCE(profs, 0) = 0 THEN 'SEM APOIO...
                                                             ^
[SQL: WITH base AS (SELECT e.sk_escola, e.nome, r.nome_regiao, SUM(fm.quantidade) AS alunos, MAX(fi.quantidade) FILTER (WHERE dr.tipo_recurso = 'Professor de Apoio') AS profs FROM dw.dim_escola e JOIN dw.dim_regiao r USING (sk_regiao) JOIN dw.fato_matricula fm USING (sk_escola) JOIN dw.dim_tempo t USING (sk_tempo) LEFT JOIN dw.fato_infraestrutura fi ON fi.sk_escola = e.sk_escola AND fi.sk_tempo = t.sk_tempo LEFT JOIN dw.dim_recurso dr USING (sk_recurso) WHERE t.ano = 2025 GROUP BY e.sk_escola, e.nome, r.nome_regiao) SELECT nome_regiao, nome, alunos, COALESCE(profs, 0) AS profs, CASE WHEN COALESCE(profs, 0) = 0 THEN 'SEM APOIO' ELSE ROUND(alunos::numeric / profs, 2) END AS razao FROM base WHERE alunos > 0 ORDER BY razao DESC NULLS LAST LIMIT 15]
(Background on this error at: https://sqlalche.me/e/21/9h9h)

---

## Q7. Top 15 escolas com mais matriculas inclusivas

**Objetivo:** Identificar polos de referencia.

**SQL:**
```sql
SELECT ROW_NUMBER() OVER (ORDER BY SUM(fm.quantidade) DESC) AS rank, e.nome, r.nome_regiao, e.etapa_ensino, SUM(fm.quantidade) AS total, COUNT(DISTINCT fm.sk_deficiencia) AS tipos_atendidos FROM dw.fato_matricula fm JOIN dw.dim_escola e USING (sk_escola) JOIN dw.dim_regiao r USING (sk_regiao) JOIN dw.dim_tempo t USING (sk_tempo) WHERE t.ano = 2025 GROUP BY e.sk_escola, e.nome, r.nome_regiao, e.etapa_ensino ORDER BY total DESC LIMIT 15
```

**Resultado:**
```
 rank                                      nome nome_regiao          etapa_ensino  total  tipos_atendidos
    1            Escola Municipal Santa Maria 1      Centro  Ensino Fundamental I    125                8
    2      Escola Municipal Cecilia Meireles 59         Sul                   EJA    122                8
    3 Escola Municipal Prof. Anisio Teixeira 43      Centro          Ensino Medio    121                8
    4      Escola Municipal Cecilia Meireles 19       Oeste                   EJA    119                8
    5           Escola Municipal Maria Clara 44       Norte                   EJA    118                8
    6             Escola Municipal Dom Pedro 22      Centro Ensino Fundamental II    118                8
    7      Escola Municipal Cecilia Meireles 39       Leste                   EJA    118                8
    8          Escola Municipal Helena Keller 8      Centro          Ensino Medio    117                8
    9         Escola Municipal Helena Keller 58       Norte          Ensino Medio    116                8
   10 Escola Municipal Prof. Anisio Teixeira 23       Norte          Ensino Medio    116                8
   11             Escola Municipal Dom Pedro 52         Sul Ensino Fundamental II    115                8
   12              Escola Municipal Sao Jose 40       Oeste     Educacao Infantil    113                8
   13      Escola Municipal Cecilia Meireles 29      Centro                   EJA    112                8
   14         Escola Municipal Darci Ribeiro 57      Centro Ensino Fundamental II    110                8
   15         Escola Municipal Helena Keller 18       Leste          Ensino Medio    109                8
```

**Interpretacao gerencial:** Escolas-polo podem ser referencia para troca de boas praticas com unidades menores.

**Colunas retornadas:** rank, nome, nome_regiao, etapa_ensino, total, tipos_atendidos
**Registros:** 15

---

## Q8. Recursos mais escassos na rede

**Objetivo:** Orientar compras e investimentos.

**SQL:**
```sql
SELECT dr.categoria, dr.tipo_recurso, SUM(fi.quantidade) AS total, COUNT(DISTINCT fi.sk_escola) AS escolas FROM dw.fato_infraestrutura fi JOIN dw.dim_recurso dr USING (sk_recurso) JOIN dw.dim_tempo t USING (sk_tempo) WHERE t.ano = 2025 GROUP BY dr.categoria, dr.tipo_recurso ORDER BY total ASC
```

**Resultado:**
```
  categoria                     tipo_recurso  total  escolas
 estrutural Sala de Recursos Multifuncionais     29       60
 estrutural                  Rampa de acesso     79       60
 estrutural                         Elevador     83       60
 estrutural                       Piso tatil     96       60
 estrutural               Banheiro acessivel     97       60
     humano               Professor de Apoio    104       60
     humano                  Guia-interprete    113       60
     humano             Interprete de Libras    125       60
tecnologico      Software de leitura de tela    143       60
   material              Mobiliario adaptado    155       60
tecnologico    Computador com acessibilidade    155       60
   material              Material em Braille    166       60
```

**Interpretacao gerencial:** Recursos com baixa cobertura devem ser priorizados em licitacoes e contratos.

**Colunas retornadas:** categoria, tipo_recurso, total, escolas
**Registros:** 12

---

## Q9. Matriculas por etapa de ensino

**Objetivo:** Identificar gargalos de transicao.

**SQL:**
```sql
SELECT d.tipo, COUNT(DISTINCT fm.sk_escola) FILTER (WHERE e.etapa_ensino = 'Educacao Infantil') AS infantil, COUNT(DISTINCT fm.sk_escola) FILTER (WHERE e.etapa_ensino = 'Ensino Fundamental I') AS fund1, COUNT(DISTINCT fm.sk_escola) FILTER (WHERE e.etapa_ensino = 'Ensino Fundamental II') AS fund2, COUNT(DISTINCT fm.sk_escola) FILTER (WHERE e.etapa_ensino = 'Ensino Medio') AS medio FROM dw.fato_matricula fm JOIN dw.dim_deficiencia d USING (sk_deficiencia) JOIN dw.dim_escola e USING (sk_escola) JOIN dw.dim_tempo t USING (sk_tempo) WHERE t.ano = 2025 AND fm.quantidade > 0 GROUP BY d.tipo ORDER BY d.tipo
```

**Resultado:**
```
                          tipo  infantil  fund1  fund2  medio
Altas Habilidades/Superdotacao        12     12     12     12
          Deficiencia Auditiva        12     12     12     12
            Deficiencia Fisica        12     12     12     12
       Deficiencia Intelectual        12     12     12     12
          Deficiencia Multipla        12     12     12     12
            Deficiencia Visual        12     12     12     12
                 Surdocegueira        12     12     12     12
Transtorno do Espectro Autista        12     12     12     12
```

**Interpretacao gerencial:** Queda brusca no Ensino Medio indica evasao ou falta de oferta de AEE nesse nivel.

**Colunas retornadas:** tipo, infantil, fund1, fund2, medio
**Registros:** 8

---

## Q10. Retencao semestral (1o vs 2o semestre)

**Objetivo:** Detectar evasao ou perda de vinculo.

**SQL:**
```sql
SELECT t.ano, SUM(fm.quantidade) FILTER (WHERE t.semestre = 1) AS sem1, SUM(fm.quantidade) FILTER (WHERE t.semestre = 2) AS sem2, SUM(fm.quantidade) FILTER (WHERE t.semestre = 2) - SUM(fm.quantidade) FILTER (WHERE t.semestre = 1) AS variacao, ROUND((SUM(fm.quantidade) FILTER (WHERE t.semestre = 2) - SUM(fm.quantidade) FILTER (WHERE t.semestre = 1))::numeric / NULLIF(SUM(fm.quantidade) FILTER (WHERE t.semestre = 1), 0) * 100, 2) AS var_pct FROM dw.fato_matricula fm JOIN dw.dim_tempo t USING (sk_tempo) GROUP BY t.ano ORDER BY t.ano
```

**Resultado:**
```
 ano  sem1  sem2  variacao  var_pct
2019  1815  1764       -51    -2.81
2020  1957  1925       -32    -1.64
2021  2119  2083       -36    -1.70
2022  2299  2334        35     1.52
2023  2481  2388       -93    -3.75
2024  2485  2515        30     1.21
2025  2660  2626       -34    -1.28
```

**Interpretacao gerencial:** Variacao negativa entre semestres indica possivel evasao e precisa de investigacao.

**Colunas retornadas:** ano, sem1, sem2, variacao, var_pct
**Registros:** 7

---

## Sintese dos Principais Insights

1. A rede apresenta crescimento sustentado de matriculas inclusivas ao longo dos anos.
2. Existem desigualdades regionais significativas na cobertura de AEE.
3. Ha escolas com alunos publico-alvo mas sem infraestrutura minima (SRM).
4. A zona rural concentra menor oferta de recursos especializados.
5. Certos recursos (guia-interprete, software de leitura) sao particularmente escassos.

## Recomendacoes para a Gestao

- **Priorizar** escolas identificadas no gap de infraestrutura (Q4).
- **Reforc ar** profissionais de AEE nas regioes com baixa cobertura (Q3).
- **Investigar** escolas com razao aluno/professor critica (Q6).
- **Planejar** politicas de equidade territorial (Q5).
- **Monitorar** retencao semestral para combater evasao (Q10).

## Limitacoes

- Dados sinteticos: nao refletem realidade estatistica.
- Rede ficticia: dimensao reduzida (60 escolas).
- Sem dados financeiros ou de desempenho academico.
- Interpretacoes sao ilustrativas — em cenario real exigiriam validacao com especialistas.