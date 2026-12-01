"""
Acesso a dados da garantia das ordens de serviço (tabela garantia).

Usado pela interface para:
- avisar quando o equipamento de uma OS ainda está na garantia de outra OS (retorno);
- registrar, alterar ou remover a garantia de uma OS concluída.

Regra de retorno (a mesma da pergunta 5): uma OS é retorno quando o mesmo
equipamento volta depois da conclusão de outra OS e dentro do prazo da garantia
dela (de dt_inicio até dt_inicio + prazo_dias, incluindo o último dia).
"""

from datetime import datetime

from .os_dao import ErroOrdemServico, _consultar, _executar_transacao, _validar_id

PRAZO_PADRAO = 90  # DEFAULT de garantia.prazo_dias


def _validar_prazo(prazo_dias):
    try:
        prazo = int(prazo_dias)
    except (TypeError, ValueError):
        raise ErroOrdemServico("O prazo da garantia deve ser um número inteiro de dias.") from None
    if not 1 <= prazo <= 365:  # ck_garantia_prazo
        raise ErroOrdemServico("O prazo da garantia deve estar entre 1 e 365 dias.")
    return prazo


def _validar_cobertura(cobertura):
    texto = (cobertura or "").strip()
    if len(texto) > 200:
        raise ErroOrdemServico("A cobertura da garantia deve ter no máximo 200 caracteres.")
    return texto or None


# ---------------------------------------------------------------------------
# READ
# ---------------------------------------------------------------------------

def garantia_ativa(id_equipamento, data_referencia=None, ignorar_os=None):
    """Garantia de outra OS do equipamento que cobre a data de referência (padrão: agora).

    Devolve None se o equipamento não estiver na garantia, ou um dicionário com
    id_ordem_servico (OS que deu a garantia), dt_conclusao, dt_inicio, prazo_dias,
    dt_fim e cobertura.
    """
    id_equipamento = _validar_id(id_equipamento, "equipamento")
    referencia = data_referencia or datetime.now()
    linhas = _consultar(
        """
        SELECT TOP (1) o.id_ordem_servico, o.dt_conclusao, g.dt_inicio, g.prazo_dias,
               DATEADD(DAY, g.prazo_dias, g.dt_inicio) AS dt_fim, g.cobertura
        FROM garantia g
        INNER JOIN ordem_servico o ON o.id_ordem_servico = g.id_ordem_servico
        WHERE o.id_equipamento = ?
          AND o.id_ordem_servico <> ?
          AND o.dt_conclusao < ?
          AND ? < DATEADD(DAY, g.prazo_dias + 1, g.dt_inicio)
        ORDER BY g.dt_inicio DESC;
        """,
        (id_equipamento, ignorar_os or 0, referencia, referencia),
    )
    return linhas[0] if linhas else None


def listar_retornos():
    """Dicionário {id da OS de retorno: id da OS que deu a garantia}."""
    linhas = _consultar(
        """
        SELECT r.id_ordem_servico, orig.id_ordem_servico AS id_os_garantia
        FROM ordem_servico r
        CROSS APPLY (
            SELECT TOP (1) o.id_ordem_servico
            FROM ordem_servico o
            INNER JOIN garantia g ON g.id_ordem_servico = o.id_ordem_servico
            WHERE o.id_equipamento = r.id_equipamento
              AND o.id_ordem_servico <> r.id_ordem_servico
              AND r.dt_abertura > o.dt_conclusao
              AND r.dt_abertura < DATEADD(DAY, g.prazo_dias + 1, g.dt_inicio)
            ORDER BY g.dt_inicio DESC
        ) orig;
        """
    )
    return {linha["id_ordem_servico"]: linha["id_os_garantia"] for linha in linhas}


def listar_garantias():
    """Dicionário {id da OS: data final da garantia} das OS que têm garantia registrada."""
    linhas = _consultar(
        "SELECT id_ordem_servico, DATEADD(DAY, prazo_dias, dt_inicio) AS dt_fim FROM garantia;"
    )
    return {linha["id_ordem_servico"]: linha["dt_fim"] for linha in linhas}


def obter_garantia(id_ordem_servico):
    """Garantia registrada para a OS ou None."""
    id_ordem_servico = _validar_id(id_ordem_servico, "id da ordem de serviço")
    linhas = _consultar(
        """
        SELECT id_ordem_servico, dt_inicio, prazo_dias,
               DATEADD(DAY, prazo_dias, dt_inicio) AS dt_fim, cobertura
        FROM garantia
        WHERE id_ordem_servico = ?;
        """,
        (id_ordem_servico,),
    )
    return linhas[0] if linhas else None


# ---------------------------------------------------------------------------
# CREATE / UPDATE / DELETE
# ---------------------------------------------------------------------------

def salvar_garantia(id_ordem_servico, prazo_dias=PRAZO_PADRAO, cobertura=None):
    """Registra (ou altera) a garantia da OS. O início é a data de conclusão da OS."""
    id_ordem_servico = _validar_id(id_ordem_servico, "id da ordem de serviço")
    prazo = _validar_prazo(prazo_dias)
    cobertura = _validar_cobertura(cobertura)

    def operacao(cursor):
        cursor.execute(
            "SELECT status, dt_conclusao FROM ordem_servico WITH (UPDLOCK) WHERE id_ordem_servico = ?;",
            id_ordem_servico,
        )
        ordem = cursor.fetchone()
        if ordem is None:
            raise ErroOrdemServico(f"A ordem de serviço {id_ordem_servico} não foi encontrada.")
        if ordem.status != 3 or ordem.dt_conclusao is None:
            raise ErroOrdemServico("A garantia só pode ser registrada em OS concluída e com data de conclusão.")

        inicio = ordem.dt_conclusao.date()
        cursor.execute("SELECT 1 FROM garantia WITH (UPDLOCK) WHERE id_ordem_servico = ?;", id_ordem_servico)
        if cursor.fetchone():
            cursor.execute(
                "UPDATE garantia SET dt_inicio = ?, prazo_dias = ?, cobertura = ? WHERE id_ordem_servico = ?;",
                (inicio, prazo, cobertura, id_ordem_servico),
            )
        else:
            cursor.execute(
                "INSERT INTO garantia (id_ordem_servico, dt_inicio, prazo_dias, cobertura) VALUES (?, ?, ?, ?);",
                (id_ordem_servico, inicio, prazo, cobertura),
            )

    _executar_transacao(operacao)


def remover_garantia(id_ordem_servico):
    """Remove a garantia registrada da OS (se existir)."""
    id_ordem_servico = _validar_id(id_ordem_servico, "id da ordem de serviço")
    _executar_transacao(
        lambda cursor: cursor.execute("DELETE FROM garantia WHERE id_ordem_servico = ?;", id_ordem_servico)
    )
