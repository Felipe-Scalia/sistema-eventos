import sqlite3
import csv
from pathlib import Path
from datetime import datetime

from sala import Sala
from cliente import Cliente
from evento import EventoShow, FilmeCinema, EventoEsportivo


class BancoDados:
    def __init__(self, caminho=None):
        self.caminho = caminho or Path(__file__).with_name(
            "sistema_eventos.db"
        )
        self.conexao = sqlite3.connect(self.caminho)
        self.conexao.row_factory = sqlite3.Row
        self.conexao.execute("PRAGMA foreign_keys = ON")
        self.criar_tabelas()

    def criar_tabelas(self):
        self.conexao.executescript("""
            CREATE TABLE IF NOT EXISTS eventos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                tipo TEXT NOT NULL,
                data_hora TEXT NOT NULL,
                preco_basico REAL NOT NULL CHECK (preco_basico >= 0),
                nome_sala TEXT NOT NULL,
                quantidade_fileiras INTEGER NOT NULL,
                assentos_por_fileira INTEGER NOT NULL,
                detalhe1 TEXT,
                detalhe2 TEXT,
                detalhe3 TEXT
            );

            CREATE TABLE IF NOT EXISTS clientes (
                cpf TEXT PRIMARY KEY,
                nome TEXT NOT NULL,
                email TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS vendas (
                id TEXT PRIMARY KEY,
                cpf_cliente TEXT NOT NULL,
                data_venda TEXT NOT NULL,
                total REAL NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (cpf_cliente) REFERENCES clientes(cpf)
            );

            CREATE TABLE IF NOT EXISTS ingressos (
                codigo TEXT PRIMARY KEY,
                id_venda TEXT NOT NULL,
                id_evento INTEGER NOT NULL,
                assento TEXT NOT NULL,
                tipo TEXT NOT NULL,
                preco REAL NOT NULL,
                doc_estudante TEXT,
                acrescimo_vip REAL DEFAULT 0,
                FOREIGN KEY (id_venda) REFERENCES vendas(id),
                FOREIGN KEY (id_evento) REFERENCES eventos(id)
            );

            CREATE TABLE IF NOT EXISTS assentos_ocupados (
                id_evento INTEGER NOT NULL,
                assento TEXT NOT NULL,
                id_venda TEXT NOT NULL,
                PRIMARY KEY (id_evento, assento),
                FOREIGN KEY (id_evento) REFERENCES eventos(id),
                FOREIGN KEY (id_venda) REFERENCES vendas(id)
            );
        """)

        self.conexao.commit()

    def salvar_evento(self, evento):
        if isinstance(evento, EventoShow):
            tipo = "Show"
            detalhe1 = evento.artista_banda
            detalhe2 = evento.genero_artistico
            detalhe3 = str(int(evento.possui_intervalo))

        elif isinstance(evento, FilmeCinema):
            tipo = "Cinema"
            detalhe1 = str(evento.duracao_min)
            detalhe2 = str(evento.classificacao_indicativa)
            detalhe3 = evento.formato

        elif isinstance(evento, EventoEsportivo):
            tipo = "Esportivo"
            detalhe1 = evento.modalidade
            detalhe2 = evento.participantes
            detalhe3 = evento.categoria

        else:
            raise ValueError("Tipo de evento inválido.")

        with self.conexao:
            cursor = self.conexao.execute("""
                INSERT INTO eventos (
                    titulo,
                    tipo,
                    data_hora,
                    preco_basico,
                    nome_sala,
                    quantidade_fileiras,
                    assentos_por_fileira,
                    detalhe1,
                    detalhe2,
                    detalhe3
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                evento.titulo,
                tipo,
                evento.data_hora,
                evento.preco_basico,
                evento.sala.nome,
                evento.sala.quantidade_fileiras,
                evento.sala.assentos_por_fileira,
                detalhe1,
                detalhe2,
                detalhe3
            ))

        return cursor.lastrowid

    def listar_eventos(self):
        registros = self.conexao.execute("""
            SELECT * FROM eventos
            ORDER BY id
        """).fetchall()

        eventos = []

        for registro in registros:
            sala = Sala(
                registro["nome_sala"],
                registro["quantidade_fileiras"],
                registro["assentos_por_fileira"]
            )

            argumentos = (
                registro["id"],
                registro["titulo"],
                registro["data_hora"],
                registro["preco_basico"],
                sala
            )

            if registro["tipo"] == "Show":
                evento = EventoShow(
                    *argumentos,
                    registro["detalhe1"],
                    registro["detalhe2"],
                    registro["detalhe3"] == "1"
                )

            elif registro["tipo"] == "Cinema":
                evento = FilmeCinema(
                    *argumentos,
                    int(registro["detalhe1"]),
                    registro["detalhe2"],
                    registro["detalhe3"]
                )

            elif registro["tipo"] == "Esportivo":
                evento = EventoEsportivo(
                    *argumentos,
                    registro["detalhe1"],
                    registro["detalhe2"],
                    registro["detalhe3"]
                )

            else:
                continue

            ocupados = self.listar_assentos_ocupados(
                evento.id_evento
            )

            for codigo in ocupados:
                assento = sala.buscar_assento(codigo)

                if assento:
                    assento.ocupar()

            eventos.append(evento)

        return eventos

    def buscar_evento(self, id_evento):
        for evento in self.listar_eventos():
            if evento.id_evento == id_evento:
                return evento

        return None

    def salvar_cliente(self, cliente):
        with self.conexao:
            self.conexao.execute("""
                INSERT INTO clientes (cpf, nome, email)
                VALUES (?, ?, ?)
            """, (
                cliente.cpf,
                cliente.nome,
                cliente.email
            ))

    def listar_clientes(self):
        registros = self.conexao.execute("""
            SELECT * FROM clientes
            ORDER BY nome
        """).fetchall()

        return [
            Cliente(
                registro["nome"],
                registro["cpf"],
                registro["email"]
            )
            for registro in registros
        ]

    def buscar_cliente(self, cpf):
        registro = self.conexao.execute("""
            SELECT * FROM clientes
            WHERE cpf = ?
        """, (cpf,)).fetchone()

        if registro:
            return Cliente(
                registro["nome"],
                registro["cpf"],
                registro["email"]
            )

        return None

    def listar_assentos_ocupados(self, id_evento):
        registros = self.conexao.execute("""
            SELECT assento
            FROM assentos_ocupados
            WHERE id_evento = ?
        """, (id_evento,)).fetchall()

        return [
            registro["assento"]
            for registro in registros
        ]

    def salvar_venda(self, venda):
        if venda.status_pagamento != "pendente":
            raise ValueError("A venda já foi finalizada.")

        if not venda.ingressos:
            raise ValueError("Adicione pelo menos um ingresso.")

        data_venda = datetime.now().strftime(
            "%d/%m/%Y %H:%M:%S"
        )

        try:
            with self.conexao:
                self.conexao.execute("""
                    INSERT INTO vendas (
                        id,
                        cpf_cliente,
                        data_venda,
                        total,
                        status
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    venda.id_venda,
                    venda.cliente.cpf,
                    data_venda,
                    venda.calcular_total(),
                    "pago"
                ))

                for ingresso in venda.ingressos:
                    codigo_assento = ingresso.assento.obter_codigo()

                    self.conexao.execute("""
                        INSERT INTO assentos_ocupados (
                            id_evento,
                            assento,
                            id_venda
                        )
                        VALUES (?, ?, ?)
                    """, (
                        ingresso.evento.id_evento,
                        codigo_assento,
                        venda.id_venda
                    ))

                    self.conexao.execute("""
                        INSERT INTO ingressos (
                            codigo,
                            id_venda,
                            id_evento,
                            assento,
                            tipo,
                            preco,
                            doc_estudante,
                            acrescimo_vip
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        ingresso.codigo_ingresso,
                        venda.id_venda,
                        ingresso.evento.id_evento,
                        codigo_assento,
                        ingresso.tipo,
                        ingresso.calcular_preco(),
                        getattr(ingresso, "doc_estudante", None),
                        getattr(ingresso, "acrescimo_vip", 0)
                    ))

                venda.confirmar_pagamento()

        except sqlite3.IntegrityError as erro:
            raise ValueError(
                "Não foi possível concluir a venda. "
                "Verifique o cliente e a disponibilidade dos assentos."
            ) from erro

    def listar_vendas(self):
        return self.conexao.execute("""
            SELECT
                vendas.id,
                clientes.nome AS cliente,
                vendas.cpf_cliente,
                vendas.data_venda,
                vendas.total,
                vendas.status
            FROM vendas
            INNER JOIN clientes
                ON clientes.cpf = vendas.cpf_cliente
            ORDER BY vendas.rowid DESC
        """).fetchall()

    def listar_ingressos_venda(self, id_venda):
        return self.conexao.execute("""
            SELECT
                ingressos.codigo,
                eventos.titulo AS evento,
                ingressos.assento,
                ingressos.tipo,
                ingressos.preco
            FROM ingressos
            INNER JOIN eventos
                ON eventos.id = ingressos.id_evento
            WHERE ingressos.id_venda = ?
        """, (id_venda,)).fetchall()

    def cancelar_venda(self, id_venda):
        with self.conexao:
            cursor = self.conexao.execute("""
                UPDATE vendas
                SET status = 'cancelado'
                WHERE id = ?
                AND status = 'pago'
            """, (id_venda,))

            if cursor.rowcount == 0:
                raise ValueError(
                    "Venda inexistente ou já cancelada."
                )

            self.conexao.execute("""
                DELETE FROM assentos_ocupados
                WHERE id_venda = ?
            """, (id_venda,))

    def obter_estatisticas(self):
        total_eventos = self.conexao.execute("""
            SELECT COUNT(*) FROM eventos
        """).fetchone()[0]

        total_clientes = self.conexao.execute("""
            SELECT COUNT(*) FROM clientes
        """).fetchone()[0]

        total_vendas = self.conexao.execute("""
            SELECT COUNT(*) FROM vendas
            WHERE status = 'pago'
        """).fetchone()[0]

        faturamento = self.conexao.execute("""
            SELECT COALESCE(SUM(total), 0)
            FROM vendas
            WHERE status = 'pago'
        """).fetchone()[0]

        total_ingressos = self.conexao.execute("""
            SELECT COUNT(*)
            FROM assentos_ocupados
        """).fetchone()[0]

        return {
            "eventos": total_eventos,
            "clientes": total_clientes,
            "vendas": total_vendas,
            "faturamento": faturamento,
            "ingressos": total_ingressos
        }

    def exportar_vendas_csv(self):
        pasta = Path(__file__).with_name("exportados")
        pasta.mkdir(exist_ok=True)

        caminho = pasta / "relatorio_vendas.csv"

        with open(
            caminho,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")

            escritor.writerow([
                "ID",
                "Cliente",
                "CPF",
                "Data",
                "Total",
                "Status"
            ])

            for venda in self.listar_vendas():
                escritor.writerow([
                    venda["id"],
                    venda["cliente"],
                    venda["cpf_cliente"],
                    venda["data_venda"],
                    f'{venda["total"]:.2f}'.replace(".", ","),
                    venda["status"]
                ])

        return caminho

    def exportar_recibo_txt(self, id_venda):
        venda = self.conexao.execute("""
            SELECT
                vendas.*,
                clientes.nome AS cliente
            FROM vendas
            INNER JOIN clientes
                ON clientes.cpf = vendas.cpf_cliente
            WHERE vendas.id = ?
        """, (id_venda,)).fetchone()

        if not venda:
            raise ValueError("Venda não encontrada.")

        ingressos = self.listar_ingressos_venda(id_venda)

        pasta = Path(__file__).with_name("exportados")
        pasta.mkdir(exist_ok=True)

        caminho = pasta / f"recibo_{id_venda}.txt"

        with open(caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write("===== RECIBO DA VENDA =====\n\n")
            arquivo.write(f'Venda: {venda["id"]}\n')
            arquivo.write(f'Cliente: {venda["cliente"]}\n')
            arquivo.write(f'CPF: {venda["cpf_cliente"]}\n')
            arquivo.write(f'Data: {venda["data_venda"]}\n')
            arquivo.write(f'Status: {venda["status"]}\n')
            arquivo.write(f'Total: R$ {venda["total"]:.2f}\n')

            for ingresso in ingressos:
                arquivo.write("\n----- INGRESSO -----\n")
                arquivo.write(f'Código: {ingresso["codigo"]}\n')
                arquivo.write(f'Evento: {ingresso["evento"]}\n')
                arquivo.write(f'Assento: {ingresso["assento"]}\n')
                arquivo.write(f'Tipo: {ingresso["tipo"]}\n')
                arquivo.write(f'Preço: R$ {ingresso["preco"]:.2f}\n')

        return caminho

    def fechar(self):
        self.conexao.close()