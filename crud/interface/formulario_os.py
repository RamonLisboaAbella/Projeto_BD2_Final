"""Formulário de cadastro/edição da OS e da grade de serviços (mestre-detalhe)."""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime, time
from decimal import Decimal

from . import estilo, formato

SEM_TECNICO = "(sem técnico)"
STATUS_PADRAO = "(Aberta - padrão)"


class FormularioOS(tk.Toplevel):
    def __init__(self, raiz, backend, id_ordem=None, ao_salvar=None):
        super().__init__(raiz)
        self.backend = backend
        self.id_ordem = id_ordem
        self.ao_salvar = ao_salvar
        self.edicao = id_ordem is not None
        self.alterado = False
        self.abertura = None
        self.conclusao_original = None
        self.itens = []  # {id_servico, descricao, quantidade, valor_cobrado}

        self.title(f"Editar OS nº {id_ordem}" if self.edicao else "Nova Ordem de Serviço")
        self.configure(background=estilo.FUNDO)
        self.transient(raiz)
        self.protocol("WM_DELETE_WINDOW", self._cancelar)

        if not self._carregar_combos():
            self.destroy()
            return

        self._montar()
        if self.edicao and not self._carregar_ordem():
            return
        self._recarregar_itens()
        self.alterado = False
        self._ligar_rastreio()

        self.minsize(640, 560)
        estilo.centralizar(self, raiz)
        self.grab_set()
        self.cb_equipamento.focus_set()

    # ------------------------------------------------------------------ dados
    def _carregar_combos(self):
        try:
            self.equipamentos = self.backend.listar_equipamentos()
            self.tecnicos = self.backend.listar_tecnicos()
            self.status = self.backend.listar_status()
            self.servicos = self.backend.listar_servicos()
        except self.backend.ErroOrdemServico as erro:
            messagebox.showerror("Erro", str(erro))
            return False
        return True

    def _rotulo(self, pai, texto, linha, ancora="w"):
        ttk.Label(pai, text=texto, style="Cartao.TLabel").grid(
            row=linha, column=0, sticky=ancora, pady=4, padx=(0, 12))

    def _secao(self, pai, titulo, **opcoes_pack):
        """Título em negrito seguido de um bloco branco (cartão)."""
        ttk.Label(pai, text=titulo, font=estilo.FONTE_NEGRITO,
                  foreground=estilo.CABECALHO).pack(anchor="w", pady=(0, 4))
        cartao = ttk.Frame(pai, style="Cartao.TFrame", padding=14)
        cartao.pack(**opcoes_pack)
        return cartao

    def _montar(self):
        corpo = ttk.Frame(self, padding=16)
        corpo.pack(fill="both", expand=True)

        titulo = f"Ordem de serviço nº {self.id_ordem}" if self.edicao else "Nova ordem de serviço"
        ttk.Label(corpo, text=titulo, font=estilo.FONTE_TITULO,
                  foreground=estilo.CABECALHO).pack(anchor="w", pady=(0, 10))

        dados = self._secao(corpo, "Dados da OS", fill="x")

        self._rotulo(dados, "Equipamento *", 0)
        self.cb_equipamento = ttk.Combobox(dados, state="readonly", width=55,
                                           values=[e["descricao"] for e in self.equipamentos])
        self.cb_equipamento.grid(row=0, column=1, sticky="we", pady=4)
        self._mapa_equipamento = {e["descricao"]: e["id_equipamento"] for e in self.equipamentos}

        self._rotulo(dados, "Técnico", 1)
        self.cb_tecnico = ttk.Combobox(dados, state="readonly", width=55)
        self.cb_tecnico.grid(row=1, column=1, sticky="we", pady=4)
        self._mapa_tecnico = {SEM_TECNICO: None}
        for tecnico in self.tecnicos:
            self._mapa_tecnico[tecnico["nome"]] = tecnico["id_tecnico"]
        self._recarregar_tecnicos()

        self._rotulo(dados, "Status", 2)
        self.cb_status = ttk.Combobox(dados, state="readonly", width=55)
        self.cb_status.grid(row=2, column=1, sticky="we", pady=4)
        self._mapa_status = {}
        valores_status = []
        if not self.edicao:
            self._mapa_status[STATUS_PADRAO] = None
            valores_status.append(STATUS_PADRAO)
        for status in self.status:
            self._mapa_status[status["descricao"]] = status["id_status_os"]
            valores_status.append(status["descricao"])
        self.cb_status["values"] = valores_status
        self.cb_status.current(0)

        self._rotulo(dados, "Defeito relatado *", 3, ancora="nw")
        self.txt_defeito = tk.Text(dados, width=55, height=4, wrap="word")
        estilo.estilizar_texto(self.txt_defeito)
        self.txt_defeito.grid(row=3, column=1, sticky="we", pady=4)
        self.var_contador = tk.StringVar(value="0/300")
        ttk.Label(dados, textvariable=self.var_contador, style="CartaoDica.TLabel").grid(
            row=4, column=1, sticky="e")
        self.txt_defeito.bind("<KeyRelease>", self._ao_digitar_defeito)

        self._rotulo(dados, "Data de conclusão", 5)
        linha_data = ttk.Frame(dados, style="CartaoInterno.TFrame")
        linha_data.grid(row=5, column=1, sticky="w", pady=4)
        self.var_conclusao = tk.StringVar()
        self.ent_conclusao = ttk.Entry(linha_data, textvariable=self.var_conclusao, width=15)
        self.ent_conclusao.pack(side="left")
        dica = "dd/mm/aaaa (deixe vazio se ainda não concluiu)" if self.edicao \
            else "disponível apenas na edição"
        ttk.Label(linha_data, text=dica, style="CartaoDica.TLabel").pack(side="left", padx=8)
        if not self.edicao:
            self.ent_conclusao.configure(state="disabled")

        dados.columnconfigure(1, weight=1)

        ttk.Frame(corpo, height=12).pack()
        servicos = self._secao(corpo, "Serviços da OS", fill="both", expand=True)

        botoes = ttk.Frame(servicos, style="CartaoInterno.TFrame")
        botoes.pack(fill="x")
        ttk.Button(botoes, text="+  Adicionar", command=self._adicionar_item).pack(side="left")
        ttk.Button(botoes, text="Editar", command=self._editar_item).pack(side="left", padx=6)
        ttk.Button(botoes, text="Remover", style="Perigo.TButton",
                   command=self._remover_item).pack(side="left")

        quadro = ttk.Frame(servicos, style="Cartao.TFrame", padding=1)
        quadro.pack(fill="both", expand=True, pady=(8, 0))
        self.tabela_itens = ttk.Treeview(quadro, show="headings", height=6,
                                         columns=("servico", "quantidade", "valor", "subtotal"))
        for chave, titulo, largura, ancora in (
            ("servico", "Serviço", 300, "w"),
            ("quantidade", "Qtd", 50, "center"),
            ("valor", "Valor", 110, "e"),
            ("subtotal", "Subtotal", 120, "e"),
        ):
            self.tabela_itens.heading(chave, text=titulo)
            self.tabela_itens.column(chave, width=largura, anchor=ancora)
        estilo.zebrar(self.tabela_itens)
        self.tabela_itens.pack(fill="both", expand=True)
        self.tabela_itens.bind("<Double-1>", lambda evento: self._editar_item())
        self.tabela_itens.bind("<Delete>", lambda evento: self._remover_item())

        self.var_total = tk.StringVar()
        ttk.Label(servicos, textvariable=self.var_total, anchor="e",
                  style="CartaoTotal.TLabel").pack(fill="x", pady=(8, 0))

        rodape = ttk.Frame(corpo)
        rodape.pack(fill="x", pady=(12, 0))
        ttk.Label(rodape, text="* campos obrigatórios", style="Dica.TLabel").pack(side="left")
        ttk.Button(rodape, text="Salvar", style="Primario.TButton",
                   command=self._salvar).pack(side="right")
        ttk.Button(rodape, text="Cancelar", command=self._cancelar).pack(side="right", padx=6)

    def _recarregar_tecnicos(self, selecionar=SEM_TECNICO):
        self.cb_tecnico["values"] = list(self._mapa_tecnico.keys())
        self.cb_tecnico.set(selecionar if selecionar in self._mapa_tecnico else SEM_TECNICO)

    # --------------------------------------------------------------- edição
    def _carregar_ordem(self):
        try:
            ordem = self.backend.obter_ordem(self.id_ordem)
        except self.backend.ErroOrdemServico as erro:
            messagebox.showerror("Erro", str(erro))
            self.destroy()
            return False
        if ordem is None:
            messagebox.showerror("Erro", "Ordem de serviço não encontrada.")
            self.destroy()
            return False

        for descricao, id_eq in self._mapa_equipamento.items():
            if id_eq == ordem["id_equipamento"]:
                self.cb_equipamento.set(descricao)
                break

        # se o tecnico atual estiver inativo, ele nao vem em listar_tecnicos();
        # incluimos no combo para nao perder/trocar o tecnico sem querer
        id_tecnico = ordem["id_tecnico"]
        if id_tecnico is None:
            self.cb_tecnico.set(SEM_TECNICO)
        elif id_tecnico in self._mapa_tecnico.values():
            for nome, tid in self._mapa_tecnico.items():
                if tid == id_tecnico:
                    self.cb_tecnico.set(nome)
                    break
        else:
            rotulo = f"{ordem['tecnico']} (inativo)"
            self._mapa_tecnico[rotulo] = id_tecnico
            self._recarregar_tecnicos(selecionar=rotulo)

        for descricao, sid in self._mapa_status.items():
            if sid == ordem["id_status_os"]:
                self.cb_status.set(descricao)
                break

        self.txt_defeito.insert("1.0", ordem["defeito_relatado"])
        self._atualizar_contador()
        self.abertura = ordem["dt_abertura"]
        self.conclusao_original = ordem["dt_conclusao"]
        self.var_conclusao.set(formato.formatar_data(ordem["dt_conclusao"]))

        for item in ordem["itens"]:
            self.itens.append({
                "id_servico": item["id_servico"],
                "descricao": item["descricao"],
                "quantidade": item["quantidade"],
                "valor_cobrado": Decimal(str(item["valor_cobrado"])),
            })
        return True

    # ------------------------------------------------------------- defeito
    def _ao_digitar_defeito(self, evento=None):
        self._atualizar_contador()
        self._marcar_alterado()

    def _atualizar_contador(self):
        texto = self.txt_defeito.get("1.0", "end-1c")
        if len(texto) > 300:
            texto = texto[:300]
            self.txt_defeito.delete("1.0", "end")
            self.txt_defeito.insert("1.0", texto)
        self.var_contador.set(f"{len(texto)}/300")

    # --------------------------------------------------------------- itens
    def _servicos_disponiveis(self, id_atual=None):
        usados = {i["id_servico"] for i in self.itens if i["id_servico"] != id_atual}
        return [s for s in self.servicos if s["id_servico"] not in usados]

    def _adicionar_item(self):
        disponiveis = self._servicos_disponiveis()
        if not disponiveis:
            messagebox.showinfo("Atenção", "Todos os serviços já foram adicionados.")
            return
        dialogo = DialogoItem(self, disponiveis)
        self.wait_window(dialogo)
        if dialogo.resultado is not None:
            self.itens.append(dialogo.resultado)
            self._recarregar_itens()
            self._marcar_alterado()

    def _editar_item(self):
        selecao = self.tabela_itens.selection()
        if not selecao:
            messagebox.showinfo("Atenção", "Selecione um serviço para editar.")
            return
        indice = int(selecao[0])
        item = self.itens[indice]
        dialogo = DialogoItem(self, self._servicos_disponiveis(id_atual=item["id_servico"]), item)
        self.wait_window(dialogo)
        if dialogo.resultado is not None:
            self.itens[indice] = dialogo.resultado
            self._recarregar_itens()
            self._marcar_alterado()

    def _remover_item(self):
        selecao = self.tabela_itens.selection()
        if not selecao:
            messagebox.showinfo("Atenção", "Selecione um serviço para remover.")
            return
        del self.itens[int(selecao[0])]
        self._recarregar_itens()
        self._marcar_alterado()

    def _recarregar_itens(self):
        self.tabela_itens.delete(*self.tabela_itens.get_children())
        for indice, item in enumerate(self.itens):
            subtotal = item["quantidade"] * item["valor_cobrado"]
            tag = "par" if indice % 2 == 0 else "impar"
            self.tabela_itens.insert("", "end", iid=str(indice), tags=(tag,), values=(
                item["descricao"],
                item["quantidade"],
                formato.formatar_valor(item["valor_cobrado"]),
                formato.formatar_valor(subtotal),
            ))
        total = sum((i["quantidade"] * i["valor_cobrado"] for i in self.itens), Decimal("0.00"))
        self.var_total.set(f"Total dos serviços: {formato.formatar_valor(total)}")

    # ------------------------------------------------------- alterações
    def _ligar_rastreio(self):
        self.cb_equipamento.bind("<<ComboboxSelected>>", self._marcar_alterado)
        self.cb_tecnico.bind("<<ComboboxSelected>>", self._marcar_alterado)
        self.cb_status.bind("<<ComboboxSelected>>", self._marcar_alterado)
        self.var_conclusao.trace_add("write", lambda *args: self._marcar_alterado())

    def _marcar_alterado(self, *args):
        self.alterado = True

    # ------------------------------------------------------------- salvar
    def _data_hora_conclusao(self, dia):
        """A tela só pede o dia; aqui escolhemos a hora gravada no banco.

        Sem isso o dia viraria meia-noite e uma OS concluída no mesmo dia da
        abertura ficaria com conclusão antes da abertura (o CHECK recusa).
        """
        if dia is None:
            return None
        original = self.conclusao_original
        if isinstance(original, datetime) and original.date() == dia:
            return original  # data não mudou: mantém a hora já gravada
        if dia == date.today():
            # o relógio do servidor pode estar um pouco à frente do desta máquina
            return max(datetime.now(), self.abertura or datetime.min)
        return datetime.combine(dia, time(23, 59))

    def _salvar(self):
        equipamento = self._mapa_equipamento.get(self.cb_equipamento.get())
        tecnico = self._mapa_tecnico.get(self.cb_tecnico.get())
        status = self._mapa_status.get(self.cb_status.get())
        defeito = self.txt_defeito.get("1.0", "end-1c").strip()
        itens = [{"id_servico": i["id_servico"], "quantidade": i["quantidade"],
                  "valor_cobrado": i["valor_cobrado"]} for i in self.itens]

        try:
            if self.edicao:
                try:
                    conclusao = self._data_hora_conclusao(
                        formato.converter_data(self.var_conclusao.get()))
                except ValueError as erro:
                    messagebox.showerror("Erro", str(erro))
                    return
                self.backend.atualizar_ordem(self.id_ordem, equipamento, tecnico, status,
                                             defeito, conclusao, itens)
                salvo = self.id_ordem
            else:
                salvo = self.backend.inserir_ordem(equipamento, tecnico, status, defeito, itens)
        except self.backend.ErroOrdemServico as erro:
            messagebox.showerror("Erro", str(erro))
            return

        self.alterado = False
        if self.ao_salvar:
            self.ao_salvar(salvo)
        self.destroy()

    def _cancelar(self):
        if self.alterado and not messagebox.askyesno(
                "Alterações não salvas", "Há alterações não salvas. Deseja descartá-las?",
                icon="warning"):
            return
        self.destroy()


class DialogoItem(tk.Toplevel):
    """Janela auxiliar para adicionar/editar um serviço da OS."""

    def __init__(self, pai, servicos, item=None):
        super().__init__(pai)
        self.resultado = None
        self._mapa = {s["descricao"]: s for s in servicos}

        self.title("Editar serviço" if item else "Adicionar serviço")
        self.configure(background=estilo.FUNDO)
        self.resizable(False, False)
        self.transient(pai)

        corpo = ttk.Frame(self, padding=16)
        corpo.pack(fill="both", expand=True)

        cartao = ttk.Frame(corpo, style="Cartao.TFrame", padding=14)
        cartao.pack(fill="both", expand=True)

        def rotulo(texto, linha):
            ttk.Label(cartao, text=texto, style="Cartao.TLabel").grid(
                row=linha, column=0, sticky="w", pady=4, padx=(0, 12))

        rotulo("Serviço", 0)
        self.cb_servico = ttk.Combobox(cartao, state="readonly", width=40,
                                       values=[s["descricao"] for s in servicos])
        self.cb_servico.grid(row=0, column=1, sticky="we", pady=4)
        self.cb_servico.bind("<<ComboboxSelected>>", self._preencher_valor)

        rotulo("Quantidade", 1)
        self.sp_quantidade = ttk.Spinbox(cartao, from_=1, to=255, width=8)
        self.sp_quantidade.grid(row=1, column=1, sticky="w", pady=4)
        self.sp_quantidade.set(1)

        rotulo("Valor cobrado (R$)", 2)
        self.var_valor = tk.StringVar()
        ttk.Entry(cartao, textvariable=self.var_valor, width=15).grid(
            row=2, column=1, sticky="w", pady=4)

        rodape = ttk.Frame(corpo)
        rodape.pack(fill="x", pady=(12, 0))
        ttk.Button(rodape, text="OK", style="Primario.TButton",
                   command=self._confirmar).pack(side="right")
        ttk.Button(rodape, text="Cancelar", command=self.destroy).pack(side="right", padx=6)

        self.bind("<Return>", lambda evento: self._confirmar())
        self.bind("<Escape>", lambda evento: self.destroy())

        if item is not None:
            self.cb_servico.set(item["descricao"])
            self.sp_quantidade.set(item["quantidade"])
            self.var_valor.set(formato.formatar_valor(item["valor_cobrado"]).replace("R$ ", ""))

        estilo.centralizar(self, pai)
        self.grab_set()
        self.cb_servico.focus_set()

    def _preencher_valor(self, evento=None):
        servico = self._mapa.get(self.cb_servico.get())
        if servico is not None:
            self.var_valor.set(formato.formatar_valor(servico["valor_base"]).replace("R$ ", ""))

    def _confirmar(self):
        servico = self._mapa.get(self.cb_servico.get())
        if servico is None:
            messagebox.showerror("Erro", "Selecione um serviço.", parent=self)
            return
        try:
            quantidade = int(self.sp_quantidade.get())
        except ValueError:
            messagebox.showerror("Erro", "A quantidade deve ser um número inteiro.", parent=self)
            return
        if not 1 <= quantidade <= 255:
            messagebox.showerror("Erro", "A quantidade deve estar entre 1 e 255.", parent=self)
            return
        try:
            valor = formato.converter_valor(self.var_valor.get())
        except ValueError as erro:
            messagebox.showerror("Erro", str(erro), parent=self)
            return
        if valor < 0:
            messagebox.showerror("Erro", "O valor cobrado não pode ser negativo.", parent=self)
            return

        self.resultado = {
            "id_servico": servico["id_servico"],
            "descricao": servico["descricao"],
            "quantidade": quantidade,
            "valor_cobrado": valor,
        }
        self.destroy()
