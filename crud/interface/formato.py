"""Funções de formatação da interface: datas em dd/mm/aaaa e valores em R$."""

from datetime import date, datetime
from decimal import Decimal


def formatar_data(valor):
    """Converte date/datetime para 'dd/mm/aaaa'. Retorna '' quando for None."""
    if valor is None:
        return ""
    if isinstance(valor, (date, datetime)):
        return valor.strftime("%d/%m/%Y")
    return str(valor)


def formatar_valor(valor):
    """Formata um número como moeda brasileira, ex.: 'R$ 1.234,56'."""
    if valor is None:
        valor = 0
    numero = Decimal(str(valor)).quantize(Decimal("0.01"))
    inteiro, centavos = f"{abs(numero):.2f}".split(".")

    grupos = []
    while len(inteiro) > 3:
        grupos.insert(0, inteiro[-3:])
        inteiro = inteiro[:-3]
    grupos.insert(0, inteiro)

    texto = ".".join(grupos) + "," + centavos
    if numero < 0:
        texto = "-" + texto
    return f"R$ {texto}"


def converter_data(texto):
    """Converte 'dd/mm/aaaa' em date. Retorna None se vazio; lança ValueError se inválido."""
    texto = (texto or "").strip()
    if not texto:
        return None
    try:
        return datetime.strptime(texto, "%d/%m/%Y").date()
    except ValueError:
        raise ValueError("A data de conclusão deve estar no formato dd/mm/aaaa.") from None


def converter_valor(texto):
    """Converte texto em Decimal aceitando vírgula decimal (ex.: '1.234,56' ou '50,00')."""
    texto = (texto or "").strip().replace(" ", "")
    if not texto:
        raise ValueError("Informe o valor cobrado.")
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    try:
        return Decimal(texto)
    except Exception:
        raise ValueError("Valor cobrado inválido.") from None
