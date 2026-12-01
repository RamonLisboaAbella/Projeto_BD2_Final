USE manutencao_computadores;
GO

-- Pergunta 6: Quais peças estão abaixo do estoque mínimo, quanto é preciso comprar de cada uma,
-- de qual fornecedor, por qual custo estimado (pelo preço cadastrado) e quantas já foram usadas?
-- Recursos: CTE, JOIN, subconsulta e função de janela
WITH reposicao AS (
    SELECT p.id_peca, p.nome, p.id_fornecedor, p.estoque_atual, p.estoque_minimo,
           p.estoque_minimo - p.estoque_atual AS comprar,
           (p.estoque_minimo - p.estoque_atual) * p.preco AS custo
    FROM peca p
    WHERE p.estoque_minimo > 0
      AND p.estoque_atual < p.estoque_minimo
)
SELECT r.nome AS peca, f.nome AS fornecedor, r.estoque_atual, r.estoque_minimo,
       r.comprar, r.custo,
       COALESCE((SELECT SUM(o.quantidade) FROM os_peca o WHERE o.id_peca = r.id_peca), 0) AS ja_usadas,
       SUM(r.custo) OVER () AS custo_total
FROM reposicao r
INNER JOIN fornecedor f ON f.id_fornecedor = r.id_fornecedor
ORDER BY r.custo DESC;
GO
