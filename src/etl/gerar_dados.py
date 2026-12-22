# -*- coding: utf-8 -*-
import os, random, numpy as np, pandas as pd
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
SEED = int(os.getenv('SEED', 42))
random.seed(SEED); np.random.seed(SEED)
RAW_DIR = Path('data/raw'); RAW_DIR.mkdir(parents=True, exist_ok=True)

def gerar_dim_tempo():
    rows = []
    for ano in range(2019, 2026):
        for sem in (1, 2):
            rows.append({'ano': ano, 'semestre': sem, 'descricao': f'{ano}.{sem}'})
    return pd.DataFrame(rows)

def gerar_dim_regiao():
    return pd.DataFrame([
        {'nome_regiao': 'Centro',           'zona': 'urbana', 'codigo_ibge': '3500001'},
        {'nome_regiao': 'Norte',            'zona': 'urbana', 'codigo_ibge': '3500002'},
        {'nome_regiao': 'Sul',              'zona': 'urbana', 'codigo_ibge': '3500003'},
        {'nome_regiao': 'Leste',            'zona': 'urbana', 'codigo_ibge': '3500004'},
        {'nome_regiao': 'Oeste',            'zona': 'urbana', 'codigo_ibge': '3500005'},
        {'nome_regiao': 'Zona Rural Norte', 'zona': 'rural',  'codigo_ibge': '3500006'},
        {'nome_regiao': 'Zona Rural Sul',   'zona': 'rural',  'codigo_ibge': '3500007'},
    ])

def gerar_dim_escola(regioes):
    nomes = ['Sao Jose','Santa Maria','Dom Pedro','Prof. Anisio Teixeira','Maria Clara',
             'Paulo Freire','Analia Franco','Darci Ribeiro','Helena Keller','Cecilia Meireles']
    etapas = ['Educacao Infantil','Ensino Fundamental I','Ensino Fundamental II','Ensino Medio','EJA']
    rows = []
    for i in range(1, 61):
        regiao = regioes.iloc[(i-1) % len(regioes)]
        rows.append({
            'cod_inep_ficticio': f'ESC{i:04d}',
            'nome': f'Escola Municipal {nomes[i % len(nomes)]} {i}',
            'nome_regiao': regiao['nome_regiao'],
            'etapa_ensino': etapas[i % len(etapas)],
            'porte': ['pequeno','medio','grande'][i % 3],
        })
    return pd.DataFrame(rows)

def gerar_dim_deficiencia():
    return pd.DataFrame([
        {'tipo': 'Deficiencia Visual',              'categoria': 'deficiencia'},
        {'tipo': 'Deficiencia Auditiva',            'categoria': 'deficiencia'},
        {'tipo': 'Deficiencia Fisica',              'categoria': 'deficiencia'},
        {'tipo': 'Deficiencia Intelectual',         'categoria': 'deficiencia'},
        {'tipo': 'Surdocegueira',                   'categoria': 'multipla'},
        {'tipo': 'Deficiencia Multipla',            'categoria': 'multipla'},
        {'tipo': 'Transtorno do Espectro Autista',  'categoria': 'tea'},
        {'tipo': 'Altas Habilidades/Superdotacao',  'categoria': 'ah_superdotacao'},
    ])

def gerar_dim_recurso():
    return pd.DataFrame([
        {'tipo_recurso': 'Rampa de acesso',                  'categoria': 'estrutural'},
        {'tipo_recurso': 'Elevador',                         'categoria': 'estrutural'},
        {'tipo_recurso': 'Banheiro acessivel',               'categoria': 'estrutural'},
        {'tipo_recurso': 'Piso tatil',                       'categoria': 'estrutural'},
        {'tipo_recurso': 'Sala de Recursos Multifuncionais', 'categoria': 'estrutural'},
        {'tipo_recurso': 'Interprete de Libras',             'categoria': 'humano'},
        {'tipo_recurso': 'Professor de Apoio',               'categoria': 'humano'},
        {'tipo_recurso': 'Guia-interprete',                  'categoria': 'humano'},
        {'tipo_recurso': 'Material em Braille',              'categoria': 'material'},
        {'tipo_recurso': 'Mobiliario adaptado',              'categoria': 'material'},
        {'tipo_recurso': 'Software de leitura de tela',      'categoria': 'tecnologico'},
        {'tipo_recurso': 'Computador com acessibilidade',    'categoria': 'tecnologico'},
    ])

def gerar_fatos(tempo, escolas, deficiencias, recursos):
    zonas = {r['nome_regiao']: r['zona'] for _, r in gerar_dim_regiao().iterrows()}
    fatos_matricula, fatos_aee, fatos_infra = [], [], []

    for _, t in tempo.iterrows():
        ano, sem = t['ano'], t['semestre']
        fator_ano = 1.0 + (ano - 2019) * 0.08

        for _, esc in escolas.iterrows():
            zona = zonas[esc['nome_regiao']]
            peso_zona = 1.5 if zona == 'urbana' else 0.6

            for _, d in deficiencias.iterrows():
                media = 3 * peso_zona * fator_ano
                qtd = min(int(np.random.poisson(media)), 20)
                if qtd > 0:
                    fatos_matricula.append({
                        'ano': ano, 'semestre': sem,
                        'cod_inep_ficticio': esc['cod_inep_ficticio'],
                        'tipo_deficiencia': d['tipo'], 'quantidade': qtd,
                    })
                    vagas = max(qtd, int(qtd * (1.0 + random.uniform(0.05, 0.15))))
                    atendidos = min(vagas, int(qtd * random.uniform(0.60, 0.95)))
                    fatos_aee.append({
                        'ano': ano, 'semestre': sem,
                        'cod_inep_ficticio': esc['cod_inep_ficticio'],
                        'tipo_deficiencia': d['tipo'],
                        'vagas_ofertadas': vagas, 'alunos_atendidos': atendidos,
                    })

            if sem == 1:
                possui_srm = random.random() < 0.55
                for _, r in recursos.iterrows():
                    if r['tipo_recurso'] == 'Sala de Recursos Multifuncionais':
                        qtd_r = 1 if possui_srm else 0
                    elif r['categoria'] == 'estrutural': qtd_r = random.randint(0, 3)
                    elif r['categoria'] == 'humano': qtd_r = random.randint(0, 4)
                    else: qtd_r = random.randint(0, 5)
                    fatos_infra.append({
                        'ano': ano, 'semestre': sem,
                        'cod_inep_ficticio': esc['cod_inep_ficticio'],
                        'tipo_recurso': r['tipo_recurso'], 'quantidade': qtd_r,
                    })

    return pd.DataFrame(fatos_matricula), pd.DataFrame(fatos_aee), pd.DataFrame(fatos_infra)

def main():
    print('Gerando dimensoes...')
    dim_tempo = gerar_dim_tempo()
    dim_regiao = gerar_dim_regiao()
    dim_escola = gerar_dim_escola(dim_regiao)
    dim_deficiencia = gerar_dim_deficiencia()
    dim_recurso = gerar_dim_recurso()

    print('Gerando fatos...')
    fato_matricula, fato_aee, fato_infra = gerar_fatos(
        dim_tempo, dim_escola, dim_deficiencia, dim_recurso
    )

    arquivos = {
        'dim_tempo.csv': dim_tempo, 'dim_regiao.csv': dim_regiao,
        'dim_escola.csv': dim_escola, 'dim_deficiencia.csv': dim_deficiencia,
        'dim_recurso.csv': dim_recurso, 'fato_matricula.csv': fato_matricula,
        'fato_aee.csv': fato_aee, 'fato_infraestrutura.csv': fato_infra,
    }
    for nome, df in arquivos.items():
        df.to_csv(RAW_DIR / nome, index=False)
        print(f'  OK {nome}: {len(df)} linhas')

    total = len(fato_matricula) + len(fato_aee) + len(fato_infra)
    print(f'\nTotal de fatos: {total}')

if __name__ == '__main__':
    main()