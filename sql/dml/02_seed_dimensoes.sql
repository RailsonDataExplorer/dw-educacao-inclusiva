SET search_path TO dw;

INSERT INTO dw.dim_tempo (ano, semestre, descricao) VALUES
(2019, 1, '2019.1'), (2019, 2, '2019.2'),
(2020, 1, '2020.1'), (2020, 2, '2020.2'),
(2021, 1, '2021.1'), (2021, 2, '2021.2'),
(2022, 1, '2022.1'), (2022, 2, '2022.2'),
(2023, 1, '2023.1'), (2023, 2, '2023.2'),
(2024, 1, '2024.1'), (2024, 2, '2024.2'),
(2025, 1, '2025.1'), (2025, 2, '2025.2');

INSERT INTO dw.dim_regiao (nome_regiao, zona, codigo_ibge) VALUES
('Centro',           'urbana', '3500001'),
('Norte',            'urbana', '3500002'),
('Sul',              'urbana', '3500003'),
('Leste',            'urbana', '3500004'),
('Oeste',            'urbana', '3500005'),
('Zona Rural Norte', 'rural',  '3500006'),
('Zona Rural Sul',   'rural',  '3500007');

INSERT INTO dw.dim_deficiencia (tipo, categoria) VALUES
('Deficiencia Visual',              'deficiencia'),
('Deficiencia Auditiva',            'deficiencia'),
('Deficiencia Fisica',              'deficiencia'),
('Deficiencia Intelectual',         'deficiencia'),
('Surdocegueira',                   'multipla'),
('Deficiencia Multipla',            'multipla'),
('Transtorno do Espectro Autista',  'tea'),
('Altas Habilidades/Superdotacao',  'ah_superdotacao');

INSERT INTO dw.dim_recurso (tipo_recurso, categoria) VALUES
('Rampa de acesso',                  'estrutural'),
('Elevador',                         'estrutural'),
('Banheiro acessivel',               'estrutural'),
('Piso tatil',                       'estrutural'),
('Sala de Recursos Multifuncionais', 'estrutural'),
('Interprete de Libras',             'humano'),
('Professor de Apoio',               'humano'),
('Guia-interprete',                  'humano'),
('Material em Braille',              'material'),
('Mobiliario adaptado',              'material'),
('Software de leitura de tela',      'tecnologico'),
('Computador com acessibilidade',    'tecnologico');

INSERT INTO dw.dim_escola (cod_inep_ficticio, nome, sk_regiao, etapa_ensino, porte)
SELECT
    'ESC' || LPAD(g::text, 4, '0'),
    'Escola Municipal ' ||
        CASE (g % 10)
            WHEN 0 THEN 'Sao Jose'    WHEN 1 THEN 'Santa Maria'
            WHEN 2 THEN 'Dom Pedro'   WHEN 3 THEN 'Prof. Anisio Teixeira'
            WHEN 4 THEN 'Maria Clara' WHEN 5 THEN 'Paulo Freire'
            WHEN 6 THEN 'Analia Franco' WHEN 7 THEN 'Darci Ribeiro'
            WHEN 8 THEN 'Helena Keller'  WHEN 9 THEN 'Cecilia Meireles'
        END || ' ' || g,
    1 + (g % 7),
    CASE (g % 5)
        WHEN 0 THEN 'Educacao Infantil'
        WHEN 1 THEN 'Ensino Fundamental I'
        WHEN 2 THEN 'Ensino Fundamental II'
        WHEN 3 THEN 'Ensino Medio'
        WHEN 4 THEN 'EJA'
    END,
    CASE WHEN g % 3 = 0 THEN 'pequeno' WHEN g % 3 = 1 THEN 'medio' ELSE 'grande' END
FROM generate_series(1, 60) AS g;