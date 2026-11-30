USE manutencao_computadores;
GO

-- Índices das chaves estrangeiras
CREATE NONCLUSTERED INDEX ix_equipamento_cliente ON equipamento (id_cliente);
CREATE NONCLUSTERED INDEX ix_equipamento_tipo    ON equipamento (id_tipo_equipamento);
CREATE NONCLUSTERED INDEX ix_equipamento_marca   ON equipamento (id_marca);
CREATE NONCLUSTERED INDEX ix_peca_fornecedor     ON peca (id_fornecedor);
CREATE NONCLUSTERED INDEX ix_peca_categoria      ON peca (id_categoria_peca);
CREATE NONCLUSTERED INDEX ix_os_servico_servico  ON os_servico (id_servico);
CREATE NONCLUSTERED INDEX ix_pagamento_os        ON pagamento (id_ordem_servico);
CREATE NONCLUSTERED INDEX ix_pagamento_forma     ON pagamento (id_forma_pagamento);
CREATE NONCLUSTERED INDEX ix_historico_os_data   ON historico_status_os (id_ordem_servico, dt_alteracao);
GO

-- OS por equipamento
CREATE NONCLUSTERED INDEX ix_os_equipamento ON ordem_servico (id_equipamento, dt_abertura);

-- OS por técnico
CREATE NONCLUSTERED INDEX ix_os_tecnico ON ordem_servico (id_tecnico, status);

-- Filtro por status; a data de abertura na chave evita ordenar a fila (pergunta 3)
CREATE NONCLUSTERED INDEX ix_os_status ON ordem_servico (status, dt_abertura)
    INCLUDE (id_equipamento, id_tecnico, dt_conclusao);

-- Quantidade já usada de cada peça (pergunta 6)
CREATE NONCLUSTERED INDEX ix_os_peca_peca ON os_peca (id_peca, id_ordem_servico) INCLUDE (quantidade);

-- Somente as peças que têm estoque mínimo definido (pergunta 6)
CREATE NONCLUSTERED INDEX ix_peca_reposicao ON peca (estoque_atual)
    INCLUDE (estoque_minimo, nome, preco, id_fornecedor)
    WHERE estoque_minimo > 0;
GO
