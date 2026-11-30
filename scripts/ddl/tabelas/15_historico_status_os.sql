USE manutencao_computadores;
GO

/*==============================================================*/
/* Table: historico_status_os                                   */
/*==============================================================*/
CREATE TABLE historico_status_os (
    id_historico       INT      IDENTITY(1,1) NOT NULL,
    id_ordem_servico   INT      NOT NULL,
    status_anterior    TINYINT  NULL,
    status_novo        TINYINT  NOT NULL,
    dt_alteracao       DATETIME NOT NULL CONSTRAINT df_historico_dt_alteracao DEFAULT (GETDATE()),

    CONSTRAINT pk_historico_status_os       PRIMARY KEY CLUSTERED (id_historico),
    CONSTRAINT fk_historico_os              FOREIGN KEY (id_ordem_servico)   REFERENCES ordem_servico (id_ordem_servico),
    CONSTRAINT ck_historico_status_anterior CHECK (status_anterior IS NULL OR status_anterior IN (1, 2, 3)),
    CONSTRAINT ck_historico_status_novo     CHECK (status_novo IN (1, 2, 3)),
    CONSTRAINT ck_historico_status_mudou    CHECK (status_anterior IS NULL OR status_anterior <> status_novo)
);
GO
