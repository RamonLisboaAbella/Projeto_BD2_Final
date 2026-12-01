USE manutencao_computadores;
GO

-- ÍNDICE PARA FUNCTION: fn_tempo_servico

CREATE NONCLUSTERED INDEX ix_os_tempo_servico
ON ordem_servico (id_ordem_servico)
INCLUDE (dt_abertura, dt_conclusao);
GO

-- ÍNDICE PARA TRIGGER: tu_pagamento

CREATE NONCLUSTERED INDEX ix_pagamento_trigger
ON pagamento (id_pagamento)
INCLUDE (id_ordem_servico, status);
GO

-- ÍNDICE PARA PROCEDURE: pr_qtd_tipo_equipamento

CREATE NONCLUSTERED INDEX ix_equipamento_tipo_ranking
ON equipamento (id_tipo_equipamento)
INCLUDE (id_equipamento);
GO
