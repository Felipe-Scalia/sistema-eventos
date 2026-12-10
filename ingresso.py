from abc import ABC, abstractmethod
from evento import Evento
from assento import Assento


class Ingresso(ABC):
    def __init__(self, codigo_ingresso, evento, assento):
        self._codigo_ingresso = codigo_ingresso
        self._evento = evento
        self._assento = assento

    @property
    def codigo_ingresso(self):
        return self._codigo_ingresso

    @property
    def evento(self):
        return self._evento

    @property
    def assento(self):
        return self._assento

    def ocupar_assento(self):
        if not self._assento.esta_livre():
            raise ValueError("Este assento já está ocupado.")

        self._assento.ocupar()

    def liberar_assento(self):
        self._assento.liberar()

    def emitir_comprovante(self):
        return (
            f"----- COMPROVANTE -----\n"
            f"Ingresso: {self._codigo_ingresso}\n"
            f"Evento: {self._evento.titulo}\n"
            f"Data: {self._evento.data_hora}\n"
            f"Sala: {self._evento.sala.nome}\n"
            f"Assento: {self._assento.obter_codigo()}\n"
            f"Tipo: {self.tipo}\n"
            f"Preço: R$ {self.calcular_preco():.2f}"
        )

    @property
    @abstractmethod
    def tipo(self):
        pass

    @abstractmethod
    def calcular_preco(self):
        pass


class IngressoInteira(Ingresso):

    @property
    def tipo(self):
        return "Inteira"

    def calcular_preco(self):
        return self._evento.preco_basico


class IngressoMeia(Ingresso):
    def __init__(self, codigo_ingresso, evento, assento, doc_estudante):
        super().__init__(codigo_ingresso, evento, assento)

        if not doc_estudante or not doc_estudante.strip():
            raise ValueError("Informe o documento de estudante.")

        self._doc_estudante = doc_estudante

    @property
    def tipo(self):
        return "Meia"

    @property
    def doc_estudante(self):
        return self._doc_estudante

    def calcular_preco(self):
        return self._evento.preco_basico * 0.5


class IngressoVip(Ingresso):
    def __init__(self, codigo_ingresso, evento, assento, acrescimo_vip):
        super().__init__(codigo_ingresso, evento, assento)

        if acrescimo_vip < 0:
            raise ValueError("O acréscimo VIP não pode ser negativo.")

        self._acrescimo_vip = acrescimo_vip

    @property
    def tipo(self):
        return "VIP"

    @property
    def acrescimo_vip(self):
        return self._acrescimo_vip

    def calcular_preco(self):
        return self._evento.preco_basico + self._acrescimo_vip