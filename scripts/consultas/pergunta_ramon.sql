USE manutencao_computadores;
GO

-- Pergunta 7: Quanto foi recebido em cada forma de pagamento (pix, cartão, dinheiro etc.) e quantos pagamentos foram feitos
-- em cada uma? Considera somente os pagamentos confirmados (status 2).
-- Recursos: Função, stored procedure, JOIN e índice de cobertura
CREATE NONCLUSTERED INDEX ix_pagamento_forma
    ON pagamento (id_forma_pagamento) INCLUDE (valor, status)
    WITH (DROP_EXISTING = ON);
GO
CREATE OR ALTER FUNCTION dbo.fn_total_forma (@id_forma TINYINT)
RETURNS DECIMAL(12,2)
AS
BEGIN
    RETURN (SELECT ISNULL(SUM(valor), 0) FROM pagamento
            WHERE id_forma_pagamento = @id_forma AND status = 2);
END;
GO
CREATE OR ALTER PROCEDURE dbo.sp_pagamentos_por_forma
AS
BEGIN
    SELECT f.descricao, COUNT(*) AS qtd_pagamentos,
           dbo.fn_total_forma(f.id_forma_pagamento) AS total_recebido
    FROM pagamento p
    INNER JOIN forma_pagamento f ON f.id_forma_pagamento = p.id_forma_pagamento
    WHERE p.status = 2
    GROUP BY f.id_forma_pagamento, f.descricao
    ORDER BY total_recebido DESC;
END;
GO
EXEC dbo.sp_pagamentos_por_forma;
GO
