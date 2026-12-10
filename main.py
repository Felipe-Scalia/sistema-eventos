import tkinter as tk

from persistencia import BancoDados
from interface import Interface


def main():
    banco = BancoDados()

    janela = tk.Tk()

    Interface(janela, banco)

    janela.mainloop()


if __name__ == "__main__":
    main()