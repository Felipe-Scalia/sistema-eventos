```mermaid
classDiagram
    class Sala {
        -nome: str
        -capacidade: int
        -assentos: list~Assento~
        -quantidade_fileiras: int
        -assentos_por_fileira: int
        +criar_assentos() void
        +buscar_assento(codigo: str) Assento
        +capacidade_disponivel() int
        +assentos_disponiveis() list~Assento~
    }

    class Assento {
        -fileira: str
        -numero: int
        -status: str
        +get_status() str
        +ocupar() void
        +liberar() void
        +esta_livre() bool
        +obter_codigo() str
    }

    class Cliente {
        -nome: str
        -cpf: str
        -email: str
        +get_nome() str
        +get_cpf() str
        +get_email() str
    }

    class Venda {
        -id_venda: int
        -cliente: Cliente
        -ingressos: list~Ingresso~
        -status_pagamento: str
        +adicionar_ingressos(ingresso: Ingresso) void
        +remover_ingresso(ingresso: Ingresso) void
        +calcular_total() float
        +confirmar_pagamento() void
        +cancelar_pagamento() void
        +exibir_recibo() str
    }

    class Evento {
        <<abstract>>
        #id_evento: int
        #titulo: str
        #data_hora: datetime
        #preco_basico: float
        #sala: Sala
        +get_preco_basico() float
        +get_titulo() str
        +obter_detalhes()* str
    }

    class EventoShow {
        -artista_banda: str
        -genero_artistico: str
        -possui_intervalo: bool
        +obter_detalhes() str
    }

    class FilmeCinema {
        -duracao_minutos: int
        -classificacao_indicativa: str
        -formato: str
        +obter_detalhes() str
    }

    class EventoEsportivo {
        -modalidade: str
        -participantes: list~str~
        -categoria: str
        +obter_detalhes() str
    }

    class Ingresso {
        <<abstract>>
        #codigo_ingresso: str
        #evento: Evento
        #assento: Assento
        +ocupar_assento() void
        +calcular_preco()* float
        +emitir_comprovante() str
    }

    class IngressoInteira {
        +calcular_preco() float
    }

    class IngressoMeia {
        -doc_estudante: str
        +calcular_preco() float
    }

    class IngressoVip {
        -acrescimo_vip: float
        +calcular_preco() float
    }

    class BancoDados {
        -arquivo_dados: str
        -salas: list~Sala~
        -eventos: list~Evento~
        -clientes: list~Cliente~
        -vendas: list~Venda~
        +salvar_dados() void
        +carregar_dados() void
        +adicionar_sala(sala: Sala) void
        +adicionar_evento(evento: Evento) void
        +adicionar_cliente(cliente: Cliente) void
        +registrar_venda(venda: Venda) void
        +buscar_cliente(cpf: str) Cliente
        +listar_eventos() list~Evento~
    }

    class Interface {
        -db: BancoDados
        +iniciar() void
        +exibir_menu_principal() void
        +cadastrar_sala() void
        +cadastrar_evento() void
        +cadastrar_cliente() void
        +realizar_venda() void
        +exibir_relatorios() void
    }

    %% Relacionamentos de Domínio
    Sala "1" *-- "1..*" Assento : possui
    Evento "0..*" --> "1" Sala : possui
    Ingresso "0..*" --> "1" Evento : associado a
    Ingresso "1" --> "1" Assento : associado a
    Venda "0..*" --> "1" Cliente : possui
    Venda "1" o-- "1..*" Ingresso : possui

    %% Relacionamentos de Infraestrutura e Interface
    Interface "1" --> "1" BancoDados : utiliza
    Interface ..> Evento : manipula
    Interface ..> Cliente : manipula
    Interface ..> Venda : manipula
    Interface ..> Ingresso : manipula
    Interface ..> Sala : manipula

    BancoDados ..> Sala : persiste
    BancoDados ..> Evento : persiste
    BancoDados ..> Cliente : persiste
    BancoDados ..> Venda : persiste

    %% Heranças
    Evento <|-- EventoShow
    Evento <|-- FilmeCinema
    Evento <|-- EventoEsportivo

    Ingresso <|-- IngressoInteira
    Ingresso <|-- IngressoMeia
    Ingresso <|-- IngressoVip
