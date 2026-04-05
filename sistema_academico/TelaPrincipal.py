import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

from database import criar_tabelas
from alunos import TelaAlunos
from cursos import TelaCursos
from disciplinas import TelaDisciplinas
from professores import TelaProfessores
from relatorios import TelaRelatorios

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class Dashboard(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Inicializar banco de dados
        criar_tabelas()

        self.title("Sistema de Gestao Academica - RAD")
        largura, altura = 850, 550
        x = (self.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.winfo_screenheight() // 2) - (altura // 2)
        self.geometry(f"{largura}x{altura}+{x}+{y}")

        ctk.CTkLabel(self, text="SISTEMA DE GESTAO ACADEMICA",
                     font=("Roboto", 24, "bold")).pack(pady=30)

        self.frame_botoes = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_botoes.pack(expand=True, fill="both", padx=50, pady=20)
        self.frame_botoes.columnconfigure((0, 1), weight=1)

        botoes = [
            ("CADASTRAR ALUNOS", self.abrir_alunos, "#3498db"),
            ("CADASTRAR DISCIPLINAS", self.abrir_disciplinas, "#3498db"),
            ("CADASTRAR PROFESSORES", self.abrir_professores, "#3498db"),
            ("CADASTRAR CURSOS", self.abrir_cursos, "#3498db"),
            ("RELATORIOS E GRAFICOS", self.abrir_relatorios, "#e74c3c"),
            ("EXPORTAR PDF", self.abrir_relatorios_pdf, "#27ae60"),
        ]

        for i, (texto, comando, cor) in enumerate(botoes):
            btn = ctk.CTkButton(self.frame_botoes, text=texto,
                                command=comando,
                                fg_color=cor,
                                hover_color=self._hover_cor(cor),
                                height=55, font=("Roboto", 14, "bold"))
            btn.grid(row=i // 2, column=i % 2, padx=10, pady=10, sticky="ew")

        self.barra_status()
        self.atualizar_relogio()

    def _hover_cor(self, cor):
        mapa = {
            "#3498db": "#2980b9",
            "#e74c3c": "#c0392b",
            "#27ae60": "#1e8449"
        }
        return mapa.get(cor, "#2980b9")

    def barra_status(self):
        self.status_bar = ctk.CTkFrame(self, height=30, corner_radius=0)
        self.status_bar.pack(side="bottom", fill="x")
        self.lbl_usuario = ctk.CTkLabel(self.status_bar, text="Usuario: root", font=("Roboto", 11))
        self.lbl_usuario.pack(side="left", padx=20)
        self.lbl_relogio = ctk.CTkLabel(self.status_bar, text="", font=("Roboto", 11))
        self.lbl_relogio.pack(side="right", padx=20)
        self.lbl_data = ctk.CTkLabel(self.status_bar, text="", font=("Roboto", 11))
        self.lbl_data.pack(side="right", padx=20)

    def atualizar_relogio(self):
        agora = datetime.now()
        self.lbl_data.configure(text=agora.strftime("%d/%m/%Y"))
        self.lbl_relogio.configure(text=agora.strftime("%H:%M:%S"))
        self.after(1000, self.atualizar_relogio)

    def abrir_alunos(self):
        TelaAlunos(self)

    def abrir_disciplinas(self):
        TelaDisciplinas(self)

    def abrir_professores(self):
        TelaProfessores(self)

    def abrir_cursos(self):
        TelaCursos(self)

    def abrir_relatorios(self):
        TelaRelatorios(self)

    def abrir_relatorios_pdf(self):
        tela = TelaRelatorios(self)
        tela.after(500, tela.exportar_pdf)


if __name__ == "__main__":
    app = Dashboard()
    app.mainloop()
