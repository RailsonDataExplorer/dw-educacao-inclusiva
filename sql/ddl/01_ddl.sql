-- ============================================================
-- DATA WAREHOUSE - EDUCACAO INCLUSIVA
-- Script DDL - Criacao de Dimensoes e Fatos
-- SGBD: PostgreSQL 16+
-- ============================================================

DROP SCHEMA IF EXISTS dw CASCADE;
CREATE SCHEMA dw;
SET search_path TO dw;

-- DIMENSOES
CREATE TABLE dw.dim_tempo (
    sk_tempo      SERIAL PRIMARY KEY,
    ano           INT NOT NULL CHECK (ano BETWEEN 2015 AND 2030),
    semestre      INT NOT NULL CHECK (semestre IN (1, 2)),
    descricao     VARCHAR(20) NOT NULL,
    UNIQUE (ano, semestre)
);

CREATE TABLE dw.dim_regiao (
    sk_regiao     SERIAL PRIMARY KEY,
    nome_regiao   VARCHAR(100) NOT NULL,
    zona          VARCHAR(20) NOT NULL CHECK (zona IN ('urbana', 'rural')),
    codigo_ibge   VARCHAR(10)
);

CREATE TABLE dw.dim_escola (
    sk_escola           SERIAL PRIMARY KEY,
    cod_inep_ficticio   VARCHAR(20) UNIQUE NOT NULL,
    nome                VARCHAR(150) NOT NULL,
    sk_regiao           INT NOT NULL REFERENCES dw.dim_regiao(sk_regiao),
    etapa_ensino        VARCHAR(50) NOT NULL
                        CHECK (etapa_ensino IN (
                            'Educacao Infantil',
                            'Ensino Fundamental I',
                            'Ensino Fundamental II',
                            'Ensino Medio',
                            'EJA'
                        )),
    porte               VARCHAR(20) CHECK (porte IN ('pequeno', 'medio', 'grande'))
);

CREATE TABLE dw.dim_deficiencia (
    sk_deficiencia  SERIAL PRIMARY KEY,
    tipo            VARCHAR(80) NOT NULL UNIQUE,
    categoria       VARCHAR(40) NOT NULL
                    CHECK (categoria IN ('deficiencia', 'tea', 'ah_superdotacao', 'multipla'))
);

CREATE TABLE dw.dim_recurso (
    sk_recurso      SERIAL PRIMARY KEY,
    tipo_recurso    VARCHAR(100) NOT NULL UNIQUE,
    categoria       VARCHAR(30) NOT NULL
                    CHECK (categoria IN ('estrutural', 'humano', 'material', 'tecnologico'))
);

-- FATOS
CREATE TABLE dw.fato_matricula (
    sk_tempo        INT NOT NULL REFERENCES dw.dim_tempo(sk_tempo),
    sk_escola       INT NOT NULL REFERENCES dw.dim_escola(sk_escola),
    sk_deficiencia  INT NOT NULL REFERENCES dw.dim_deficiencia(sk_deficiencia),
    quantidade      INT NOT NULL CHECK (quantidade >= 0),
    PRIMARY KEY (sk_tempo, sk_escola, sk_deficiencia)
);

CREATE TABLE dw.fato_aee (
    sk_tempo            INT NOT NULL REFERENCES dw.dim_tempo(sk_tempo),
    sk_escola           INT NOT NULL REFERENCES dw.dim_escola(sk_escola),
    sk_deficiencia      INT NOT NULL REFERENCES dw.dim_deficiencia(sk_deficiencia),
    vagas_ofertadas     INT NOT NULL CHECK (vagas_ofertadas >= 0),
    alunos_atendidos    INT NOT NULL CHECK (alunos_atendidos >= 0),
    CONSTRAINT chk_aee_coerente CHECK (alunos_atendidos <= vagas_ofertadas),
    PRIMARY KEY (sk_tempo, sk_escola, sk_deficiencia)
);

CREATE TABLE dw.fato_infraestrutura (
    sk_tempo        INT NOT NULL REFERENCES dw.dim_tempo(sk_tempo),
    sk_escola       INT NOT NULL REFERENCES dw.dim_escola(sk_escola),
    sk_recurso      INT NOT NULL REFERENCES dw.dim_recurso(sk_recurso),
    quantidade      INT NOT NULL CHECK (quantidade >= 0),
    PRIMARY KEY (sk_tempo, sk_escola, sk_recurso)
);

-- INDICES
CREATE INDEX idx_fato_matricula_escola ON dw.fato_matricula(sk_escola);
CREATE INDEX idx_fato_matricula_tempo  ON dw.fato_matricula(sk_tempo);
CREATE INDEX idx_fato_aee_escola       ON dw.fato_aee(sk_escola);
CREATE INDEX idx_fato_infra_escola     ON dw.fato_infraestrutura(sk_escola);
CREATE INDEX idx_dim_escola_regiao     ON dw.dim_escola(sk_regiao);