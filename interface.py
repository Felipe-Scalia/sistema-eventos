import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import math

from datetime import datetime
from uuid import uuid4

from sala import Sala
from cliente import Cliente
from evento import EventoShow, FilmeCinema, EventoEsportivo
from ingresso import IngressoInteira, IngressoMeia, IngressoVip
from venda import Venda


class Interface:
    def __init__(self, janela, banco):
        self.janela = janela
        self.banco = banco

        self.eventos = []
        self.clientes = []
        self.carrinho = []
        self.evento_atual = None
        self.assento_selecionado = None
        self.botoes_assentos = {}

        self.cor_fundo = "#F1F5F9"
        self.cor_menu = "#0F172A"
        self.cor_primaria = "#2563EB"
        self.cor_texto = "#1E293B"
        self.cor_verde = "#16A34A"
        self.cor_vermelha = "#DC2626"

        self.janela.title("EventHub - Sistema de Eventos")
        self.janela.geometry("1280x800")
        self.janela.minsize(1000, 650)
        self.janela.state("zoomed")
        self.janela.configure(bg=self.cor_fundo)

        self.configurar_estilos()
        self.criar_layout()
        self.tela_inicio()

        self.janela.protocol(
            "WM_DELETE_WINDOW",
            self.encerrar
        )

    def configurar_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")

        estilo.configure(
            "Treeview",
            background="white",
            foreground=self.cor_texto,
            fieldbackground="white",
            rowheight=32,
            font=("Segoe UI", 10)
        )

        estilo.configure(
            "Treeview.Heading",
            background="#E2E8F0",
            foreground=self.cor_texto,
            font=("Segoe UI", 10, "bold"),
            padding=8
        )

        estilo.map(
            "Treeview",
            background=[("selected", self.cor_primaria)],
            foreground=[("selected", "white")]
        )

        estilo.configure(
            "TEntry",
            padding=7,
            font=("Segoe UI", 11)
        )

        estilo.configure(
            "TCombobox",
            padding=7,
            font=("Segoe UI", 11)
        )

    def criar_layout(self):
        self.menu = tk.Frame(
            self.janela,
            bg=self.cor_menu,
            width=220
        )

        self.menu.pack(side="left", fill="y")
        self.menu.pack_propagate(False)

        tk.Label(
            self.menu,
            text="EventHub",
            font=("Segoe UI", 25, "bold"),
            bg=self.cor_menu,
            fg="white"
        ).pack(pady=(35, 5))

        tk.Label(
            self.menu,
            text="Gestão de eventos",
            font=("Segoe UI", 10),
            bg=self.cor_menu,
            fg="#94A3B8"
        ).pack(pady=(0, 40))

        opcoes = [
            ("Visão geral", self.tela_inicio),
            ("Eventos", self.tela_eventos),
            ("Clientes", self.tela_clientes),
            ("Nova venda", self.tela_venda),
            ("Histórico de vendas", self.tela_historico)
        ]

        for texto, comando in opcoes:
            self.botao_menu(texto, comando)

        tk.Button(
            self.menu,
            text="Sair do sistema",
            command=self.encerrar,
            bg=self.cor_menu,
            fg="#F87171",
            activebackground="#334155",
            activeforeground="white",
            font=("Segoe UI", 11),
            relief="flat",
            cursor="hand2"
        ).pack(side="bottom", fill="x", pady=20)

        self.conteudo = tk.Frame(
            self.janela,
            bg=self.cor_fundo
        )

        self.conteudo.pack(
            side="right",
            fill="both",
            expand=True
        )

    def botao_menu(self, texto, comando):
        botao = tk.Button(
            self.menu,
            text=texto,
            command=comando,
            bg=self.cor_menu,
            fg="#E2E8F0",
            activebackground="#334155",
            activeforeground="white",
            font=("Segoe UI", 11),
            anchor="w",
            padx=25,
            pady=14,
            relief="flat",
            cursor="hand2"
        )

        botao.pack(fill="x")

        botao.bind(
            "<Enter>",
            lambda e: botao.configure(bg="#1E293B")
        )

        botao.bind(
            "<Leave>",
            lambda e: botao.configure(bg=self.cor_menu)
        )

    def limpar_tela(self):
        for widget in self.conteudo.winfo_children():
            widget.destroy()

    def titulo(self, titulo, descricao):
        tk.Label(
            self.conteudo,
            text=titulo,
            font=("Segoe UI", 25, "bold"),
            bg=self.cor_fundo,
            fg=self.cor_texto
        ).pack(anchor="w", padx=30, pady=(25, 5))

        tk.Label(
            self.conteudo,
            text=descricao,
            font=("Segoe UI", 11),
            bg=self.cor_fundo,
            fg="#64748B"
        ).pack(anchor="w", padx=30, pady=(0, 20))

    def painel(self, pai):
        return tk.Frame(
            pai,
            bg="white",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )

    def botao(self, pai, texto, comando, cor=None):
        return tk.Button(
            pai,
            text=texto,
            command=comando,
            bg=cor or self.cor_primaria,
            fg="white",
            activebackground=cor or "#1D4ED8",
            activeforeground="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=15,
            pady=9,
            cursor="hand2"
        )

    def campo(self, pai, texto, linha, coluna=0):
        tk.Label(
            pai,
            text=texto,
            bg="white",
            fg=self.cor_texto,
            font=("Segoe UI", 10, "bold")
        ).grid(
            row=linha,
            column=coluna,
            sticky="w",
            padx=10,
            pady=(8, 3)
        )

        entrada = ttk.Entry(pai)

        entrada.grid(
            row=linha + 1,
            column=coluna,
            sticky="ew",
            padx=10,
            pady=(0, 5)
        )

        return entrada

    def moeda(self, valor):
        texto = f"{valor:,.2f}"
        texto = texto.replace(",", "X")
        texto = texto.replace(".", ",")
        texto = texto.replace("X", ".")

        return f"R$ {texto}"

    def criar_tabela(self, pai, colunas, titulos, larguras):
        frame = tk.Frame(pai, bg="white")
        frame.pack(fill="both", expand=True)

        tabela = ttk.Treeview(
            frame,
            columns=colunas,
            show="headings",
            selectmode="browse"
        )

        barra = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=tabela.yview
        )

        tabela.configure(yscrollcommand=barra.set)

        for coluna, titulo, largura in zip(
            colunas,
            titulos,
            larguras
        ):
            tabela.heading(coluna, text=titulo)
            tabela.column(
                coluna,
                width=largura,
                minwidth=60,
                anchor="center"
            )

        barra.pack(side="right", fill="y")
        tabela.pack(side="left", fill="both", expand=True)

        return tabela

    # ==========================================
    # DASHBOARD
    # ==========================================

    def tela_inicio(self):
        self.limpar_tela()

        self.titulo(
            "Visão geral",
            "Acompanhe os principais indicadores do sistema."
        )

        dados = self.banco.obter_estatisticas()

        cards = tk.Frame(
            self.conteudo,
            bg=self.cor_fundo
        )

        cards.pack(fill="x", padx=25)

        indicadores = [
            ("Eventos cadastrados", dados["eventos"], "#2563EB"),
            ("Clientes cadastrados", dados["clientes"], "#7C3AED"),
            ("Vendas realizadas", dados["vendas"], "#16A34A"),
            ("Ingressos vendidos", dados["ingressos"], "#EA580C")
        ]

        for coluna, indicador in enumerate(indicadores):
            nome, valor, cor = indicador

            cards.columnconfigure(coluna, weight=1)

            card = self.painel(cards)

            card.grid(
                row=0,
                column=coluna,
                sticky="nsew",
                padx=5,
                pady=5
            )

            tk.Frame(
                card,
                bg=cor,
                height=5
            ).pack(fill="x")

            tk.Label(
                card,
                text=nome,
                bg="white",
                fg="#64748B",
                font=("Segoe UI", 10)
            ).pack(anchor="w", padx=15, pady=(15, 5))

            tk.Label(
                card,
                text=str(valor),
                bg="white",
                fg=cor,
                font=("Segoe UI", 28, "bold")
            ).pack(anchor="w", padx=15, pady=(0, 15))

        faturamento = self.painel(self.conteudo)

        faturamento.pack(
            fill="x",
            padx=30,
            pady=15
        )

        tk.Label(
            faturamento,
            text="Faturamento total",
            bg="white",
            fg="#64748B",
            font=("Segoe UI", 12)
        ).pack(anchor="w", padx=20, pady=(15, 5))

        tk.Label(
            faturamento,
            text=self.moeda(dados["faturamento"]),
            bg="white",
            fg=self.cor_verde,
            font=("Segoe UI", 30, "bold")
        ).pack(anchor="w", padx=20, pady=(0, 15))

        painel = self.painel(self.conteudo)

        painel.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 25)
        )

        tk.Label(
            painel,
            text="Vendas recentes",
            bg="white",
            fg=self.cor_texto,
            font=("Segoe UI", 15, "bold")
        ).pack(anchor="w", padx=15, pady=15)

        tabela = self.criar_tabela(
            painel,
            ("cliente", "data", "total", "status"),
            ("Cliente", "Data", "Total", "Status"),
            (180, 180, 120, 100)
        )

        for venda in self.banco.listar_vendas()[:10]:
            tabela.insert(
                "",
                "end",
                values=(
                    venda["cliente"],
                    venda["data_venda"],
                    self.moeda(venda["total"]),
                    venda["status"].capitalize()
                )
            )

    # ==========================================
    # EVENTOS
    # ==========================================

    def tela_eventos(self):
        self.limpar_tela()

        self.titulo(
            "Eventos",
            "Cadastre e consulte os eventos disponíveis."
        )

        painel = self.painel(self.conteudo)

        painel.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 25)
        )

        barra = tk.Frame(painel, bg="white")
        barra.pack(fill="x", padx=15, pady=15)

        self.botao(
            barra,
            "+ Novo evento",
            self.formulario_evento
        ).pack(side="left")

        self.botao(
            barra,
            "Ver detalhes",
            self.detalhes_evento,
            "#475569"
        ).pack(side="left", padx=10)

        self.tabela_eventos = self.criar_tabela(
            painel,
            ("id", "titulo", "tipo", "data", "preco", "vagas"),
            ("ID", "Evento", "Tipo", "Data e hora",
             "Preço básico", "Vagas"),
            (50, 190, 100, 160, 110, 70)
        )

        self.eventos = self.banco.listar_eventos()

        for evento in self.eventos:
            if isinstance(evento, EventoShow):
                tipo = "Show"

            elif isinstance(evento, FilmeCinema):
                tipo = "Cinema"

            else:
                tipo = "Esportivo"

            self.tabela_eventos.insert(
                "",
                "end",
                values=(
                    evento.id_evento,
                    evento.titulo,
                    tipo,
                    evento.data_hora,
                    self.moeda(evento.preco_basico),
                    evento.sala.capacidade_disponivel()
                )
            )

        self.tabela_eventos.bind(
            "<Double-1>",
            lambda e: self.detalhes_evento()
        )

    def formulario_evento(self):
        janela = tk.Toplevel(self.janela)
        janela.title("Cadastrar evento")
        janela.geometry("650x650")
        janela.configure(bg="white")
        janela.transient(self.janela)
        janela.grab_set()

        formulario = tk.Frame(janela, bg="white")
        formulario.pack(fill="both", expand=True, padx=20, pady=15)

        formulario.columnconfigure(0, weight=1)
        formulario.columnconfigure(1, weight=1)

        tk.Label(
            formulario,
            text="Novo evento",
            bg="white",
            fg=self.cor_texto,
            font=("Segoe UI", 20, "bold")
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=10,
            pady=10
        )

        titulo = self.campo(formulario, "Título", 1, 0)
        data = self.campo(formulario, "Data (DD/MM/AAAA HH:MM)", 1, 1)
        preco = self.campo(formulario, "Preço básico (R$)", 3, 0)
        nome_sala = self.campo(formulario, "Nome da sala/local", 3, 1)
        fileiras = self.campo(formulario, "Quantidade de fileiras", 5, 0)
        assentos = self.campo(formulario, "Assentos por fileira", 5, 1)

        fileiras.insert(0, "5")
        assentos.insert(0, "10")

        tk.Label(
            formulario,
            text="Tipo de evento",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).grid(row=7, column=0, sticky="w", padx=10, pady=5)

        tipo = ttk.Combobox(
            formulario,
            values=["Show", "Cinema", "Esportivo"],
            state="readonly"
        )

        tipo.grid(
            row=8,
            column=0,
            sticky="ew",
            padx=10
        )

        tipo.current(0)

        detalhes = tk.Frame(formulario, bg="white")

        detalhes.grid(
            row=9,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=10
        )

        detalhes.columnconfigure(0, weight=1)
        detalhes.columnconfigure(1, weight=1)

        campos_detalhes = {}

        def atualizar_detalhes(event=None):
            for widget in detalhes.winfo_children():
                widget.destroy()

            campos_detalhes.clear()

            if tipo.get() == "Show":
                campos_detalhes["d1"] = self.campo(
                    detalhes, "Artista ou banda", 0, 0
                )

                campos_detalhes["d2"] = self.campo(
                    detalhes, "Gênero musical", 0, 1
                )

                tk.Label(
                    detalhes,
                    text="Possui intervalo?",
                    bg="white",
                    font=("Segoe UI", 10, "bold")
                ).grid(row=2, column=0, sticky="w", padx=10)

                combo = ttk.Combobox(
                    detalhes,
                    values=["Sim", "Não"],
                    state="readonly"
                )

                combo.grid(
                    row=3,
                    column=0,
                    sticky="ew",
                    padx=10
                )

                combo.current(1)
                campos_detalhes["d3"] = combo

            elif tipo.get() == "Cinema":
                campos_detalhes["d1"] = self.campo(
                    detalhes, "Duração em minutos", 0, 0
                )

                campos_detalhes["d2"] = self.campo(
                    detalhes, "Classificação indicativa", 0, 1
                )

                campos_detalhes["d3"] = self.campo(
                    detalhes, "Formato (2D, 3D, IMAX)", 2, 0
                )

            else:
                campos_detalhes["d1"] = self.campo(
                    detalhes, "Modalidade", 0, 0
                )

                campos_detalhes["d2"] = self.campo(
                    detalhes, "Participantes", 0, 1
                )

                campos_detalhes["d3"] = self.campo(
                    detalhes, "Categoria", 2, 0
                )

        def salvar():
            try:
                valores = [
                    titulo.get().strip(),
                    data.get().strip(),
                    preco.get().strip(),
                    nome_sala.get().strip(),
                    fileiras.get().strip(),
                    assentos.get().strip()
                ]

                if not all(valores):
                    raise ValueError(
                        "Preencha todos os campos."
                    )

                datetime.strptime(
                    data.get().strip(),
                    "%d/%m/%Y %H:%M"
                )

                valor = float(preco.get().replace(",", "."))
                qtd_fileiras = int(fileiras.get())
                qtd_assentos = int(assentos.get())

                if not math.isfinite(valor) or valor < 0:
                    raise ValueError("Informe um preço válido.")

                if not 1 <= qtd_fileiras <= 26:
                    raise ValueError(
                        "A quantidade de fileiras deve ser entre 1 e 26."
                    )

                if not 1 <= qtd_assentos <= 30:
                    raise ValueError(
                        "Informe entre 1 e 30 assentos por fileira."
                    )

                d1 = campos_detalhes["d1"].get().strip()
                d2 = campos_detalhes["d2"].get().strip()
                d3 = campos_detalhes["d3"].get().strip()

                if not all([d1, d2, d3]):
                    raise ValueError(
                        "Preencha os detalhes do evento."
                    )

                sala = Sala(
                    nome_sala.get().strip(),
                    qtd_fileiras,
                    qtd_assentos
                )

                argumentos = (
                    None,
                    titulo.get().strip(),
                    data.get().strip(),
                    valor,
                    sala
                )

                if tipo.get() == "Show":
                    evento = EventoShow(
                        *argumentos,
                        d1,
                        d2,
                        d3 == "Sim"
                    )

                elif tipo.get() == "Cinema":
                    duracao = int(d1)

                    if duracao <= 0:
                        raise ValueError(
                            "A duração deve ser maior que zero."
                        )

                    evento = FilmeCinema(
                        *argumentos,
                        duracao,
                        d2,
                        d3
                    )

                else:
                    evento = EventoEsportivo(
                        *argumentos,
                        d1,
                        d2,
                        d3
                    )

                self.banco.salvar_evento(evento)

                messagebox.showinfo(
                    "Sucesso",
                    "Evento cadastrado com sucesso!",
                    parent=janela
                )

                janela.destroy()
                self.tela_eventos()

            except (ValueError, sqlite3.Error) as erro:
                messagebox.showerror(
                    "Erro",
                    str(erro),
                    parent=janela
                )

        tipo.bind("<<ComboboxSelected>>", atualizar_detalhes)

        atualizar_detalhes()

        self.botao(
            formulario,
            "Salvar evento",
            salvar,
            self.cor_verde
        ).grid(
            row=10,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=10,
            pady=15
        )

    def detalhes_evento(self):
        selecionado = self.tabela_eventos.selection()

        if not selecionado:
            messagebox.showwarning(
                "Atenção",
                "Selecione um evento."
            )
            return

        valores = self.tabela_eventos.item(
            selecionado[0],
            "values"
        )

        evento = self.banco.buscar_evento(int(valores[0]))

        if evento is None:
            messagebox.showerror("Erro", "Evento não encontrado.")
            return

        texto = (
            f"Evento: {evento.titulo}\n"
            f"Data: {evento.data_hora}\n"
            f"Local: {evento.sala.nome}\n"
            f"Preço básico: {self.moeda(evento.preco_basico)}\n"
            f"Capacidade: {evento.sala.capacidade}\n"
            f"Vagas: {evento.sala.capacidade_disponivel()}\n\n"
            f"{evento.obter_detalhes()}"
        )

        messagebox.showinfo("Detalhes do evento", texto)

    # ==========================================
    # CLIENTES
    # ==========================================

    def tela_clientes(self):
        self.limpar_tela()

        self.titulo(
            "Clientes",
            "Gerencie os clientes cadastrados no sistema."
        )

        painel = self.painel(self.conteudo)

        painel.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 25)
        )

        barra = tk.Frame(painel, bg="white")
        barra.pack(fill="x", padx=15, pady=15)

        self.botao(
            barra,
            "+ Novo cliente",
            self.formulario_cliente
        ).pack(side="left")

        tabela = self.criar_tabela(
            painel,
            ("nome", "cpf", "email"),
            ("Nome", "CPF", "E-mail"),
            (230, 150, 250)
        )

        self.clientes = self.banco.listar_clientes()

        for cliente in self.clientes:
            tabela.insert(
                "",
                "end",
                values=(
                    cliente.nome,
                    cliente.cpf,
                    cliente.email
                )
            )

    def formulario_cliente(self):
        janela = tk.Toplevel(self.janela)
        janela.title("Cadastrar cliente")
        janela.geometry("450x370")
        janela.configure(bg="white")
        janela.transient(self.janela)
        janela.grab_set()

        formulario = tk.Frame(janela, bg="white")
        formulario.pack(fill="both", expand=True, padx=20, pady=15)

        formulario.columnconfigure(0, weight=1)

        tk.Label(
            formulario,
            text="Novo cliente",
            bg="white",
            fg=self.cor_texto,
            font=("Segoe UI", 20, "bold")
        ).grid(row=0, column=0, sticky="w", padx=10, pady=10)

        nome = self.campo(formulario, "Nome completo", 1)
        cpf = self.campo(formulario, "CPF", 3)
        email = self.campo(formulario, "E-mail", 5)

        def salvar():
            try:
                nome_cliente = nome.get().strip()
                email_cliente = email.get().strip()

                cpf_cliente = "".join(
                    caractere
                    for caractere in cpf.get()
                    if caractere in "0123456789"
                )

                if not all([
                    nome_cliente,
                    cpf_cliente,
                    email_cliente
                ]):
                    raise ValueError(
                        "Preencha todos os campos."
                    )

                if len(cpf_cliente) != 11:
                    raise ValueError(
                        "O CPF deve possuir 11 dígitos."
                    )

                partes = email_cliente.split("@")

                if (
                    len(partes) != 2
                    or not partes[0]
                    or "." not in partes[1]
                    or " " in email_cliente
                ):
                    raise ValueError("Informe um e-mail válido.")

                cpf_formatado = (
                    f"{cpf_cliente[:3]}."
                    f"{cpf_cliente[3:6]}."
                    f"{cpf_cliente[6:9]}-"
                    f"{cpf_cliente[9:]}"
                )

                cliente = Cliente(
                    nome_cliente,
                    cpf_formatado,
                    email_cliente
                )

                self.banco.salvar_cliente(cliente)

                messagebox.showinfo(
                    "Sucesso",
                    "Cliente cadastrado com sucesso!",
                    parent=janela
                )

                janela.destroy()
                self.tela_clientes()

            except sqlite3.IntegrityError:
                messagebox.showerror(
                    "Erro",
                    "Já existe um cliente com esse CPF.",
                    parent=janela
                )

            except (ValueError, sqlite3.Error) as erro:
                messagebox.showerror(
                    "Erro",
                    str(erro),
                    parent=janela
                )

        self.botao(
            formulario,
            "Salvar cliente",
            salvar,
            self.cor_verde
        ).grid(
            row=7,
            column=0,
            sticky="ew",
            padx=10,
            pady=15
        )

    # ==========================================
    # NOVA VENDA
    # ==========================================

    def tela_venda(self):
        self.limpar_tela()

        self.titulo(
            "Nova venda",
            "Selecione o cliente, evento e os ingressos."
        )

        self.eventos = self.banco.listar_eventos()
        self.clientes = self.banco.listar_clientes()

        self.carrinho = []
        self.evento_atual = None
        self.assento_selecionado = None

        selecao = self.painel(self.conteudo)
        selecao.pack(fill="x", padx=30, pady=(0, 10))

        selecao.columnconfigure(0, weight=1)
        selecao.columnconfigure(1, weight=1)

        tk.Label(
            selecao,
            text="Cliente",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(10, 5))

        tk.Label(
            selecao,
            text="Evento",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=1, sticky="w", padx=15, pady=(10, 5))

        self.combo_cliente = ttk.Combobox(
            selecao,
            state="readonly",
            values=[
                f"{cliente.nome} - {cliente.cpf}"
                for cliente in self.clientes
            ]
        )

        self.combo_cliente.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=15,
            pady=(0, 15)
        )

        self.combo_evento = ttk.Combobox(
            selecao,
            state="readonly",
            values=[
                f"{evento.id_evento} - {evento.titulo}"
                for evento in self.eventos
            ]
        )

        self.combo_evento.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=15,
            pady=(0, 15)
        )

        self.combo_evento.bind(
            "<<ComboboxSelected>>",
            self.selecionar_evento
        )

        area = tk.Frame(
            self.conteudo,
            bg=self.cor_fundo
        )

        area.pack(fill="both", expand=True, padx=30, pady=(0, 20))

        area.columnconfigure(0, weight=3)
        area.columnconfigure(1, weight=2)
        area.rowconfigure(0, weight=1)

        painel_assentos = self.painel(area)

        painel_assentos.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 10)
        )

        tk.Label(
            painel_assentos,
            text="Mapa de assentos",
            bg="white",
            fg=self.cor_texto,
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w", padx=15, pady=10)

        legenda = tk.Frame(painel_assentos, bg="white")
        legenda.pack(fill="x", padx=15)

        for texto, cor in [
            ("Livre", self.cor_verde),
            ("Ocupado", self.cor_vermelha),
            ("Selecionado", self.cor_primaria),
            ("Carrinho", "#EA580C")
        ]:
            tk.Label(
                legenda,
                text=texto,
                bg=cor,
                fg="white",
                font=("Segoe UI", 9),
                padx=5,
                pady=3
            ).pack(side="left", padx=(0, 5))

        mapa = tk.Frame(painel_assentos, bg="white")
        mapa.pack(fill="both", expand=True, padx=10, pady=10)

        self.canvas_assentos = tk.Canvas(
            mapa,
            bg="white",
            highlightthickness=0
        )

        barra_vertical = ttk.Scrollbar(
            mapa,
            orient="vertical",
            command=self.canvas_assentos.yview
        )

        barra_horizontal = ttk.Scrollbar(
            mapa,
            orient="horizontal",
            command=self.canvas_assentos.xview
        )

        self.canvas_assentos.configure(
            yscrollcommand=barra_vertical.set,
            xscrollcommand=barra_horizontal.set
        )

        barra_horizontal.pack(side="bottom", fill="x")
        barra_vertical.pack(side="right", fill="y")

        self.canvas_assentos.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.frame_assentos = tk.Frame(
            self.canvas_assentos,
            bg="white"
        )

        self.canvas_assentos.create_window(
            (0, 0),
            window=self.frame_assentos,
            anchor="nw"
        )

        self.frame_assentos.bind(
            "<Configure>",
            lambda e: self.canvas_assentos.configure(
                scrollregion=self.canvas_assentos.bbox("all")
            )
        )

        tk.Label(
            self.frame_assentos,
            text="Selecione um evento.",
            bg="white",
            fg="#64748B"
        ).pack(padx=20, pady=30)

        painel_carrinho = self.painel(area)

        painel_carrinho.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        tk.Label(
            painel_carrinho,
            text="Ingresso e carrinho",
            bg="white",
            fg=self.cor_texto,
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w", padx=15, pady=10)

        formulario = tk.Frame(
            painel_carrinho,
            bg="white"
        )

        formulario.pack(fill="x", padx=10)

        formulario.columnconfigure(0, weight=1)

        self.label_assento = tk.Label(
            formulario,
            text="Assento: nenhum",
            bg="white",
            fg=self.cor_texto,
            font=("Segoe UI", 11, "bold")
        )

        self.label_assento.grid(
            row=0,
            column=0,
            sticky="w",
            padx=10,
            pady=5
        )

        tk.Label(
            formulario,
            text="Tipo de ingresso",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).grid(row=1, column=0, sticky="w", padx=10)

        self.combo_ingresso = ttk.Combobox(
            formulario,
            values=["Inteira", "Meia", "VIP"],
            state="readonly"
        )

        self.combo_ingresso.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=10,
            pady=5
        )

        self.combo_ingresso.current(0)

        self.combo_ingresso.bind(
            "<<ComboboxSelected>>",
            self.atualizar_tipo_ingresso
        )

        self.label_extra = tk.Label(
            formulario,
            bg="white",
            font=("Segoe UI", 10, "bold")
        )

        self.campo_extra = ttk.Entry(formulario)

        self.label_extra.grid(
            row=3,
            column=0,
            sticky="w",
            padx=10
        )

        self.campo_extra.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=10,
            pady=5
        )

        self.label_extra.grid_remove()
        self.campo_extra.grid_remove()

        self.botao(
            formulario,
            "Adicionar ao carrinho",
            self.adicionar_carrinho
        ).grid(
            row=5,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        rodape = tk.Frame(painel_carrinho, bg="white")
        rodape.pack(side="bottom", fill="x", padx=15, pady=10)

        self.botao(
            rodape,
            "Remover selecionado",
            self.remover_carrinho,
            self.cor_vermelha
        ).pack(fill="x", pady=(0, 8))

        self.label_total = tk.Label(
            rodape,
            text="Total: R$ 0,00",
            bg="white",
            fg=self.cor_verde,
            font=("Segoe UI", 18, "bold")
        )

        self.label_total.pack(anchor="w", pady=5)

        self.botao(
            rodape,
            "Confirmar pagamento",
            self.finalizar_venda,
            self.cor_verde
        ).pack(fill="x", pady=(5, 0))

        self.tabela_carrinho = self.criar_tabela(
            painel_carrinho,
            ("evento", "assento", "tipo", "preco"),
            ("Evento", "Assento", "Tipo", "Preço"),
            (115, 65, 65, 85)
        )

        self.tabela_carrinho.configure(height=4)

        if not self.eventos or not self.clientes:
            messagebox.showwarning(
                "Atenção",
                "Cadastre pelo menos um evento e um cliente "
                "antes de realizar uma venda."
            )

    def selecionar_evento(self, event=None):
        indice = self.combo_evento.current()

        if indice < 0:
            return

        self.evento_atual = self.eventos[indice]
        self.assento_selecionado = None

        self.label_assento.configure(text="Assento: nenhum")

        self.desenhar_assentos()

    def desenhar_assentos(self):
        for widget in self.frame_assentos.winfo_children():
            widget.destroy()

        self.botoes_assentos = {}

        if self.evento_atual is None:
            return

        sala = self.evento_atual.sala

        ocupados = set(
            self.banco.listar_assentos_ocupados(
                self.evento_atual.id_evento
            )
        )

        no_carrinho = {
            ingresso.assento.obter_codigo()
            for ingresso in self.carrinho
            if ingresso.evento.id_evento
            == self.evento_atual.id_evento
        }

        tk.Label(
            self.frame_assentos,
            text="PALCO / TELA / ÁREA DO EVENTO",
            bg="#334155",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            pady=10
        ).grid(
            row=0,
            column=0,
            columnspan=sala.assentos_por_fileira,
            sticky="ew",
            pady=(5, 15)
        )

        for indice, assento in enumerate(sala.assentos):
            codigo = assento.obter_codigo()

            linha = indice // sala.assentos_por_fileira + 1
            coluna = indice % sala.assentos_por_fileira

            if codigo in ocupados:
                assento.ocupar()
                cor = self.cor_vermelha
                estado = "disabled"

            elif codigo in no_carrinho:
                assento.liberar()
                cor = "#EA580C"
                estado = "disabled"

            elif assento == self.assento_selecionado:
                assento.liberar()
                cor = self.cor_primaria
                estado = "normal"

            else:
                assento.liberar()
                cor = self.cor_verde
                estado = "normal"

            botao = tk.Button(
                self.frame_assentos,
                text=codigo,
                width=4,
                height=2,
                bg=cor,
                fg="white",
                disabledforeground="white",
                activebackground=cor,
                activeforeground="white",
                relief="flat",
                state=estado,
                cursor="hand2",
                command=lambda a=assento: self.selecionar_assento(a)
            )

            botao.grid(
                row=linha,
                column=coluna,
                padx=3,
                pady=3
            )

            self.botoes_assentos[codigo] = botao

    def selecionar_assento(self, assento):
        if not assento.esta_livre():
            return

        self.assento_selecionado = assento

        self.label_assento.configure(
            text=f"Assento: {assento.obter_codigo()}"
        )

        self.desenhar_assentos()

    def atualizar_tipo_ingresso(self, event=None):
        tipo = self.combo_ingresso.get()

        self.campo_extra.delete(0, "end")

        if tipo == "Meia":
            self.label_extra.configure(
                text="Documento de estudante"
            )

            self.label_extra.grid()
            self.campo_extra.grid()

        elif tipo == "VIP":
            self.label_extra.configure(
                text="Acréscimo VIP (R$)"
            )

            self.label_extra.grid()
            self.campo_extra.grid()

            self.campo_extra.insert(0, "50")

        else:
            self.label_extra.grid_remove()
            self.campo_extra.grid_remove()

    def adicionar_carrinho(self):
        try:
            if self.evento_atual is None:
                raise ValueError("Selecione um evento.")

            if self.assento_selecionado is None:
                raise ValueError("Selecione um assento.")

            if not self.assento_selecionado.esta_livre():
                raise ValueError("Este assento está ocupado.")

            codigo_assento = (
                self.assento_selecionado.obter_codigo()
            )

            for item in self.carrinho:
                if (
                    item.evento.id_evento
                    == self.evento_atual.id_evento
                    and item.assento.obter_codigo()
                    == codigo_assento
                ):
                    raise ValueError(
                        "Este assento já está no carrinho."
                    )

            codigo = uuid4().hex.upper()

            argumentos = (
                codigo,
                self.evento_atual,
                self.assento_selecionado
            )

            tipo = self.combo_ingresso.get()

            if tipo == "Inteira":
                ingresso = IngressoInteira(*argumentos)

            elif tipo == "Meia":
                ingresso = IngressoMeia(
                    *argumentos,
                    self.campo_extra.get().strip()
                )

            else:
                acrescimo = float(
                    self.campo_extra.get().replace(",", ".")
                )

                if not math.isfinite(acrescimo) or acrescimo < 0:
                    raise ValueError(
                        "Informe um acréscimo VIP válido."
                    )

                ingresso = IngressoVip(
                    *argumentos,
                    acrescimo
                )

            self.carrinho.append(ingresso)

            self.assento_selecionado = None

            self.label_assento.configure(
                text="Assento: nenhum"
            )

            self.atualizar_carrinho()
            self.desenhar_assentos()

        except ValueError as erro:
            messagebox.showerror("Erro", str(erro))

    def atualizar_carrinho(self):
        for item in self.tabela_carrinho.get_children():
            self.tabela_carrinho.delete(item)

        total = 0

        for ingresso in self.carrinho:
            preco = ingresso.calcular_preco()
            total += preco

            self.tabela_carrinho.insert(
                "",
                "end",
                iid=ingresso.codigo_ingresso,
                values=(
                    ingresso.evento.titulo,
                    ingresso.assento.obter_codigo(),
                    ingresso.tipo,
                    self.moeda(preco)
                )
            )

        self.label_total.configure(
            text=f"Total: {self.moeda(total)}"
        )

    def remover_carrinho(self):
        selecionado = self.tabela_carrinho.selection()

        if not selecionado:
            messagebox.showwarning(
                "Atenção",
                "Selecione um ingresso do carrinho."
            )
            return

        codigo = selecionado[0]

        self.carrinho = [
            ingresso
            for ingresso in self.carrinho
            if ingresso.codigo_ingresso != codigo
        ]

        self.atualizar_carrinho()
        self.desenhar_assentos()

    def finalizar_venda(self):
        try:
            indice_cliente = self.combo_cliente.current()

            if indice_cliente < 0:
                raise ValueError("Selecione um cliente.")

            if not self.carrinho:
                raise ValueError("O carrinho está vazio.")

            cliente = self.clientes[indice_cliente]

            venda = Venda(
                uuid4().hex.upper(),
                cliente
            )

            for ingresso in self.carrinho:
                venda.adicionar_ingresso(ingresso)

            confirmado = messagebox.askyesno(
                "Confirmar pagamento",
                f"Cliente: {cliente.nome}\n"
                f"Ingressos: {len(self.carrinho)}\n"
                f"Total: {self.moeda(venda.calcular_total())}\n\n"
                "Confirmar a venda?"
            )

            if not confirmado:
                return

            self.banco.salvar_venda(venda)

        except (ValueError, sqlite3.Error) as erro:
            messagebox.showerror("Erro", str(erro))
            self.desenhar_assentos()
            return

        messagebox.showinfo(
            "Sucesso",
            "Venda realizada com sucesso!"
        )

        exportar = messagebox.askyesno(
            "Recibo",
            "Deseja exportar o recibo da venda?"
        )

        if exportar:
            try:
                caminho = self.banco.exportar_recibo_txt(
                    venda.id_venda
                )

                messagebox.showinfo(
                    "Recibo exportado",
                    f"Arquivo salvo em:\n{caminho}"
                )

            except (OSError, ValueError, sqlite3.Error) as erro:
                messagebox.showwarning(
                    "Atenção",
                    f"A venda foi salva, mas o recibo não "
                    f"pôde ser exportado:\n{erro}"
                )

        self.tela_venda()

    # ==========================================
    # HISTÓRICO DE VENDAS
    # ==========================================

    def tela_historico(self):
        self.limpar_tela()

        self.titulo(
            "Histórico de vendas",
            "Consulte, exporte e cancele vendas realizadas."
        )

        painel = self.painel(self.conteudo)

        painel.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 25)
        )

        barra = tk.Frame(painel, bg="white")
        barra.pack(fill="x", padx=15, pady=15)

        self.botao(
            barra,
            "Ver ingressos",
            self.detalhes_venda
        ).pack(side="left")

        self.botao(
            barra,
            "Exportar recibo",
            self.exportar_recibo,
            "#475569"
        ).pack(side="left", padx=8)

        self.botao(
            barra,
            "Exportar CSV",
            self.exportar_csv,
            self.cor_verde
        ).pack(side="left")

        self.botao(
            barra,
            "Cancelar venda",
            self.cancelar_venda,
            self.cor_vermelha
        ).pack(side="right")

        self.tabela_vendas = self.criar_tabela(
            painel,
            ("id", "cliente", "data", "total", "status"),
            ("Venda", "Cliente", "Data", "Total", "Status"),
            (110, 180, 160, 110, 100)
        )

        for venda in self.banco.listar_vendas():
            self.tabela_vendas.insert(
                "",
                "end",
                iid=venda["id"],
                values=(
                    venda["id"][:8],
                    venda["cliente"],
                    venda["data_venda"],
                    self.moeda(venda["total"]),
                    venda["status"].capitalize()
                )
            )

        self.tabela_vendas.bind(
            "<Double-1>",
            lambda e: self.detalhes_venda()
        )

    def obter_venda_selecionada(self):
        selecionado = self.tabela_vendas.selection()

        if not selecionado:
            messagebox.showwarning(
                "Atenção",
                "Selecione uma venda."
            )
            return None

        return selecionado[0]

    def detalhes_venda(self):
        id_venda = self.obter_venda_selecionada()

        if id_venda is None:
            return

        ingressos = self.banco.listar_ingressos_venda(
            id_venda
        )

        janela = tk.Toplevel(self.janela)
        janela.title("Ingressos da venda")
        janela.geometry("750x400")
        janela.configure(bg="white")
        janela.transient(self.janela)

        tk.Label(
            janela,
            text="Ingressos da venda",
            bg="white",
            fg=self.cor_texto,
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", padx=20, pady=15)

        tabela = self.criar_tabela(
            janela,
            ("codigo", "evento", "assento", "tipo", "preco"),
            ("Código", "Evento", "Assento", "Tipo", "Preço"),
            (110, 180, 80, 80, 100)
        )

        for ingresso in ingressos:
            tabela.insert(
                "",
                "end",
                values=(
                    ingresso["codigo"][:8],
                    ingresso["evento"],
                    ingresso["assento"],
                    ingresso["tipo"],
                    self.moeda(ingresso["preco"])
                )
            )

    def cancelar_venda(self):
        id_venda = self.obter_venda_selecionada()

        if id_venda is None:
            return

        confirmado = messagebox.askyesno(
            "Cancelar venda",
            "Deseja cancelar esta venda?\n\n"
            "Os assentos serão liberados novamente."
        )

        if not confirmado:
            return

        try:
            self.banco.cancelar_venda(id_venda)

            messagebox.showinfo(
                "Sucesso",
                "Venda cancelada e assentos liberados."
            )

            self.tela_historico()

        except (ValueError, sqlite3.Error) as erro:
            messagebox.showerror("Erro", str(erro))

    def exportar_recibo(self):
        id_venda = self.obter_venda_selecionada()

        if id_venda is None:
            return

        try:
            caminho = self.banco.exportar_recibo_txt(
                id_venda
            )

            messagebox.showinfo(
                "Recibo exportado",
                f"Arquivo salvo em:\n{caminho}"
            )

        except (ValueError, OSError, sqlite3.Error) as erro:
            messagebox.showerror("Erro", str(erro))

    def exportar_csv(self):
        try:
            caminho = self.banco.exportar_vendas_csv()

            messagebox.showinfo(
                "Relatório exportado",
                f"Arquivo salvo em:\n{caminho}"
            )

        except (OSError, sqlite3.Error) as erro:
            messagebox.showerror("Erro", str(erro))

    def encerrar(self):
        confirmado = messagebox.askyesno(
            "Sair",
            "Deseja encerrar o sistema?"
        )

        if confirmado:
            self.banco.fechar()
            self.janela.destroy()