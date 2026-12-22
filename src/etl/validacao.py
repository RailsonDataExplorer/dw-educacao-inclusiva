# -*- coding: utf-8 -*-
import os, pytest
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
SCHEMA = os.getenv('SCHEMA', 'dw')
engine = create_engine(
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

def _count(sql):
    with engine.connect() as conn:
        return conn.execute(text(sql)).scalar()

def test_volume_minimo_fatos():
    total = _count(f"""
        SELECT (SELECT COUNT(*) FROM {SCHEMA}.fato_matricula)
             + (SELECT COUNT(*) FROM {SCHEMA}.fato_aee)
             + (SELECT COUNT(*) FROM {SCHEMA}.fato_infraestrutura)
    """)
    assert total >= 10000, f'Volume insuficiente: {total}'

def test_sem_orfaos_matricula():
    n = _count(f"""
        SELECT COUNT(*) FROM {SCHEMA}.fato_matricula fm
        LEFT JOIN {SCHEMA}.dim_escola e USING (sk_escola)
        WHERE e.sk_escola IS NULL
    """)
    assert n == 0

def test_quantidades_nao_negativas():
    n = _count(f"SELECT COUNT(*) FROM {SCHEMA}.fato_matricula WHERE quantidade < 0")
    assert n == 0

def test_aee_coerente():
    n = _count(f"""
        SELECT COUNT(*) FROM {SCHEMA}.fato_aee
        WHERE alunos_atendidos > vagas_ofertadas
    """)
    assert n == 0

def test_privacidade_sem_dados_pessoais():
    proibidos = {'nome_aluno','cpf','rg','data_nascimento','laudo','diagnostico'}
    with engine.connect() as conn:
        rows = conn.execute(text(f"""
            SELECT table_name, column_name FROM information_schema.columns
            WHERE table_schema = '{SCHEMA}'
        """)).fetchall()
    for _, col in rows:
        assert col.lower() not in proibidos, f'Coluna proibida: {col}'

def test_sem_duplicatas_chave_composta():
    n = _count(f"""
        SELECT COUNT(*) FROM (
            SELECT sk_tempo, sk_escola, sk_deficiencia, COUNT(*)
            FROM {SCHEMA}.fato_matricula
            GROUP BY 1,2,3 HAVING COUNT(*) > 1
        ) x
    """)
    assert n == 0

def test_cobertura_temporal_completa():
    n = _count(f"""
        SELECT COUNT(DISTINCT ano) FROM {SCHEMA}.dim_tempo
        WHERE ano BETWEEN 2019 AND 2025
    """)
    assert n == 7