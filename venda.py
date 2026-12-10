class Venda:
    def __init__(self, id_venda, cliente):
        self.__id_venda = id_venda
        self.__cliente = cliente
        self.__ingressos = []
        self.__status_pagamento = "pendente"

    @property
    def id_venda(self):
        return self.__id_venda

    @property
    def cliente(self):
        return self.__cliente

    @property
    def ingressos(self):
        return tuple(self.__ingressos)

    @property
    def status_pagamento(self):
        return self.__status_pagamento

    def adicionar_ingresso(self, ingresso):
        if self.__status_pagamento != "pendente":
            raise ValueError("Esta venda não pode mais ser alterada.")

        if not ingresso.assento.esta_livre():
            raise ValueError("Este assento já está ocupado.")

        for item in self.__ingressos:
            mesmo_evento = (
                item.evento.id_evento == ingresso.evento.id_evento
            )

            mesmo_assento = (
                item.assento.obter_codigo()
                == ingresso.assento.obter_codigo()
            )

            if mesmo_evento and mesmo_assento:
                raise ValueError("Este assento já foi adicionado à venda.")

        self.__ingressos.append(ingresso)

    def remover_ingresso(self, ingresso):
        if self.__status_pagamento != "pendente":
            raise ValueError("Esta venda não pode mais ser alterada.")

        if ingresso in self.__ingressos:
            self.__ingressos.remove(ingresso)

    def calcular_total(self):
        total = 0

        for ingresso in self.__ingressos:
            total += ingresso.calcular_preco()

        return total

    def confirmar_pagamento(self):
        if self.__status_pagamento != "pendente":
            raise ValueError("Esta venda já foi finalizada.")

        if not self.__ingressos:
            raise ValueError("Adicione pelo menos um ingresso.")

        for ingresso in self.__ingressos:
            if not ingresso.assento.esta_livre():
                raise ValueError(
                    f"O assento {ingresso.assento.obter_codigo()} "
                    "não está mais disponível."
                )

        for ingresso in self.__ingressos:
            ingresso.ocupar_assento()

        self.__status_pagamento = "pago"

    def cancelar_pagamento(self):
        if self.__status_pagamento == "cancelado":
            raise ValueError("Esta venda já foi cancelada.")

        if self.__status_pagamento == "pago":
            for ingresso in self.__ingressos:
                ingresso.liberar_assento()

        self.__status_pagamento = "cancelado"

    def exibir_recibo(self):
        recibo = (
            f"----- RECIBO DA VENDA -----\n"
            f"Venda: {self.__id_venda}\n"
            f"Cliente: {self.__cliente.nome}\n"
            f"CPF: {self.__cliente.cpf}\n"
            f"Quantidade de ingressos: {len(self.__ingressos)}\n"
            f"Total: R$ {self.calcular_total():.2f}\n"
            f"Pagamento: {self.__status_pagamento}\n"
        )

        for ingresso in self.__ingressos:
            recibo += "\n" + ingresso.emitir_comprovante() + "\n"

        return recibo