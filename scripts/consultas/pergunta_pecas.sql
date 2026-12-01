USE manutencao_computadores;
GO

-- Pergunta 2: Quais são as 10 peças mais usadas nos reparos concluídos? Para cada uma, mostrar a categoria, quantas unidades
-- foram usadas, em quantas ordens de serviço apareceu e quanto representa do total de peças usadas pela oficina.
-- Recursos: CTE, JOIN, subconsulta e função de janela
WITH cte_pecas AS (
    SELECT P.nome, C.nome AS categoria, SUM(O.quantidade) AS qtd,
           COUNT(O.id_ordem_servico) AS qtd_ordens
    FROM ordem_servico S WITH (FORCESEEK (ix_os_status (status)))
    INNER JOIN os_peca O ON O.id_ordem_servico = S.id_ordem_servico
    INNER JOIN peca P ON P.id_peca = O.id_peca
    INNER JOIN categoria_peca C ON C.id_categoria_peca = P.id_categoria_peca
    WHERE S.status = 3
    GROUP BY P.nome, C.nome
)
SELECT TOP (10) nome, categoria, qtd, qtd_ordens,
       CAST(qtd * 100.0 / (SELECT SUM(qtd) FROM cte_pecas) AS DECIMAL(5,2)) AS percentual,
       DENSE_RANK() OVER (ORDER BY qtd DESC) AS ranking
FROM cte_pecas
ORDER BY qtd DESC, qtd_ordens DESC, nome;
GO
