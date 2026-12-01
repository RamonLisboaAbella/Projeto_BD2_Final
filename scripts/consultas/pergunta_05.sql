USE manutencao_computadores;
GO

-- Pergunta 5: Quais marcas de equipamento mais voltam para a oficina dentro do prazo de garantia?
-- Para cada marca, mostrar quantas OS foram concluídas, quantas voltaram na garantia, a taxa de
-- retorno, em quantos dias, em média, o equipamento voltou, o valor das OS de retorno e se a marca
-- está acima da taxa média da oficina.
-- Recursos: CTE, JOIN, subconsulta e função de janela
WITH os_retorno AS (
    SELECT e.id_marca, r.id_ordem_servico AS id_retorno,
           DATEDIFF(DAY, g.dt_inicio, r.dt_abertura) AS dias_ate_voltar
    FROM ordem_servico os
    INNER JOIN equipamento e ON e.id_equipamento = os.id_equipamento
    INNER JOIN garantia g ON g.id_ordem_servico = os.id_ordem_servico
    OUTER APPLY (
        SELECT TOP (1) v.id_ordem_servico, v.dt_abertura
        FROM ordem_servico v
        WHERE v.id_equipamento = os.id_equipamento
          AND v.dt_abertura > os.dt_conclusao
          AND v.dt_abertura < DATEADD(DAY, g.prazo_dias + 1, g.dt_inicio)
        ORDER BY v.dt_abertura
    ) r
    WHERE os.status = 3
),
valor_os AS (
    SELECT o.id_marca, o.id_retorno, o.dias_ate_voltar,
           COALESCE((SELECT SUM(s.quantidade * s.valor_cobrado) FROM os_servico s
                     WHERE s.id_ordem_servico = o.id_retorno), 0)
         + COALESCE((SELECT SUM(p.quantidade * p.preco_unitario) FROM os_peca p
                     WHERE p.id_ordem_servico = o.id_retorno), 0) AS valor
    FROM os_retorno o
),
por_marca AS (
    SELECT id_marca, COUNT(*) AS concluidas, COUNT(id_retorno) AS retornos,
           AVG(dias_ate_voltar * 1.0) AS dias_media, SUM(valor) AS valor_retornos
    FROM valor_os
    GROUP BY id_marca
)
SELECT m.nome AS marca, pm.concluidas, pm.retornos,
       CAST(pm.retornos * 100.0 / pm.concluidas AS DECIMAL(5,2)) AS taxa,
       CAST(pm.dias_media AS DECIMAL(6,1)) AS dias_media, pm.valor_retornos,
       CASE WHEN pm.retornos * 1.0 / pm.concluidas
                 > SUM(pm.retornos) OVER () * 1.0 / SUM(pm.concluidas) OVER ()
            THEN 'Sim' ELSE 'Não' END AS acima_da_media
FROM por_marca pm
INNER JOIN marca m ON m.id_marca = pm.id_marca
ORDER BY taxa DESC, pm.retornos DESC, m.nome;
GO
