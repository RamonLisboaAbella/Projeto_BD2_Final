"""Janela principal do CRUD: listagem das OS, busca e botões Nova/Editar/Excluir."""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from decimal import Decimal

from . import estilo, formato
from .formulario_os import FormularioOS


# (chave interna, titulo, largura)
COLUNAS = [
    ("numero", "Nº", 50),
    ("cliente", "Cliente", 165),
    ("equipamento", "Equipamento", 160),
    ("tecnico", "Técnico", 150),
    ("status", "Status", 115),
    ("abertura", "Abertura", 90),
    ("conclusao", "Conclusão", 90),
    ("total", "Total", 110),
]

# como ordenar cada coluna ao clicar no cabeçalho
ORDENACAO = {
    "numero": lambda o: o["id_ordem_servico"],
    "cliente": lambda o: (o.get("cliente") or "").lower(),
    "equipamento": lambda o: (o.get("equipamento") or "").lower(),
    "tecnico": lambda o: (o.get("tecnico") or "").lower(),
    "status": lambda o: (o.get("status") or "").lower(),
    "abertura": lambda o: o.get("dt_abertura") or datetime.min,
    "conclusao": lambda o: o.get("dt_conclusao") or datetime.min,
    "total": lambda o: Decimal(str(o.get("total") or 0)),
}


class JanelaPrincipal(ttk.Frame):
    def __init__(self, raiz, backend, subtitulo="Manutenção de computadores"):
        super().__init__(raiz)
        self.raiz = raiz
        self.backend = backend
        self.subtitulo = subtitulo
        self.ordens = []
        self.coluna_ordem = "numero"
        self.ordem_inversa = True
        self.pack(fill="both", expand=True)
        self._montar()
        self.atualizar_lista()

    def _montar(self):
        # faixa de título
        topo = tk.Frame(self, background=estilo.CABECALHO, padx=18, pady=12)
        topo.pack(fill="x")
        tk.Label(topo, text="Ordens de Serviço", font=estilo.FONTE_TITULO,
                 background=estilo.CABECALHO, foreground="white").pack(anchor="w")
        tk.Label(topo, text=self.subtitulo, background=estilo.CABECALHO,
                 foreground=estilo.CABECALHO_TEXTO).pack(anchor="w")

        conteudo = ttk.Frame(self, padding=(16, 14, 16, 10))
        conteudo.pack(fill="both", expand=True)

        # barra de busca e ações
        barra = ttk.Frame(conteudo)
        barra.pack(fill="x", pady=(0, 10))

        ttk.Label(barra, text="Buscar:").pack(side="left")
        self.var_busca = tk.StringVar()
        self.var_busca.trace_add("write", lambda *args: self._filtrar())
        entrada = ttk.Entry(barra, textvariable=self.var_busca, width=32)
        entrada.pack(side="left", padx=(6, 6))
        ttk.Button(barra, text="Limpar", command=lambda: self.var_busca.set("")).pack(side="left")
        ttk.Button(barra, text="⟳  Atualizar", command=self.atualizar_lista).pack(side="left", padx=6)

        ttk.Button(barra, text="Excluir", style="Perigo.TButton",
                   command=self._excluir).pack(side="right")
        ttk.Button(barra, text="Editar", command=self._editar).pack(side="right", padx=6)
        ttk.Button(barra, text="+  Nova OS", style="Primario.TButton",
                   command=self._nova).pack(side="right")

        # tabela
        quadro = ttk.Frame(conteudo, style="Cartao.TFrame", padding=1)
        quadro.pack(fill="both", expand=True)

        rolagem = ttk.Scrollbar(quadro, orient="vertical")
        rolagem.pack(side="right", fill="y")

        self.tabela = ttk.Treeview(quadro, columns=[c[0] for c in COLUNAS], show="headings",
                                   yscrollcommand=rolagem.set)
        rolagem.configure(command=self.tabela.yview)
        for chave, titulo, largura in COLUNAS:
            self.tabela.heading(chave, text=titulo, command=lambda c=chave: self._ordenar(c))
            ancora = "e" if chave in ("numero", "total") else "w"
            if chave in ("abertura", "conclusao"):
                ancora = "center"
            self.tabela.column(chave, width=largura, anchor=ancora)
        estilo.zebrar(self.tabela)
        self.tabela.pack(side="left", fill="both", expand=True)
        self.tabela.bind("<Double-1>", lambda evento: self._editar())
        self.tabela.bind("<Delete>", lambda evento: self._excluir())

        self.var_rodape = tk.StringVar()
        ttk.Label(conteudo, textvariable=self.var_rodape, style="Dica.TLabel").pack(
            anchor="w", pady=(8, 0))

    def atualizar_lista(self, selecionar=None):
        try:
            self.ordens = self.backend.listar_ordens()
        except self.backend.ErroOrdemServico as erro:
            messagebox.showerror("Erro", str(erro))
            return
        self._filtrar(selecionar)

    def _ordenar(self, coluna):
        if self.coluna_ordem == coluna:
            self.ordem_inversa = not self.ordem_inversa
        else:
            self.coluna_ordem = coluna
            self.ordem_inversa = False
        selecao = self.tabela.selection()
        self._filtrar(selecao[0] if selecao else None)

    def _atualizar_cabecalhos(self):
        for chave, titulo, _ in COLUNAS:
            if chave == self.coluna_ordem:
                titulo += "  ▼" if self.ordem_inversa else "  ▲"
            self.tabela.heading(chave, text=titulo)

    def _filtrar(self, selecionar=None):
        texto = self.var_busca.get().strip().lower()
        self.tabela.delete(*self.tabela.get_children())
        ordenadas = sorted(self.ordens, key=ORDENACAO[self.coluna_ordem],
                           reverse=self.ordem_inversa)
        mostradas = 0
        soma = Decimal("0.00")
        for ordem in ordenadas:
            linha = self._formatar_linha(ordem)
            if texto and texto not in " ".join(str(valor).lower() for valor in linha):
                continue
            tag = "par" if mostradas % 2 == 0 else "impar"
            self.tabela.insert("", "end", iid=str(ordem["id_ordem_servico"]),
                               values=linha, tags=(tag,))
            mostradas += 1
            soma += Decimal(str(ordem.get("total") or 0))
        self._atualizar_cabecalhos()

        rodape = f"{mostradas} ordem(ns) de serviço"
        if texto:
            rodape += f" encontrada(s) de {len(self.ordens)}"
        rodape += f"   •   Total listado: {formato.formatar_valor(soma)}"
        self.var_rodape.set(rodape)

        if selecionar is not None and self.tabela.exists(str(selecionar)):
            self.tabela.selection_set(str(selecionar))
            self.tabela.see(str(selecionar))

    def _formatar_linha(self, ordem):
        return (
            ordem["id_ordem_servico"],
            ordem.get("cliente") or "",
            ordem.get("equipamento") or "",
            ordem.get("tecnico") or "-",
            ordem.get("status") or "",
            formato.formatar_data(ordem.get("dt_abertura")),
            formato.formatar_data(ordem.get("dt_conclusao")),
            formato.formatar_valor(ordem.get("total")),
        )

    def _id_selecionado(self):
        selecao = self.tabela.selection()
        if not selecao:
            messagebox.showinfo("Atenção", "Selecione uma ordem de serviço na lista.")
            return None
        return int(selecao[0])

    def _nova(self):
        FormularioOS(self.raiz, self.backend, id_ordem=None,
                     ao_salvar=lambda id_os: self.atualizar_lista(selecionar=id_os))

    def _editar(self):
        id_os = self._id_selecionado()
        if id_os is None:
            return
        FormularioOS(self.raiz, self.backend, id_ordem=id_os,
                     ao_salvar=lambda id_os: self.atualizar_lista(selecionar=id_os))

    def _excluir(self):
        id_os = self._id_selecionado()
        if id_os is None:
            return
        if not messagebox.askyesno("Confirmar exclusão",
                                   f"Deseja realmente excluir a ordem de serviço {id_os}?",
                                   icon="warning"):
            return
        try:
            self.backend.excluir_ordem(id_os)
        except self.backend.ErroOrdemServico as erro:
            messagebox.showerror("Erro", str(erro))
            return
        messagebox.showinfo("Pronto", f"Ordem de serviço {id_os} excluída.")
        self.atualizar_lista()
