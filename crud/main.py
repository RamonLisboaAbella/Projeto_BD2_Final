"""
Ponto de entrada da interface grafica do CRUD de Ordem de Servico (issue #13).

Uso (dentro da pasta crud):
    python main.py           usa o banco de dados real (backend/os_dao.py)
    python main.py --demo    usa dados de exemplo em memoria, sem banco
"""

import sys
import tkinter as tk
from tkinter import messagebox

from interface import estilo
from interface.janela_principal import JanelaPrincipal


def carregar_backend(demo):
    """Escolhe o backend: dados em memoria (--demo) ou o acesso real ao banco.

    Devolve (acesso das OS, acesso das garantias).
    """
    if demo:
        from interface import backend_demo
        return backend_demo, backend_demo
    from backend import garantia_dao, os_dao
    return os_dao, garantia_dao


def main():
    demo = "--demo" in sys.argv[1:]
    estilo.ativar_alta_resolucao()

    try:
        backend, garantias = carregar_backend(demo)
    except Exception as erro:
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror("Erro ao iniciar",
                             f"Nao foi possivel carregar o backend:\n{erro}")
        raiz.destroy()
        return

    raiz = tk.Tk()
    raiz.title("Ordens de Serviço" + (" (demonstração)" if demo else ""))
    estilo.aplicar(raiz)
    raiz.geometry(f"{estilo.px(1100)}x{estilo.px(640)}")
    raiz.minsize(estilo.px(800), estilo.px(500))
    subtitulo = "Manutenção de computadores"
    if demo:
        subtitulo += "  •  modo demonstração (dados em memória)"
    JanelaPrincipal(raiz, backend, subtitulo, garantias=garantias)
    raiz.mainloop()


if __name__ == "__main__":
    main()
