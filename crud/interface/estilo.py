"""Cores, fontes e estilos ttk usados em todas as telas do CRUD."""

from tkinter import ttk

# paleta
FUNDO = "#f3f4f6"
CARTAO = "#ffffff"
BORDA = "#d1d5db"
TEXTO = "#1f2937"
TEXTO_CLARO = "#6b7280"
CABECALHO = "#1e3a5f"
CABECALHO_TEXTO = "#cbd5e1"
PRIMARIA = "#2563eb"
PRIMARIA_ESCURA = "#1d4ed8"
PERIGO = "#dc2626"
PERIGO_ESCURA = "#b91c1c"
SELECAO = "#dbeafe"
LINHA_ALTERNADA = "#f8fafc"
ALERTA_FUNDO = "#fef3c7"
ALERTA_TEXTO = "#92400e"

# fontes
FONTE = ("Segoe UI", 10)
FONTE_NEGRITO = ("Segoe UI Semibold", 10)
FONTE_TITULO = ("Segoe UI Semibold", 16)
FONTE_TOTAL = ("Segoe UI Semibold", 12)

# escala da tela (1.0 = 100%, 1.25 = 125%...), calculada em aplicar()
ESCALA = 1.0


def ativar_alta_resolucao():
    """No Windows com escala (125%, 150%...) evita que a tela fique borrada.

    Deve ser chamado antes de criar o Tk().
    """
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass  # outro sistema ou Windows antigo: segue sem o ajuste


def px(valor):
    """Converte uma medida em pixels (pensada para 100%) para a escala da tela."""
    if isinstance(valor, (tuple, list)):
        return tuple(px(v) for v in valor)
    return int(round(valor * ESCALA))


def _botao(estilo, nome, fundo, fundo_ativo, texto, borda):
    estilo.configure(nome, background=fundo, foreground=texto, bordercolor=borda,
                     lightcolor=fundo, darkcolor=fundo, focuscolor=fundo,
                     font=FONTE_NEGRITO, padding=px((14, 6)))
    estilo.map(nome,
               background=[("disabled", "#e5e7eb"), ("pressed", fundo_ativo), ("active", fundo_ativo)],
               lightcolor=[("pressed", fundo_ativo), ("active", fundo_ativo)],
               darkcolor=[("pressed", fundo_ativo), ("active", fundo_ativo)],
               foreground=[("disabled", TEXTO_CLARO)])


def aplicar(raiz):
    """Configura o tema da aplicação. Deve ser chamado logo após criar o Tk()."""
    global ESCALA
    ESCALA = max(1.0, raiz.winfo_fpixels("1i") / 96)

    raiz.configure(background=FUNDO)
    raiz.option_add("*Font", FONTE)
    raiz.option_add("*TCombobox*Listbox.font", FONTE)
    raiz.option_add("*TCombobox*Listbox.selectBackground", PRIMARIA)
    raiz.option_add("*TCombobox*Listbox.selectForeground", "white")

    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")

    estilo.configure(".", background=FUNDO, foreground=TEXTO, font=FONTE,
                     bordercolor=BORDA, troughcolor=FUNDO)
    estilo.configure("TFrame", background=FUNDO)
    estilo.configure("TLabel", background=FUNDO, foreground=TEXTO)
    estilo.configure("Dica.TLabel", foreground=TEXTO_CLARO)

    # cartões (blocos brancos com borda)
    estilo.configure("Cartao.TFrame", background=CARTAO, relief="solid", borderwidth=1)
    estilo.configure("CartaoInterno.TFrame", background=CARTAO)
    estilo.configure("Cartao.TLabel", background=CARTAO)
    estilo.configure("CartaoDica.TLabel", background=CARTAO, foreground=TEXTO_CLARO)
    estilo.configure("CartaoTotal.TLabel", background=CARTAO, foreground=PRIMARIA_ESCURA,
                     font=FONTE_TOTAL)
    estilo.configure("Alerta.TLabel", background=ALERTA_FUNDO, foreground=ALERTA_TEXTO,
                     font=FONTE_NEGRITO, padding=px((10, 6)))
    estilo.configure("Cartao.TCheckbutton", background=CARTAO, foreground=TEXTO, font=FONTE)
    estilo.map("Cartao.TCheckbutton", background=[("active", CARTAO)])

    # botões
    _botao(estilo, "TButton", CARTAO, "#e5e7eb", TEXTO, BORDA)
    _botao(estilo, "Primario.TButton", PRIMARIA, PRIMARIA_ESCURA, "white", PRIMARIA)
    _botao(estilo, "Perigo.TButton", CARTAO, "#fee2e2", PERIGO, "#fca5a5")
    estilo.map("Primario.TButton", foreground=[("disabled", TEXTO_CLARO)])
    estilo.map("Perigo.TButton", foreground=[("disabled", TEXTO_CLARO), ("active", PERIGO_ESCURA)])

    # campos
    for nome in ("TEntry", "TCombobox", "TSpinbox"):
        estilo.configure(nome, fieldbackground=CARTAO, bordercolor=BORDA,
                         lightcolor=CARTAO, darkcolor=CARTAO, padding=px(4))
        estilo.map(nome,
                   bordercolor=[("focus", PRIMARIA)],
                   lightcolor=[("focus", PRIMARIA)],
                   fieldbackground=[("disabled", "#f3f4f6"), ("readonly", CARTAO)],
                   foreground=[("disabled", TEXTO_CLARO)])
    estilo.map("TCombobox",
               selectbackground=[("readonly", CARTAO)],
               selectforeground=[("readonly", TEXTO)])
    estilo.configure("TCombobox", arrowcolor=TEXTO_CLARO, background=CARTAO)
    estilo.configure("TSpinbox", arrowcolor=TEXTO_CLARO, background=CARTAO)

    # tabelas
    estilo.configure("Treeview", background=CARTAO, fieldbackground=CARTAO, foreground=TEXTO,
                     rowheight=px(28), bordercolor=BORDA, lightcolor=CARTAO, darkcolor=CARTAO)
    estilo.map("Treeview",
               background=[("selected", SELECAO)],
               foreground=[("selected", TEXTO)])
    estilo.configure("Treeview.Heading", background="#e5e7eb", foreground=TEXTO,
                     font=FONTE_NEGRITO, relief="flat", padding=px((6, 5)),
                     bordercolor=BORDA, lightcolor="#e5e7eb", darkcolor="#e5e7eb")
    estilo.map("Treeview.Heading", background=[("active", "#d1d5db")])

    estilo.configure("Vertical.TScrollbar", background="#e5e7eb", troughcolor=CARTAO,
                     bordercolor=CARTAO, lightcolor="#e5e7eb", darkcolor="#e5e7eb",
                     arrowcolor=TEXTO_CLARO, arrowsize=px(14))

    return estilo


def zebrar(tabela):
    """Define as cores das linhas pares/ímpares de um Treeview."""
    tabela.tag_configure("par", background=CARTAO)
    tabela.tag_configure("impar", background=LINHA_ALTERNADA)


def centralizar(janela, pai):
    """Posiciona uma janela no meio da janela pai, sem passar da borda de baixo da tela."""
    janela.update_idletasks()
    x = pai.winfo_rootx() + (pai.winfo_width() - janela.winfo_reqwidth()) // 2
    y = pai.winfo_rooty() + (pai.winfo_height() - janela.winfo_reqheight()) // 2
    # deixa espaço para a barra de título e a barra de tarefas
    limite = janela.winfo_screenheight() - janela.winfo_reqheight() - px(80)
    janela.geometry(f"+{max(x, 0)}+{max(min(y, limite), 0)}")


def estilizar_texto(caixa):
    """Deixa um tk.Text com a mesma cara dos campos ttk."""
    caixa.configure(background=CARTAO, foreground=TEXTO, font=FONTE, relief="flat",
                    borderwidth=0, highlightthickness=1, highlightbackground=BORDA,
                    highlightcolor=PRIMARIA, insertbackground=TEXTO, padx=px(6), pady=px(4))
