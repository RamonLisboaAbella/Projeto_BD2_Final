"""Combobox com busca: ao digitar, as opções que combinam aparecem logo abaixo do campo."""

import tkinter as tk
import unicodedata
from tkinter import ttk

from . import estilo
from .estilo import px

MAX_LINHAS = 8  # linhas visíveis na lista de sugestões

# teclas que não mudam o texto digitado
TECLAS_IGNORADAS = {"Up", "Down", "Left", "Right", "Return", "KP_Enter", "Escape", "Tab",
                    "Home", "End", "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R"}


def normalizar(texto):
    """Minúsculas e sem acentos, para 'joao' achar 'João'."""
    sem_acento = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in sem_acento if not unicodedata.combining(c)).lower().strip()


class ComboBusca(ttk.Combobox):
    """Enquanto se digita, uma lista com as opções que contêm o texto aparece embaixo do campo.

    O cursor continua no campo: seta para baixo/cima anda pelas sugestões, Enter escolhe,
    Esc fecha e um clique na sugestão também escolhe. Se sobrar uma única opção,
    Enter ou sair do campo a escolhe sozinha.
    """

    def __init__(self, pai, valores=(), **opcoes):
        super().__init__(pai, **opcoes)
        self._popup = None
        self._lista = None
        self.definir_valores(valores)
        self.bind("<KeyRelease>", self._ao_digitar, add="+")
        self.bind("<Down>", lambda evento: self._mover(1))
        self.bind("<Up>", lambda evento: self._mover(-1))
        self.bind("<Return>", self._ao_enter)
        self.bind("<KP_Enter>", self._ao_enter)
        self.bind("<Escape>", self._ao_esc)
        self.bind("<FocusOut>", lambda evento: self.after(150, self._saiu_do_campo), add="+")
        self.bind("<Destroy>", lambda evento: self._esconder(), add="+")

    # ------------------------------------------------------------- dados
    def definir_valores(self, valores):
        self._todos = list(valores)
        self["values"] = self._todos

    def valido(self):
        """True se o texto do campo é exatamente uma das opções."""
        return self.get() in self._todos

    def _filtrados(self):
        termo = normalizar(self.get())
        if not termo:
            return list(self._todos)
        return [v for v in self._todos if termo in normalizar(v)]

    # ------------------------------------------------------- sugestões
    def _ao_digitar(self, evento=None):
        if evento is not None and evento.keysym in TECLAS_IGNORADAS:
            return
        achados = self._filtrados()
        self["values"] = achados  # a setinha do combo também mostra só os filtrados
        if self.get().strip() and achados and not self.valido():
            self._mostrar(achados)
        else:
            self._esconder()

    def _mostrar(self, achados):
        if self._popup is None:
            self._popup = tk.Toplevel(self)
            self._popup.withdraw()  # só aparece depois de posicionada
            self._popup.overrideredirect(True)
            self._popup.configure(background=estilo.PRIMARIA)
            self._lista = tk.Listbox(self._popup, activestyle="none", exportselection=False,
                                     relief="flat", borderwidth=0, highlightthickness=0,
                                     font=estilo.FONTE, background=estilo.CARTAO,
                                     foreground=estilo.TEXTO, selectbackground=estilo.PRIMARIA,
                                     selectforeground="white", takefocus=0)
            self._lista.pack(fill="both", expand=True, padx=1, pady=1)
            self._lista.bind("<ButtonRelease-1>", self._clicou)
            self._lista.bind("<Motion>", self._passou_mouse)

        self._lista.delete(0, "end")
        for valor in achados:
            self._lista.insert("end", valor)
        self._lista.configure(height=min(len(achados), MAX_LINHAS))

        self.update_idletasks()
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height()
        altura = self._lista.winfo_reqheight() + 2
        self._popup.geometry(f"{self.winfo_width()}x{altura}+{x}+{y}")
        self._popup.deiconify()
        self._popup.lift()

    def _esconder(self):
        if self._popup is not None and self._popup.winfo_exists():
            self._popup.withdraw()

    def _aberta(self):
        return (self._popup is not None and self._popup.winfo_exists()
                and self._popup.winfo_viewable())

    def _mover(self, passo):
        if not self._aberta():
            return None  # comportamento normal do combo (abre a lista)
        total = self._lista.size()
        atual = self._lista.curselection()
        indice = (atual[0] + passo) if atual else (0 if passo > 0 else total - 1)
        indice = max(0, min(total - 1, indice))
        self._lista.selection_clear(0, "end")
        self._lista.selection_set(indice)
        self._lista.see(indice)
        return "break"

    def _passou_mouse(self, evento):
        indice = self._lista.nearest(evento.y)
        self._lista.selection_clear(0, "end")
        self._lista.selection_set(indice)

    def _clicou(self, evento):
        indice = self._lista.nearest(evento.y)
        self._escolher(self._lista.get(indice))

    def _ao_enter(self, evento=None):
        if self._aberta() and self._lista.curselection():
            self._escolher(self._lista.get(self._lista.curselection()[0]))
            return "break"
        self._esconder()
        self._completar()
        return None

    def _ao_esc(self, evento=None):
        if self._aberta():
            self._esconder()
            return "break"  # não fecha a janela, só a lista
        return None

    def _escolher(self, valor, focar=True):
        self._esconder()
        self.set(valor)
        self.icursor("end")
        self.selection_clear()
        self["values"] = self._todos
        if focar:
            self.focus_set()
        self.event_generate("<<ComboboxSelected>>")

    def _saiu_do_campo(self):
        if not self.winfo_exists() or self.focus_get() is self:
            return
        self._esconder()
        self._completar(focar=False)  # saiu do campo: não puxa o cursor de volta

    def _completar(self, focar=True):
        """Se o texto digitado sobrou com uma única opção, escolhe ela."""
        texto = self.get()
        if texto and not self.valido():
            achados = self._filtrados()
            if len(achados) == 1:
                self._escolher(achados[0], focar=focar)
                return
        if self.valido() or not texto:
            self["values"] = self._todos
