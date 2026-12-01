USE manutencao_computadores;
GO

-- Pergunta 3: Qual o ranking dos técnicos ativos por faturamento em OS concluídas (mão de obra, peças,
-- ticket médio, tempo médio e participação na receita), considerando os técnicos cujo faturamento
-- médio por OS supera a média por OS concluída da oficina?
-- Recursos: CTE, JOIN, subconsulta, função e função de janela
WITH os_valor AS (
    -- serviços e peças são somados em separado para não multiplicar linhas
    SELECT os.id_ordem_servico, os.id_tecnico, os.dt_abertura, os.dt_conclusao,
           COALESCE((SELECT SUM(s.quantidade * s.valor_cobrado) FROM os_servico s
                     WHERE s.id_ordem_servico = os.id_ordem_servico), 0) AS mao_obra,
           COALESCE((SELECT SUM(p.quantidade * p.preco_unitario) FROM os_peca p
                     WHERE p.id_ordem_servico = os.id_ordem_servico), 0) AS pecas
    FROM ordem_servico os
    WHERE os.status = 3
),
por_tecnico AS (
    SELECT id_tecnico,
           COUNT(*) AS qtd_os,
           SUM(mao_obra) AS mao_obra,
           SUM(pecas) AS pecas,
           SUM(mao_obra + pecas) AS faturamento,
           AVG(mao_obra + pecas) AS ticket_medio,
           AVG(DATEDIFF(MINUTE, dt_abertura, dt_conclusao) / 60.0) AS horas,
           AVG(CAST(dbo.fn_tempo_servico(id_ordem_servico) AS DECIMAL(10,2))) AS dias
    FROM os_valor
    WHERE id_tecnico IS NOT NULL
    GROUP BY id_tecnico
)
SELECT DENSE_RANK() OVER (ORDER BY pt.faturamento DESC) AS ranking,
       t.nome, pt.qtd_os, pt.mao_obra, pt.pecas, pt.faturamento,
       CAST(pt.ticket_medio AS DECIMAL(10,2)) AS ticket_medio,
       CAST(pt.horas AS DECIMAL(10,1)) AS horas_media,
       CAST(pt.dias AS DECIMAL(10,1)) AS dias_media,
       CAST(pt.faturamento * 100.0 / (SELECT SUM(mao_obra + pecas) FROM os_valor) AS DECIMAL(5,2)) AS participacao
FROM por_tecnico pt
INNER JOIN tecnico t ON t.id_tecnico = pt.id_tecnico
WHERE t.ativo = 1
  AND pt.ticket_medio > (SELECT AVG(mao_obra + pecas) FROM os_valor)
ORDER BY ranking;
GO
