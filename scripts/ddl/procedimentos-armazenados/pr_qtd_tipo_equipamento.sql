USE manutencao_computadores;
GO

-- Pergunta 1 - Quais os tipos de equipamentos que mais chegam na nossa assistencia técnica?
CREATE OR ALTER PROC pr_qtd_tipo_equipamento
AS
BEGIN
    WITH contagem_cte AS (
        SELECT
            T.nome,
            COUNT(E.id_equipamento) AS qtd
        FROM tipo_equipamento T
        INNER JOIN equipamento E
            ON T.id_tipo_equipamento = E.id_tipo_equipamento
        GROUP BY T.nome
    )

    SELECT
        *,
        DENSE_RANK() OVER (
            ORDER BY qtd DESC
        ) AS ranking
    FROM contagem_cte
    ORDER BY ranking;
END;
GO
