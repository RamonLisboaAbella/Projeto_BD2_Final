"""
Backend em memória para o modo de demonstração (--demo) da interface.

Imita o contrato de backend/os_dao.py (mesmas funções, mesmos formatos de
retorno e as mesmas mensagens de erro), mas guarda tudo em memória, sem banco
de dados. Serve para testar a tela sem precisar do SQL Server.
"""

from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation


class ErroOrdemServico(Exception):
    """Mesmo tipo de erro do backend real, com mensagem pronta para a tela."""


# ---------------------------------------------------------------------------
# Dados de apoio (combos)
# ---------------------------------------------------------------------------

_EQUIPAMENTOS = {
    1: {"cliente": "Lucas Eduardo Mendes", "equipamento": "Dell Inspiron 15",
        "descricao": "Lucas Eduardo Mendes - Dell Inspiron 15 (SN BR15X001)"},
    2: {"cliente": "Mariana Costa Silveira", "equipamento": "Lenovo IdeaPad 3",
        "descricao": "Mariana Costa Silveira - Lenovo IdeaPad 3"},
    3: {"cliente": "Carlos Henrique Becker", "equipamento": "Apple MacBook Air",
        "descricao": "Carlos Henrique Becker - Apple MacBook Air (SN BR13A777)"},
}

_TECNICOS = {
    1: {"nome": "Rafael Augusto Colombo", "ativo": True},
    2: {"nome": "Gabriel Henrique De Bona", "ativo": True},
    3: {"nome": "Marcos Vinicius Rosso", "ativo": True},
    9: {"nome": "Sergio Antonio Meller", "ativo": False},  # inativo de proposito
}

_STATUS = {
    1: "Aberta",
    2: "Em andamento",
    3: "Concluida",
}

_SERVICOS = {
    1: {"descricao": "Formatacao com Backup de Dados", "valor_base": Decimal("180.00")},
    3: {"descricao": "Limpeza Interna e Troca de Pasta Termica", "valor_base": Decimal("150.00")},
    5: {"descricao": "Upgrade de Memoria RAM", "valor_base": Decimal("70.00")},
    12: {"descricao": "Remocao de Virus e Otimizacao", "valor_base": Decimal("110.00")},
}


# ---------------------------------------------------------------------------
# Ordens de serviço em memória
# ---------------------------------------------------------------------------

_ordens = {}
_garantias = {}  # id da OS -> {"dt_inicio", "prazo_dias", "cobertura"}
_proximo_id = 1


def _nova_os(id_equipamento, id_tecnico, id_status_os, defeito, abertura, conclusao,
             itens, tem_pagamento=False):
    return {
        "id_equipamento": id_equipamento,
        "id_tecnico": id_tecnico,
        "id_status_os": id_status_os,
        "dt_abertura": abertura,
        "dt_conclusao": conclusao,
        "defeito_relatado": defeito,
        "itens": itens,
        "tem_pagamento": tem_pagamento,
    }


def _popular():
    global _proximo_id
    _ordens.clear()
    _garantias.clear()
    hoje = datetime.now().replace(second=0, microsecond=0)
    # OS 1 concluida ha pouco tempo e com garantia de 90 dias (datas relativas a hoje)
    _ordens[1] = _nova_os(
        1, 1, 3, "Notebook nao liga e esquentava muito.",
        hoje - timedelta(days=40), hoje - timedelta(days=38),
        [{"id_servico": 1, "quantidade": 1, "valor_cobrado": Decimal("180.00")},
         {"id_servico": 3, "quantidade": 1, "valor_cobrado": Decimal("150.00")}],
        tem_pagamento=True)  # tem pagamento -> exclusao deve ser bloqueada
    _garantias[1] = {"dt_inicio": (hoje - timedelta(days=38)).date(), "prazo_dias": 90,
                     "cobertura": "Formatacao e limpeza"}
    _ordens[2] = _nova_os(
        2, None, 1, "Sistema lento e com muitos pop-ups.",
        datetime(2025, 10, 2, 11, 0), None,
        [{"id_servico": 12, "quantidade": 1, "valor_cobrado": Decimal("110.00")}])
    _ordens[3] = _nova_os(
        3, 9, 2, "Trocar memoria RAM e revisar o equipamento.",  # tecnico 9 esta inativo
        datetime(2025, 11, 5, 15, 20), None,
        [{"id_servico": 5, "quantidade": 2, "valor_cobrado": Decimal("70.00")}])
    # OS 4: o equipamento da OS 1 voltou dentro da garantia (retorno)
    _ordens[4] = _nova_os(
        1, 1, 2, "Retorno: notebook voltou a esquentar.",
        hoje - timedelta(days=5), None,
        [{"id_servico": 3, "quantidade": 1, "valor_cobrado": Decimal("0.00")}])
    _proximo_id = 5


_popular()


# ---------------------------------------------------------------------------
# Validações (espelham as mensagens do backend real)
# ---------------------------------------------------------------------------

def _validar_id(valor, campo, obrigatorio=True):
    if valor is None or valor == "":
        if obrigatorio:
            raise ErroOrdemServico(f"Informe o campo {campo}.")
        return None
    try:
        numero = int(valor)
    except (TypeError, ValueError):
        raise ErroOrdemServico(f"O campo {campo} deve ser um numero inteiro.") from None
    if numero <= 0:
        raise ErroOrdemServico(f"O campo {campo} deve ser maior que zero.")
    return numero


def _validar_defeito(defeito):
    texto = (defeito or "").strip()
    if not texto:
        raise ErroOrdemServico("Informe o defeito relatado pelo cliente.")
    if len(texto) > 300:
        raise ErroOrdemServico("O defeito relatado deve ter no maximo 300 caracteres.")
    return texto


def _validar_data(valor):
    if valor is None or valor == "":
        return None
    if isinstance(valor, datetime):
        return valor
    if isinstance(valor, date):
        return datetime(valor.year, valor.month, valor.day)
    try:
        return datetime.fromisoformat(str(valor).strip())
    except ValueError:
        raise ErroOrdemServico("A data de conclusao e invalida.") from None


def _validar_itens(itens):
    validados = []
    vistos = set()
    for posicao, item in enumerate(itens or [], start=1):
        id_servico = _validar_id(item.get("id_servico"), f"servico do item {posicao}")
        if id_servico in vistos:
            raise ErroOrdemServico("O mesmo servico foi informado mais de uma vez na OS.")
        vistos.add(id_servico)
        if id_servico not in _SERVICOS:
            raise ErroOrdemServico("Um dos servicos informados nao existe.")

        try:
            quantidade = int(item.get("quantidade", 1))
        except (TypeError, ValueError):
            raise ErroOrdemServico(f"A quantidade do item {posicao} deve ser um numero inteiro.") from None
        if not 1 <= quantidade <= 255:
            raise ErroOrdemServico(f"A quantidade do item {posicao} deve estar entre 1 e 255.")

        try:
            valor = Decimal(str(item.get("valor_cobrado")).replace(",", ".")).quantize(Decimal("0.01"))
        except (InvalidOperation, ValueError):
            raise ErroOrdemServico(f"O valor cobrado do item {posicao} e invalido.") from None
        if valor < 0 or valor >= Decimal("100000000"):
            raise ErroOrdemServico(f"O valor cobrado do item {posicao} deve estar entre 0 e 99.999.999,99.")

        validados.append({"id_servico": id_servico, "quantidade": quantidade, "valor_cobrado": valor})
    return validados


def _conferir_equipamento(id_equipamento):
    if id_equipamento not in _EQUIPAMENTOS:
        raise ErroOrdemServico("O equipamento informado nao existe.")


def _conferir_tecnico(id_tecnico):
    if id_tecnico is not None and id_tecnico not in _TECNICOS:
        raise ErroOrdemServico("O tecnico informado nao existe.")


def _conferir_status(id_status_os):
    if id_status_os not in _STATUS:
        raise ErroOrdemServico("O status informado nao existe.")


def _validar_conclusao(id_status_os, dt_conclusao):
    """Mesma regra do backend real: data de conclusao so existe em OS concluida."""
    if id_status_os == 3 and dt_conclusao is None:
        raise ErroOrdemServico("Informe a data de conclusao da OS concluida.")
    if id_status_os != 3 and dt_conclusao is not None:
        raise ErroOrdemServico("A data de conclusao so pode ser informada quando a OS esta concluida.")


def _total_itens(itens):
    return sum((item["quantidade"] * item["valor_cobrado"] for item in itens), Decimal("0.00"))


# ---------------------------------------------------------------------------
# Combos
# ---------------------------------------------------------------------------

def listar_equipamentos():
    return [{"id_equipamento": i, "descricao": e["descricao"]}
            for i, e in sorted(_EQUIPAMENTOS.items())]


def listar_tecnicos():
    """Somente tecnicos ativos, como no backend real."""
    return [{"id_tecnico": i, "nome": t["nome"]}
            for i, t in sorted(_TECNICOS.items()) if t["ativo"]]


def listar_status():
    return [{"id_status_os": i, "descricao": d} for i, d in sorted(_STATUS.items())]


def listar_servicos():
    return [{"id_servico": i, "descricao": s["descricao"], "valor_base": s["valor_base"]}
            for i, s in sorted(_SERVICOS.items(), key=lambda par: par[1]["descricao"])]


# ---------------------------------------------------------------------------
# READ
# ---------------------------------------------------------------------------

def listar_ordens():
    linhas = []
    for id_os, ordem in sorted(_ordens.items(), reverse=True):
        equip = _EQUIPAMENTOS[ordem["id_equipamento"]]
        tecnico = _TECNICOS[ordem["id_tecnico"]]["nome"] if ordem["id_tecnico"] else None
        linhas.append({
            "id_ordem_servico": id_os,
            "cliente": equip["cliente"],
            "equipamento": equip["equipamento"],
            "tecnico": tecnico,
            "status": _STATUS[ordem["id_status_os"]],
            "dt_abertura": ordem["dt_abertura"],
            "dt_conclusao": ordem["dt_conclusao"],
            "total": _total_itens(ordem["itens"]),
        })
    return linhas


def obter_ordem(id_ordem_servico):
    id_ordem_servico = _validar_id(id_ordem_servico, "id da ordem de servico")
    ordem = _ordens.get(id_ordem_servico)
    if ordem is None:
        return None

    equip = _EQUIPAMENTOS[ordem["id_equipamento"]]
    tecnico = _TECNICOS[ordem["id_tecnico"]]["nome"] if ordem["id_tecnico"] else None
    itens = []
    for item in ordem["itens"]:
        itens.append({
            "id_servico": item["id_servico"],
            "descricao": _SERVICOS[item["id_servico"]]["descricao"],
            "quantidade": item["quantidade"],
            "valor_cobrado": item["valor_cobrado"],
            "subtotal": item["quantidade"] * item["valor_cobrado"],
        })

    return {
        "id_ordem_servico": id_ordem_servico,
        "id_equipamento": ordem["id_equipamento"],
        "id_tecnico": ordem["id_tecnico"],
        "id_status_os": ordem["id_status_os"],
        "dt_abertura": ordem["dt_abertura"],
        "dt_conclusao": ordem["dt_conclusao"],
        "defeito_relatado": ordem["defeito_relatado"],
        "cliente": equip["cliente"],
        "equipamento": equip["equipamento"],
        "tecnico": tecnico,
        "status": _STATUS[ordem["id_status_os"]],
        "itens": itens,
    }


# ---------------------------------------------------------------------------
# CREATE / UPDATE / DELETE
# ---------------------------------------------------------------------------

def inserir_ordem(id_equipamento, id_tecnico, id_status_os, defeito_relatado, itens=None):
    global _proximo_id
    id_equipamento = _validar_id(id_equipamento, "equipamento")
    id_tecnico = _validar_id(id_tecnico, "tecnico", obrigatorio=False)
    id_status_os = _validar_id(id_status_os, "status", obrigatorio=False)
    defeito_relatado = _validar_defeito(defeito_relatado)
    itens = _validar_itens(itens)

    _conferir_equipamento(id_equipamento)
    _conferir_tecnico(id_tecnico)
    if id_status_os is None:
        id_status_os = 1  # DEFAULT da tabela (Aberta)
    _conferir_status(id_status_os)

    novo_id = _proximo_id
    _proximo_id += 1
    agora = datetime.now()
    # OS inserida ja concluida recebe a mesma data em abertura e conclusao
    _ordens[novo_id] = _nova_os(id_equipamento, id_tecnico, id_status_os, defeito_relatado,
                                agora, agora if id_status_os == 3 else None, itens)
    return novo_id


def atualizar_ordem(id_ordem_servico, id_equipamento, id_tecnico, id_status_os,
                    defeito_relatado, dt_conclusao=None, itens=None):
    id_ordem_servico = _validar_id(id_ordem_servico, "id da ordem de servico")
    id_equipamento = _validar_id(id_equipamento, "equipamento")
    id_tecnico = _validar_id(id_tecnico, "tecnico", obrigatorio=False)
    id_status_os = _validar_id(id_status_os, "status")
    defeito_relatado = _validar_defeito(defeito_relatado)
    dt_conclusao = _validar_data(dt_conclusao)
    _validar_conclusao(id_status_os, dt_conclusao)
    itens = _validar_itens(itens)

    ordem = _ordens.get(id_ordem_servico)
    if ordem is None:
        raise ErroOrdemServico(f"A ordem de servico {id_ordem_servico} nao foi encontrada.")

    _conferir_equipamento(id_equipamento)
    _conferir_tecnico(id_tecnico)
    _conferir_status(id_status_os)

    if dt_conclusao is not None and dt_conclusao.date() < ordem["dt_abertura"].date():
        raise ErroOrdemServico("A data de conclusao nao pode ser anterior a data de abertura.")

    ordem["id_equipamento"] = id_equipamento
    ordem["id_tecnico"] = id_tecnico
    ordem["id_status_os"] = id_status_os
    ordem["defeito_relatado"] = defeito_relatado
    ordem["dt_conclusao"] = dt_conclusao
    ordem["itens"] = itens


def excluir_ordem(id_ordem_servico):
    id_ordem_servico = _validar_id(id_ordem_servico, "id da ordem de servico")
    ordem = _ordens.get(id_ordem_servico)
    if ordem is None:
        raise ErroOrdemServico(f"A ordem de servico {id_ordem_servico} nao foi encontrada.")
    if ordem["tem_pagamento"]:
        raise ErroOrdemServico("A OS possui pagamento registrado e nao pode ser excluida.")
    if id_ordem_servico in _garantias:
        raise ErroOrdemServico("A OS possui garantia registrada e nao pode ser excluida.")
    del _ordens[id_ordem_servico]


# ---------------------------------------------------------------------------
# Garantia (imita backend/garantia_dao.py)
# ---------------------------------------------------------------------------

PRAZO_PADRAO = 90


def _fim_garantia(garantia):
    return garantia["dt_inicio"] + timedelta(days=garantia["prazo_dias"])


def _cobre(garantia, ordem_garantia, momento):
    """A garantia cobre o momento: depois da conclusao e ate o ultimo dia do prazo."""
    return (ordem_garantia["dt_conclusao"] is not None
            and momento > ordem_garantia["dt_conclusao"]
            and momento.date() <= _fim_garantia(garantia))


def garantia_ativa(id_equipamento, data_referencia=None, ignorar_os=None):
    id_equipamento = _validar_id(id_equipamento, "equipamento")
    momento = data_referencia or datetime.now()
    candidatas = []
    for id_os, garantia in _garantias.items():
        ordem = _ordens.get(id_os)
        if (ordem and id_os != ignorar_os and ordem["id_equipamento"] == id_equipamento
                and _cobre(garantia, ordem, momento)):
            candidatas.append((garantia["dt_inicio"], id_os))
    if not candidatas:
        return None
    _, id_os = max(candidatas)
    garantia = _garantias[id_os]
    return {"id_ordem_servico": id_os, "dt_conclusao": _ordens[id_os]["dt_conclusao"],
            "dt_inicio": garantia["dt_inicio"], "prazo_dias": garantia["prazo_dias"],
            "dt_fim": _fim_garantia(garantia), "cobertura": garantia["cobertura"]}


def listar_retornos():
    retornos = {}
    for id_os, ordem in _ordens.items():
        ativa = garantia_ativa(ordem["id_equipamento"], ordem["dt_abertura"], ignorar_os=id_os)
        if ativa:
            retornos[id_os] = ativa["id_ordem_servico"]
    return retornos


def listar_garantias():
    return {id_os: _fim_garantia(g) for id_os, g in _garantias.items()}


def obter_garantia(id_ordem_servico):
    id_ordem_servico = _validar_id(id_ordem_servico, "id da ordem de servico")
    garantia = _garantias.get(id_ordem_servico)
    if garantia is None:
        return None
    return {"id_ordem_servico": id_ordem_servico, "dt_inicio": garantia["dt_inicio"],
            "prazo_dias": garantia["prazo_dias"], "dt_fim": _fim_garantia(garantia),
            "cobertura": garantia["cobertura"]}


def salvar_garantia(id_ordem_servico, prazo_dias=PRAZO_PADRAO, cobertura=None):
    id_ordem_servico = _validar_id(id_ordem_servico, "id da ordem de servico")
    try:
        prazo = int(prazo_dias)
    except (TypeError, ValueError):
        raise ErroOrdemServico("O prazo da garantia deve ser um numero inteiro de dias.") from None
    if not 1 <= prazo <= 365:
        raise ErroOrdemServico("O prazo da garantia deve estar entre 1 e 365 dias.")
    cobertura = (cobertura or "").strip()
    if len(cobertura) > 200:
        raise ErroOrdemServico("A cobertura da garantia deve ter no maximo 200 caracteres.")
    ordem = _ordens.get(id_ordem_servico)
    if ordem is None:
        raise ErroOrdemServico(f"A ordem de servico {id_ordem_servico} nao foi encontrada.")
    if ordem["id_status_os"] != 3 or ordem["dt_conclusao"] is None:
        raise ErroOrdemServico("A garantia so pode ser registrada em OS concluida e com data de conclusao.")
    _garantias[id_ordem_servico] = {"dt_inicio": ordem["dt_conclusao"].date(), "prazo_dias": prazo,
                                    "cobertura": cobertura or None}


def remover_garantia(id_ordem_servico):
    id_ordem_servico = _validar_id(id_ordem_servico, "id da ordem de servico")
    _garantias.pop(id_ordem_servico, None)
