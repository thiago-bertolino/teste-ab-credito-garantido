-- Resultado do teste A/B do Crédito Garantido por grupo (Controle x Variante).
-- Segue o mesmo raciocínio da análise feita na empresa (Athena/Trino), adaptado à
-- base fictícia deste repositório: valores absolutos inventados por sigilo,
-- taxas iguais às do teste real.
--
-- No DuckDB, troque a linha "FROM sessoes_ficticias" por:
--   FROM read_csv_auto('data/sessoes_ficticias.csv')

WITH totais AS (
    SELECT
        grupo,
        SUM(sessoes)                  AS sessoes,
        SUM(pedidos)                  AS pedidos,
        SUM(pedidos_com_cg)           AS pedidos_com_cg,
        SUM(pedidos_cg_cancelados)    AS pedidos_cg_cancelados,
        SUM(gmv)                      AS gmv,
        SUM(receita_passagem)         AS receita_passagem,
        SUM(receita_cg)               AS receita_cg
    FROM sessoes_ficticias
    GROUP BY grupo
)

SELECT
    grupo,
    sessoes,
    ROUND(CAST(pedidos AS DOUBLE) / sessoes, 4)                         AS conversao,
    ROUND(CAST(pedidos_com_cg AS DOUBLE) / pedidos, 4)                  AS adocao_cg,
    ROUND(gmv / pedidos, 2)                                             AS ticket_medio,
    ROUND(gmv / sessoes, 2)                                             AS rpu,
    ROUND(receita_passagem / sessoes, 4)                                AS receita_passagem_por_sessao,
    ROUND(receita_cg / sessoes, 4)                                      AS receita_cg_por_sessao,
    ROUND((receita_passagem + receita_cg) / sessoes, 4)                 AS receita_total_por_sessao,
    ROUND(CAST(pedidos_cg_cancelados AS DOUBLE) / pedidos_com_cg, 4)    AS cancelamento_cg
FROM totais
ORDER BY CASE WHEN grupo = 'Controle' THEN 1 ELSE 2 END;
