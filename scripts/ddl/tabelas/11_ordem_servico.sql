USE manutencao_computadores;
GO

/*==============================================================*/
/* Table: ordem_servico                                         */
/*==============================================================*/
-- status: 1 = aberta | 2 = em andamento | 3 = concluída
CREATE TABLE ordem_servico (
    id_ordem_servico INT          IDENTITY(1,1) NOT NULL,
    id_equipamento   INT          NOT NULL,
    id_tecnico       SMALLINT     NULL,
    status           TINYINT      NOT NULL CONSTRAINT df_os_status      DEFAULT (1),
    dt_abertura      DATETIME     NOT NULL CONSTRAINT df_os_dt_abertura DEFAULT (GETDATE()),
    dt_conclusao     DATETIME     NULL,
    defeito_relatado VARCHAR(300) NOT NULL,

    CONSTRAINT pk_ordem_servico   PRIMARY KEY CLUSTERED (id_ordem_servico),
    CONSTRAINT fk_os_equipamento  FOREIGN KEY (id_equipamento) REFERENCES equipamento (id_equipamento),
    CONSTRAINT fk_os_tecnico      FOREIGN KEY (id_tecnico)     REFERENCES tecnico (id_tecnico),
    CONSTRAINT ck_os_status       CHECK (status IN (1, 2, 3)),
    CONSTRAINT ck_os_datas        CHECK (dt_conclusao IS NULL OR dt_conclusao >= dt_abertura)
);
GO
