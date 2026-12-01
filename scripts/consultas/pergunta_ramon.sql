-- FUNCTION: total recebido por uma forma de pagamento
CREATE FUNCTION dbo.fn_total_forma (@id_forma TINYINT)
RETURNS DECIMAL(12,2)
AS
BEGIN
    RETURN (SELECT ISNULL(SUM(valor), 0)
            FROM pagamento
            WHERE id_forma_pagamento = @id_forma);
END;
GO

-- STORED PROCEDURE: lista as formas de pagamento com quantidade e total
CREATE PROCEDURE dbo.sp_pagamentos_por_forma
AS
BEGIN
    SELECT f.descricao,
           COUNT(*) AS qtd_pagamentos,
           dbo.fn_total_forma(f.id_forma_pagamento) AS total_recebido
    FROM pagamento p
         INNER JOIN forma_pagamento f ON f.id_forma_pagamento = p.id_forma_pagamento
    GROUP BY f.id_forma_pagamento, f.descricao
    ORDER BY total_recebido DESC;
END;
GO

CREATE INDEX IX_pagamento_forma
    ON pagamento (id_forma_pagamento) INCLUDE (valor);

EXEC dbo.sp_pagamentos_por_forma;
