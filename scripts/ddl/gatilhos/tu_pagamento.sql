USE manutencao_computadores;
GO

-- Quando um pagamento passa para confirmado (status 2), conclui a ordem de serviço.
-- Justificativa: a regra vale para qualquer origem da alteração (aplicação, script ou SSMS).
-- Uma OS que já tem data de conclusão não é alterada.
CREATE OR ALTER TRIGGER tu_pagamento ON pagamento
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE os
       SET dt_conclusao = GETDATE(),
           status       = 3
    FROM ordem_servico os
    WHERE os.dt_conclusao IS NULL
      AND EXISTS (SELECT 1
                  FROM inserted i
                  INNER JOIN deleted d ON d.id_pagamento = i.id_pagamento
                  WHERE i.id_ordem_servico = os.id_ordem_servico
                    AND i.status = 2
                    AND d.status <> 2);
END;
GO
