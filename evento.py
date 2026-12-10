from abc import ABC, abstractmethod
from sala import Sala


class Evento(ABC):
    def __init__(self, id_evento, titulo, data_hora, preco_basico, sala):
        self.__id_evento = id_evento
        self.__titulo = titulo
        self.__data_hora = data_hora
        self.__preco_basico = preco_basico
        self.__sala = sala

    @property
    def id_evento(self):
        return self.__id_evento

    @property
    def titulo(self):
        return self.__titulo

    @property
    def data_hora(self):
        return self.__data_hora

    @property
    def preco_basico(self):
        return self.__preco_basico

    @property
    def sala(self):
        return self.__sala

    @abstractmethod
    def obter_detalhes(self):
        pass


class EventoShow(Evento):
    def __init__(self, id_evento, titulo, data_hora, preco_basico,
                 sala, artista_banda, genero_artistico, possui_intervalo):

        super().__init__(id_evento, titulo, data_hora, preco_basico, sala)

        self.__artista_banda = artista_banda
        self.__genero_artistico = genero_artistico
        self.__possui_intervalo = possui_intervalo

    @property
    def artista_banda(self):
        return self.__artista_banda

    @property
    def genero_artistico(self):
        return self.__genero_artistico

    @property
    def possui_intervalo(self):
        return self.__possui_intervalo

    def obter_detalhes(self):
        intervalo = "Sim" if self.__possui_intervalo else "Não"

        return (
            f"Artista/Banda: {self.__artista_banda}\n"
            f"Gênero: {self.__genero_artistico}\n"
            f"Possui intervalo: {intervalo}"
        )


class FilmeCinema(Evento):
    def __init__(self, id_evento, titulo, data_hora, preco_basico,
                 sala, duracao_min, classificacao_indicativa, formato):

        super().__init__(id_evento, titulo, data_hora, preco_basico, sala)

        self.__duracao_min = duracao_min
        self.__classificacao_indicativa = classificacao_indicativa
        self.__formato = formato

    @property
    def duracao_min(self):
        return self.__duracao_min

    @property
    def classificacao_indicativa(self):
        return self.__classificacao_indicativa

    @property
    def formato(self):
        return self.__formato

    def obter_detalhes(self):
        return (
            f"Duração: {self.__duracao_min} min\n"
            f"Classificação: {self.__classificacao_indicativa}\n"
            f"Formato: {self.__formato}"
        )


class EventoEsportivo(Evento):
    def __init__(self, id_evento, titulo, data_hora, preco_basico,
                 sala, modalidade, participantes, categoria):

        super().__init__(id_evento, titulo, data_hora, preco_basico, sala)

        self.__modalidade = modalidade
        self.__participantes = participantes
        self.__categoria = categoria

    @property
    def modalidade(self):
        return self.__modalidade

    @property
    def participantes(self):
        return self.__participantes

    @property
    def categoria(self):
        return self.__categoria

    def obter_detalhes(self):
        return (
            f"Modalidade: {self.__modalidade}\n"
            f"Participantes: {self.__participantes}\n"
            f"Categoria: {self.__categoria}"
        )