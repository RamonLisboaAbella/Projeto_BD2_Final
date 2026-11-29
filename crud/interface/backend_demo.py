"""
Backend em memória para o modo de demonstração (--demo) da interface.

Imita o contrato de backend/os_dao.py (mesmas funções, mesmos formatos de
retorno e as mesmas mensagens de erro), mas guarda tudo em memória, sem banco
de dados. Serve para testar a tela sem precisar do SQL Server.
"""

from datetime import date, datetime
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
    2: "Em Analise",
    5: "Em Reparo",
    8: "Concluida",
    9: "Cancelada",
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
_proximo_id = 1


def _nova_os(id_equipamento, id_tecnico, id_status_os, defeito, abertura, conclusao,
             itens, tem_pagamento=False, tem_garantia=False):
    return {
        "id_equipamento": id_equipamento,
        "id_tecnico": id_tecnico,
        "id_status_os": id_status_os,
        "dt_abertura": abertura,
        "dt_conclusao": conclusao,
        "defeito_relatado": defeito,
        "itens": itens,
        "tem_pagamento": tem_pagamento,
        "tem_garantia": tem_garantia,
    }


def _popular():
    global _proximo_id
    _ordens.clear()
    _ordens[1] = _nova_os(
        1, 1, 8, "Notebook nao liga e esquentava muito.",
        datetime(2025, 9, 10, 9, 30), datetime(2025, 9, 12, 14, 0),
        [{"id_servico": 1, "quantidade": 1, "valor_cobrado": Decimal("180.00")},
         {"id_servico": 3, "quantidade": 1, "valor_cobrado": Decimal("150.00")}],
        tem_pagamento=True)  # tem pagamento -> exclusao deve ser bloqueada
    _ordens[2] = _nova_os(
        2, None, 1, "Sistema lento e com muitos pop-ups.",
        datetime(2025, 10, 2, 11, 0), None,
        [{"id_servico": 12, "quantidade": 1, "valor_cobrado": Decimal("110.00")}])
    _ordens[3] = _nova_os(
        3, 9, 5, "Trocar memoria RAM e revisar o equipamento.",  # tecnico 9 esta inativo
        datetime(2025, 11, 5, 15, 20), None,
        [{"id_servico": 5, "quantidade": 2, "valor_cobrado": Decimal("70.00")}])
    _proximo_id = 4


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
    _ordens[novo_id] = _nova_os(id_equipamento, id_tecnico, id_status_os, defeito_relatado,
                                datetime.now(), None, itens)
    return novo_id


def atualizar_ordem(id_ordem_servico, id_equipamento, id_tecnico, id_status_os,
                    defeito_relatado, dt_conclusao=None, itens=None):
    id_ordem_servico = _validar_id(id_ordem_servico, "id da ordem de servico")
    id_equipamento = _validar_id(id_equipamento, "equipamento")
    id_tecnico = _validar_id(id_tecnico, "tecnico", obrigatorio=False)
    id_status_os = _validar_id(id_status_os, "status")
    defeito_relatado = _validar_defeito(defeito_relatado)
    dt_conclusao = _validar_data(dt_conclusao)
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
    if ordem["tem_garantia"]:
        raise ErroOrdemServico("A OS possui garantia registrada e nao pode ser excluida.")
    del _ordens[id_ordem_servico]
