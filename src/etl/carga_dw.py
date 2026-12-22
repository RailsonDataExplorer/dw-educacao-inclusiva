# -*- coding: utf-8 -*-
import os, pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
RAW_DIR = Path('data/raw')
SCHEMA = os.getenv('SCHEMA', 'dw')
engine = create_engine(
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

def limpar_fatos():
    with engine.connect() as conn:
        for t in ['fato_infraestrutura','fato_aee','fato_matricula']:
            conn.execute(text(f'DELETE FROM {SCHEMA}.{t}'))
        conn.commit()
    print('Fatos anteriores removidos.')

def carregar_dimensoes():
    for tabela in ['dim_tempo','dim_regiao','dim_deficiencia','dim_recurso']:
        df = pd.read_csv(RAW_DIR / f'{tabela}.csv')
        df.to_sql(tabela, engine, schema=SCHEMA, if_exists='append', index=False, method='multi')
        print(f'  OK {tabela}: {len(df)} linhas')

    df_esc = pd.read_csv(RAW_DIR / 'dim_escola.csv')
    regioes = pd.read_sql(f'SELECT sk_regiao, nome_regiao FROM {SCHEMA}.dim_regiao', engine)
    df_esc = df_esc.merge(regioes, on='nome_regiao')
    df_esc = df_esc[['cod_inep_ficticio','nome','sk_regiao','etapa_ensino','porte']]
    df_esc.to_sql('dim_escola', engine, schema=SCHEMA, if_exists='append', index=False, method='multi')
    print(f'  OK dim_escola: {len(df_esc)} linhas')

def _lookup(tabela, col_nat, col_sk):
    df = pd.read_sql(f'SELECT {col_sk}, {col_nat} FROM {SCHEMA}.{tabela}', engine)
    return dict(zip(df[col_nat], df[col_sk]))

def carregar_fatos():
    sk_tempo = {}
    df_t = pd.read_sql(f'SELECT sk_tempo, ano, semestre FROM {SCHEMA}.dim_tempo', engine)
    for _, r in df_t.iterrows():
        sk_tempo[(r['ano'], r['semestre'])] = r['sk_tempo']

    sk_escola = _lookup('dim_escola', 'cod_inep_ficticio', 'sk_escola')
    sk_defic = _lookup('dim_deficiencia', 'tipo', 'sk_deficiencia')
    sk_rec = _lookup('dim_recurso', 'tipo_recurso', 'sk_recurso')

    for arquivo, tabela, colunas in [
        ('fato_matricula.csv', 'fato_matricula',
         ['sk_tempo','sk_escola','sk_deficiencia','quantidade']),
        ('fato_aee.csv', 'fato_aee',
         ['sk_tempo','sk_escola','sk_deficiencia','vagas_ofertadas','alunos_atendidos']),
    ]:
        df = pd.read_csv(RAW_DIR / arquivo)
        df['sk_tempo'] = df.apply(lambda r: sk_tempo[(r['ano'], r['semestre'])], axis=1)
        df['sk_escola'] = df['cod_inep_ficticio'].map(sk_escola)
        if 'sk_deficiencia' in colunas:
            df['sk_deficiencia'] = df['tipo_deficiencia'].map(sk_defic)
        df = df[colunas]
        df.to_sql(tabela, engine, schema=SCHEMA, if_exists='append', index=False, method='multi')
        print(f'  OK {tabela}: {len(df)} linhas')

    df = pd.read_csv(RAW_DIR / 'fato_infraestrutura.csv')
    df['sk_tempo'] = df.apply(lambda r: sk_tempo[(r['ano'], r['semestre'])], axis=1)
    df['sk_escola'] = df['cod_inep_ficticio'].map(sk_escola)
    df['sk_recurso'] = df['tipo_recurso'].map(sk_rec)
    df = df[['sk_tempo','sk_escola','sk_recurso','quantidade']]
    df.to_sql('fato_infraestrutura', engine, schema=SCHEMA, if_exists='append', index=False, method='multi')
    print(f'  OK fato_infraestrutura: {len(df)} linhas')

def validar_carga():
    tabelas = ['dim_tempo','dim_regiao','dim_escola','dim_deficiencia','dim_recurso',
               'fato_matricula','fato_aee','fato_infraestrutura']
    print('\nContagem final:')
    for t in tabelas:
        n = pd.read_sql(f'SELECT COUNT(*) FROM {SCHEMA}.{t}', engine).iloc[0, 0]
        print(f'  - {t}: {n}')

def main():
    print('Iniciando ETL...')
    limpar_fatos()
    carregar_dimensoes()
    carregar_fatos()
    validar_carga()
    print('\nETL concluido!')

if __name__ == '__main__':
    main()