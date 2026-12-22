SET search_path TO dw;

DO $ $
DECLARE
    v_tempo       RECORD;
    v_escola      RECORD;
    v_defic       RECORD;
    v_recurso     RECORD;
    v_fator_ano   NUMERIC;
    v_peso_zona   NUMERIC;
    v_qtd         INT;
    v_vagas       INT;
    v_atendidos   INT;
    v_possui_srm  BOOLEAN;
BEGIN
    DELETE FROM dw.fato_matricula;
    DELETE FROM dw.fato_aee;
    DELETE FROM dw.fato_infraestrutura;

    FOR v_tempo IN SELECT * FROM dw.dim_tempo LOOP
        v_fator_ano := 1.0 + (v_tempo.ano - 2019) * 0.08;

        FOR v_escola IN
            SELECT e.*, r.zona
            FROM dw.dim_escola e
            JOIN dw.dim_regiao r USING (sk_regiao)
        LOOP
            v_peso_zona := CASE WHEN v_escola.zona = 'urbana' THEN 1.5 ELSE 0.6 END;

            FOR v_defic IN SELECT * FROM dw.dim_deficiencia LOOP
                v_qtd := GREATEST(0, (random() * 6 * v_peso_zona * v_fator_ano)::int);

                IF v_qtd > 0 THEN
                    INSERT INTO dw.fato_matricula
                        (sk_tempo, sk_escola, sk_deficiencia, quantidade)
                    VALUES
                        (v_tempo.sk_tempo, v_escola.sk_escola, v_defic.sk_deficiencia, v_qtd);

                    v_vagas := GREATEST(v_qtd, (v_qtd * 1.15)::int);
                    v_atendidos := LEAST(v_vagas, (v_qtd * (0.60 + random() * 0.35))::int);

                    INSERT INTO dw.fato_aee
                        (sk_tempo, sk_escola, sk_deficiencia, vagas_ofertadas, alunos_atendidos)
                    VALUES
                        (v_tempo.sk_tempo, v_escola.sk_escola, v_defic.sk_deficiencia, v_vagas, v_atendidos);
                END IF;
            END LOOP;

            IF v_tempo.semestre = 1 THEN
                v_possui_srm := (random() < 0.55);

                FOR v_recurso IN SELECT * FROM dw.dim_recurso LOOP
                    DECLARE v_qtd_recurso INT;
                    BEGIN
                        IF v_recurso.tipo_recurso = 'Sala de Recursos Multifuncionais' THEN
                            v_qtd_recurso := CASE WHEN v_possui_srm THEN 1 ELSE 0 END;
                        ELSIF v_recurso.categoria = 'estrutural' THEN
                            v_qtd_recurso := (random() * 3)::int;
                        ELSIF v_recurso.categoria = 'humano' THEN
                            v_qtd_recurso := (random() * 4)::int;
                        ELSE
                            v_qtd_recurso := (random() * 5)::int;
                        END IF;

                        INSERT INTO dw.fato_infraestrutura
                            (sk_tempo, sk_escola, sk_recurso, quantidade)
                        VALUES
                            (v_tempo.sk_tempo, v_escola.sk_escola, v_recurso.sk_recurso, v_qtd_recurso);
                    END;
                END LOOP;
            END IF;
        END LOOP;
    END LOOP;
END $ $;

SELECT 'fato_matricula' AS tabela, COUNT(*) AS registros FROM dw.fato_matricula
UNION ALL SELECT 'fato_aee', COUNT(*) FROM dw.fato_aee
UNION ALL SELECT 'fato_infraestrutura', COUNT(*) FROM dw.fato_infraestrutura
ORDER BY 1;