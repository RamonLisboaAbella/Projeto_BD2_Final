USE manutencao_computadores;
GO

-- Pergunta 1: Quais são os tipos de equipamentos recebidos pela empresa, qual é a quantidade de cada tipo, o total de
-- equipamentos recebidos e a representatividade de cada tipo em relação ao total?
-- Recursos: Stored procedure, CTE, JOIN e função de janela
EXEC pr_qtd_tipo_equipamento;

SELECT T.nome, COUNT(*) AS quantidade,
       SUM(COUNT(*)) OVER () AS total,
       CAST(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER () AS DECIMAL(5,2)) AS percentual
FROM equipamento E
INNER JOIN tipo_equipamento T ON T.id_tipo_equipamento = E.id_tipo_equipamento
GROUP BY T.nome
ORDER BY quantidade DESC, T.nome;
GO
