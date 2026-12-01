USE manutencao_computadores;
GO

-- Pergunta 4: Em quais etapas do atendimento se concentram as ordens de serviço abertas há mais de sete dias? Para cada etapa,
-- quantas ordens estão em aberto, qual percentual ultrapassou os sete dias e quais são as três ordens mais antigas
-- que precisam ser verificadas primeiro?
-- Recursos: CTE, JOIN e função de janela
WITH abertas AS (
    SELECT id_ordem_servico, dt_abertura,
           CASE status WHEN 1 THEN 'Aberta' ELSE 'Em andamento' END AS etapa,
           DATEDIFF(DAY, dt_abertura, GETDATE()) AS dias,
           ROW_NUMBER() OVER (PARTITION BY status ORDER BY dt_abertura, id_ordem_servico) AS posicao
    FROM ordem_servico
    WHERE status IN (1, 2)
),
por_etapa AS (
    SELECT etapa, COUNT(*) AS em_aberto,
           SUM(CASE WHEN dias > 7 THEN 1 ELSE 0 END) AS mais_de_7_dias
    FROM abertas
    GROUP BY etapa
)
SELECT e.etapa, e.em_aberto, e.mais_de_7_dias,
       CAST(e.mais_de_7_dias * 100.0 / e.em_aberto AS DECIMAL(5,2)) AS percentual,
       a.posicao, a.id_ordem_servico, a.dias
FROM por_etapa e
INNER JOIN abertas a ON a.etapa = e.etapa AND a.posicao <= 3
ORDER BY e.mais_de_7_dias DESC, a.posicao;
GO
