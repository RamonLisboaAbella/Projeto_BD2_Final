"""Formulário de cadastro/edição da OS e da grade de serviços (mestre-detalhe)."""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from . import estilo, formato
from .estilo import px
from .combo_busca import ComboBusca

SEM_TECNICO = "(sem técnico)"
STATUS_PADRAO = "(Aberta - padrão)"
STATUS_CONCLUIDA = 3  # ordem_servico.status


class FormularioOS(tk.Toplevel):
    def __init__(self, raiz, backend, id_ordem=None, ao_salvar=None, garantias=None):
        super().__init__(raiz)
        self.backend = backend
        self.garantias = garantias  # acesso à tabela garantia (opcional)
        self.id_ordem = id_ordem
        self.ao_salvar = ao_salvar
        self.edicao = id_ordem is not None
        self.alterado = False
        self.abertura = None
        self.conclusao_original = None
        self.garantia_original = None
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
        self._atualizar_aviso()
        self._atualizar_estado_garantia()
        self.alterado = False
        self._ligar_rastreio()

        self.minsize(px(640), px(560))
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
            row=linha, column=0, sticky=ancora, pady=px(4), padx=px((0, 12)))

    def _secao(self, pai, titulo, **opcoes_pack):
        """Título em negrito seguido de um bloco branco (cartão)."""
        ttk.Label(pai, text=titulo, font=estilo.FONTE_NEGRITO,
                  foreground=estilo.CABECALHO).pack(anchor="w", pady=px((0, 4)))
        cartao = ttk.Frame(pai, style="Cartao.TFrame", padding=px(14))
        cartao.pack(**opcoes_pack)
        return cartao

    def _montar(self):
        corpo = ttk.Frame(self, padding=px(16))
        corpo.pack(fill="both", expand=True)

        titulo = f"Ordem de serviço nº {self.id_ordem}" if self.edicao else "Nova ordem de serviço"
        ttk.Label(corpo, text=titulo, font=estilo.FONTE_TITULO,
                  foreground=estilo.CABECALHO).pack(anchor="w", pady=px((0, 6)))

        dados = self._secao(corpo, "Dados da OS", fill="x")

        self._rotulo(dados, "Equipamento *", 0)
        # dá para digitar parte do nome do cliente ou do equipamento para filtrar
        self.cb_equipamento = ComboBusca(dados, [e["descricao"] for e in self.equipamentos], width=55)
        self.cb_equipamento.grid(row=0, column=1, sticky="we", pady=px(4))
        self._mapa_equipamento = {e["descricao"]: e["id_equipamento"] for e in self.equipamentos}

        # aviso de garantia (só aparece quando o equipamento está na garantia de outra OS)
        self.var_aviso = tk.StringVar()
        self.lbl_aviso = ttk.Label(dados, textvariable=self.var_aviso, style="Alerta.TLabel",
                                   wraplength=px(520))
        self.lbl_aviso.grid(row=1, column=1, sticky="we", pady=px((0, 4)))
        self.lbl_aviso.grid_remove()

        self._rotulo(dados, "Técnico", 2)
        self.cb_tecnico = ComboBusca(dados, width=55)
        self.cb_tecnico.grid(row=2, column=1, sticky="we", pady=px(4))
        self._mapa_tecnico = {SEM_TECNICO: None}
        for tecnico in self.tecnicos:
            self._mapa_tecnico[tecnico["nome"]] = tecnico["id_tecnico"]
        self._recarregar_tecnicos()

        self._rotulo(dados, "Status", 3)
        self.cb_status = ttk.Combobox(dados, state="readonly", width=55)
        self.cb_status.grid(row=3, column=1, sticky="we", pady=px(4))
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

        self._rotulo(dados, "Defeito relatado *", 4, ancora="nw")
        self.txt_defeito = tk.Text(dados, width=55, height=3, wrap="word")
        estilo.estilizar_texto(self.txt_defeito)
        self.txt_defeito.grid(row=4, column=1, sticky="we", pady=px(4))
        self.var_contador = tk.StringVar(value="0/300")
        ttk.Label(dados, textvariable=self.var_contador, style="CartaoDica.TLabel").grid(
            row=5, column=1, sticky="e")
        self.txt_defeito.bind("<KeyRelease>", self._ao_digitar_defeito)

        self._rotulo(dados, "Data de conclusão", 6)
        linha_data = ttk.Frame(dados, style="CartaoInterno.TFrame")
        linha_data.grid(row=6, column=1, sticky="w", pady=px(4))
        self.var_conclusao = tk.StringVar()
        self.ent_conclusao = ttk.Entry(linha_data, textvariable=self.var_conclusao, width=15)
        self.ent_conclusao.pack(side="left")
        dica = "dd/mm/aaaa (preenchida ao escolher Concluída)" if self.edicao \
            else "disponível apenas na edição"
        ttk.Label(linha_data, text=dica, style="CartaoDica.TLabel").pack(side="left", padx=px(8))
        if not self.edicao:
            self.ent_conclusao.configure(state="disabled")

        # garantia da própria OS (só na edição, liberada quando a OS está concluída)
        self.var_tem_garantia = tk.BooleanVar(value=False)
        self.var_prazo = tk.StringVar(value="90")
        self.var_cobertura = tk.StringVar()
        self.var_dica_garantia = tk.StringVar()
        if self.edicao and self.garantias is not None:
            self._rotulo(dados, "Garantia", 7)
            linha_garantia = ttk.Frame(dados, style="CartaoInterno.TFrame")
            linha_garantia.grid(row=7, column=1, sticky="we", pady=px(4))
            self.chk_garantia = ttk.Checkbutton(linha_garantia, text="Registrar garantia",
                                                variable=self.var_tem_garantia,
                                                style="Cartao.TCheckbutton",
                                                command=self._atualizar_estado_garantia)
            self.chk_garantia.pack(side="left")
            ttk.Label(linha_garantia, text="Prazo", style="Cartao.TLabel").pack(side="left", padx=px((12, 4)))
            self.sp_prazo = ttk.Spinbox(linha_garantia, from_=1, to=365, width=5,
                                        textvariable=self.var_prazo,
                                        command=self._atualizar_estado_garantia)
            self.sp_prazo.pack(side="left")
            ttk.Label(linha_garantia, text="dias   Cobertura", style="Cartao.TLabel").pack(
                side="left", padx=px((4, 4)))
            self.ent_cobertura = ttk.Entry(linha_garantia, textvariable=self.var_cobertura)
            self.ent_cobertura.pack(side="left", fill="x", expand=True)
            ttk.Label(dados, textvariable=self.var_dica_garantia, style="CartaoDica.TLabel").grid(
                row=8, column=1, sticky="w")

        dados.columnconfigure(1, weight=1)

        ttk.Frame(corpo, height=px(8)).pack()
        servicos = self._secao(corpo, "Serviços da OS", fill="both", expand=True)

        botoes = ttk.Frame(servicos, style="CartaoInterno.TFrame")
        botoes.pack(fill="x")
        ttk.Button(botoes, text="+  Adicionar", command=self._adicionar_item).pack(side="left")
        ttk.Button(botoes, text="Editar", command=self._editar_item).pack(side="left", padx=px(6))
        ttk.Button(botoes, text="Remover", style="Perigo.TButton",
                   command=self._remover_item).pack(side="left")

        quadro = ttk.Frame(servicos, style="Cartao.TFrame", padding=1)
        quadro.pack(fill="both", expand=True, pady=px((8, 0)))
        # na edição a grade fica menor para caber o aviso e a linha de garantia
        self.tabela_itens = ttk.Treeview(quadro, show="headings", height=3 if self.edicao else 4,
                                         columns=("servico", "quantidade", "valor", "subtotal"))
        for chave, titulo, largura, ancora in (
            ("servico", "Serviço", 300, "w"),
            ("quantidade", "Qtd", 50, "center"),
            ("valor", "Valor", 110, "e"),
            ("subtotal", "Subtotal", 120, "e"),
        ):
            self.tabela_itens.heading(chave, text=titulo)
            self.tabela_itens.column(chave, width=px(largura), anchor=ancora)
        estilo.zebrar(self.tabela_itens)
        self.tabela_itens.pack(fill="both", expand=True)
        self.tabela_itens.bind("<Double-1>", lambda evento: self._editar_item())
        self.tabela_itens.bind("<Delete>", lambda evento: self._remover_item())

        self.var_total = tk.StringVar()
        ttk.Label(servicos, textvariable=self.var_total, anchor="e",
                  style="CartaoTotal.TLabel").pack(fill="x", pady=px((8, 0)))

        rodape = ttk.Frame(corpo)
        rodape.pack(fill="x", pady=px((12, 0)))
        ttk.Label(rodape, text="* campos obrigatórios", style="Dica.TLabel").pack(side="left")
        ttk.Button(rodape, text="Salvar", style="Primario.TButton",
                   command=self._salvar).pack(side="right")
        ttk.Button(rodape, text="Cancelar", command=self._cancelar).pack(side="right", padx=px(6))

    def _recarregar_tecnicos(self, selecionar=SEM_TECNICO):
        self.cb_tecnico.definir_valores(list(self._mapa_tecnico.keys()))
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

        if self.garantias is not None:
            try:
                self.garantia_original = self.garantias.obter_garantia(self.id_ordem)
            except self.backend.ErroOrdemServico as erro:
                messagebox.showerror("Erro", f"Não foi possível carregar a garantia:\n{erro}")
            if self.garantia_original:
                self.var_tem_garantia.set(True)
                self.var_prazo.set(str(self.garantia_original["prazo_dias"]))
                self.var_cobertura.set(self.garantia_original["cobertura"] or "")
        return True

    # ------------------------------------------------------------ garantia
    def _atualizar_aviso(self, *args):
        """Mostra o aviso quando o equipamento está na garantia de outra OS (retorno)."""
        id_equipamento = self._mapa_equipamento.get(self.cb_equipamento.get())
        ativa = None
        if self.garantias is not None and id_equipamento:
            try:
                # na edição, vale a data em que a OS foi aberta; na OS nova, agora
                ativa = self.garantias.garantia_ativa(id_equipamento, self.abertura,
                                                      ignorar_os=self.id_ordem)
            except self.backend.ErroOrdemServico:
                ativa = None
        if not ativa:
            self.lbl_aviso.grid_remove()
            return
        fim = formato.formatar_data(ativa["dt_fim"])
        if self.edicao:
            texto = (f"⚠  Esta OS é um retorno de garantia da OS nº {ativa['id_ordem_servico']} "
                     f"(garantia até {fim}).")
        else:
            texto = (f"⚠  Equipamento na garantia da OS nº {ativa['id_ordem_servico']} até {fim}: "
                     f"esta OS será um retorno de garantia.")
        if ativa.get("cobertura"):
            texto += f" Cobertura: {ativa['cobertura']}."
        self.var_aviso.set(texto)
        self.lbl_aviso.grid()

    def _os_concluida(self):
        return (self._mapa_status.get(self.cb_status.get()) == STATUS_CONCLUIDA
                and self.var_conclusao.get().strip() != "")

    def _atualizar_estado_garantia(self, *args):
        """Libera a linha de garantia só quando a OS está concluída e com data de conclusão."""
        if not (self.edicao and self.garantias is not None):
            return
        concluida = self._os_concluida()
        self.chk_garantia.configure(state="normal" if concluida else "disabled")
        ligado = concluida and self.var_tem_garantia.get()
        for campo in (self.sp_prazo, self.ent_cobertura):
            campo.configure(state="normal" if ligado else "disabled")

        if not concluida:
            self.var_dica_garantia.set("Disponível quando a OS estiver Concluída e com data de conclusão.")
        elif not ligado:
            self.var_dica_garantia.set("Marque para registrar a garantia desta OS.")
        else:
            try:
                fim = formato.converter_data(self.var_conclusao.get()) + timedelta(days=int(self.var_prazo.get()))
                self.var_dica_garantia.set(f"Começa na data de conclusão e vale até {formato.formatar_data(fim)}.")
            except (ValueError, TypeError):
                self.var_dica_garantia.set("Começa na data de conclusão.")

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
        self.cb_equipamento.bind("<<ComboboxSelected>>",
                                 lambda evento: (self._marcar_alterado(), self._atualizar_aviso()))
        self.cb_tecnico.bind("<<ComboboxSelected>>", self._marcar_alterado)
        # digitar nos campos com busca também conta como alteração
        self.cb_equipamento.bind("<KeyRelease>",
                                 lambda evento: (self._marcar_alterado(), self._atualizar_aviso()), add="+")
        self.cb_tecnico.bind("<KeyRelease>", self._marcar_alterado, add="+")
        self.cb_status.bind("<<ComboboxSelected>>", self._ao_mudar_status)
        self.var_conclusao.trace_add(
            "write", lambda *args: (self._marcar_alterado(), self._atualizar_estado_garantia()))
        for variavel in (self.var_tem_garantia, self.var_prazo, self.var_cobertura):
            variavel.trace_add("write", lambda *args: self._marcar_alterado())
        self.var_prazo.trace_add("write", lambda *args: self._atualizar_estado_garantia())

    def _ao_mudar_status(self, evento=None):
        """Na edição, a data de conclusão acompanha o status (mesma regra do backend):
        Concluída preenche a data (a original ou a de hoje); outro status limpa a data."""
        if self.edicao:
            concluida = self._mapa_status.get(self.cb_status.get()) == STATUS_CONCLUIDA
            if concluida and not self.var_conclusao.get().strip():
                self.var_conclusao.set(formato.formatar_data(self.conclusao_original or date.today()))
            elif not concluida and self.var_conclusao.get().strip():
                self.var_conclusao.set("")
        self._marcar_alterado()
        self._atualizar_estado_garantia()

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

    def _validar_garantia(self):
        """Confere prazo e cobertura antes de gravar a OS (mensagens na tela)."""
        if not (self.garantias is not None and self._os_concluida() and self.var_tem_garantia.get()):
            return True
        try:
            prazo = int(self.var_prazo.get())
        except ValueError:
            prazo = 0
        if not 1 <= prazo <= 365:
            messagebox.showerror("Erro", "O prazo da garantia deve estar entre 1 e 365 dias.", parent=self)
            return False
        if len(self.var_cobertura.get().strip()) > 200:
            messagebox.showerror("Erro", "A cobertura da garantia deve ter no máximo 200 caracteres.", parent=self)
            return False
        return True

    def _salvar_garantia(self):
        """Grava ou remove a garantia depois que a OS foi salva. Só mexe se a OS está concluída."""
        if self.garantias is None or not self._os_concluida():
            return True
        try:
            if self.var_tem_garantia.get():
                self.garantias.salvar_garantia(self.id_ordem, int(self.var_prazo.get()),
                                               self.var_cobertura.get())
            elif self.garantia_original:
                self.garantias.remover_garantia(self.id_ordem)
        except self.backend.ErroOrdemServico as erro:
            if self.ao_salvar:
                self.ao_salvar(self.id_ordem)
            messagebox.showerror("Erro", f"A OS foi salva, mas a garantia não:\n{erro}", parent=self)
            return False
        return True

    def _salvar(self):
        # campos com busca: o texto digitado precisa ser uma das opções da lista
        if self.cb_equipamento.get() and not self.cb_equipamento.valido():
            messagebox.showerror("Erro", "Equipamento não encontrado. Digite parte do nome e escolha "
                                 "uma opção da lista.", parent=self)
            return
        if not self.cb_tecnico.get().strip():
            self.cb_tecnico.set(SEM_TECNICO)
        if not self.cb_tecnico.valido():
            messagebox.showerror("Erro", "Técnico não encontrado. Digite parte do nome e escolha "
                                 "uma opção da lista.", parent=self)
            return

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
                if not self._validar_garantia():
                    return
                self.backend.atualizar_ordem(self.id_ordem, equipamento, tecnico, status,
                                             defeito, conclusao, itens)
                salvo = self.id_ordem
                self.conclusao_original = conclusao
            else:
                salvo = self.backend.inserir_ordem(equipamento, tecnico, status, defeito, itens)
        except self.backend.ErroOrdemServico as erro:
            messagebox.showerror("Erro", str(erro))
            return

        if self.edicao and not self._salvar_garantia():
            return  # a OS foi salva; o formulário continua aberto para corrigir a garantia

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

        corpo = ttk.Frame(self, padding=px(16))
        corpo.pack(fill="both", expand=True)

        cartao = ttk.Frame(corpo, style="Cartao.TFrame", padding=px(14))
        cartao.pack(fill="both", expand=True)

        def rotulo(texto, linha):
            ttk.Label(cartao, text=texto, style="Cartao.TLabel").grid(
                row=linha, column=0, sticky="w", pady=px(4), padx=px((0, 12)))

        rotulo("Serviço", 0)
        self.cb_servico = ComboBusca(cartao, [s["descricao"] for s in servicos], width=40)
        self.cb_servico.grid(row=0, column=1, sticky="we", pady=px(4))
        self.cb_servico.bind("<<ComboboxSelected>>", self._preencher_valor)

        rotulo("Quantidade", 1)
        self.sp_quantidade = ttk.Spinbox(cartao, from_=1, to=255, width=8)
        self.sp_quantidade.grid(row=1, column=1, sticky="w", pady=px(4))
        self.sp_quantidade.set(1)

        rotulo("Valor cobrado (R$)", 2)
        self.var_valor = tk.StringVar()
        ttk.Entry(cartao, textvariable=self.var_valor, width=15).grid(
            row=2, column=1, sticky="w", pady=px(4))

        rodape = ttk.Frame(corpo)
        rodape.pack(fill="x", pady=px((12, 0)))
        ttk.Button(rodape, text="OK", style="Primario.TButton",
                   command=self._confirmar).pack(side="right")
        ttk.Button(rodape, text="Cancelar", command=self.destroy).pack(side="right", padx=px(6))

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
