USE manutencao_computadores;
GO

-- Tempo de duração da ordem de serviço em dias, da abertura até a conclusão.
-- Retorna NULL se a OS não existir ou ainda não tiver sido concluída.
-- Justificativa: o cálculo fica em um único lugar e pode ser usado em qualquer consulta.
CREATE OR ALTER FUNCTION fn_tempo_servico (@id INT)
RETURNS INT
AS
BEGIN
    DECLARE @tempo INT;

    SELECT @tempo = DATEDIFF(DAY, dt_abertura, dt_conclusao)
    FROM ordem_servico
    WHERE id_ordem_servico = @id AND dt_conclusao IS NOT NULL;

    RETURN @tempo;
END;
GO
