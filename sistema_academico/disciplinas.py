import customtkinter as ctk
from tkinter import messagebox
import random
from database import inserir_disciplina


class TelaDisciplinas(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)

        self.title("Gestao de Disciplinas - Sistema RAD")

        largura, altura = 450, 400
        x = (self.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.winfo_screenheight() // 2) - (altura // 2)
        self.geometry(f"{largura}x{altura}+{x}+{y}")

        self.grab_set()
        self.focus_set()

        ctk.CTkLabel(self, text="CADASTRO DE DISCIPLINA", font=("Roboto", 20, "bold")).pack(pady=20)

        ctk.CTkLabel(self, text="ID da Disciplina (Automatico)", font=("Roboto", 12)).pack(anchor="w", padx=45)
        self.entry_id = ctk.CTkEntry(self, width=360, height=35,
                                     fg_color="#dcdde1",
                                     text_color="#2f3640")
        self.entry_id.pack(pady=(0, 15))

        self.id_gerado = f"DISC-{random.randint(1000, 9999)}"
        self.entry_id.insert(0, self.id_gerado)
        self.entry_id.configure(state="readonly")

        ctk.CTkLabel(self, text="Nome da Disciplina *", font=("Roboto", 12)).pack(anchor="w", padx=45)
        self.entry_nome_disc = ctk.CTkEntry(self, placeholder_text="Ex: Algoritmos e Programacao", width=360, height=35)
        self.entry_nome_disc.pack(pady=(0, 15))

        self.btn_salvar = ctk.CTkButton(self, text="CADASTRAR DISCIPLINA",
                                        command=self.salvar_disciplina,
                                        fg_color="#3498db",
                                        hover_color="#2980b9",
                                        font=("Roboto", 16, "bold"), height=45)
        self.btn_salvar.pack(pady=30, padx=45, fill="x")

    def salvar_disciplina(self):
        nome = self.entry_nome_disc.get().strip()

        if not nome:
            messagebox.showwarning("Campo Vazio", "Por favor, informe o nome da disciplina!")
            return

        dados = {
            "codigo": self.id_gerado,
            "nome": nome
        }

        try:
            inserir_disciplina(dados)
            messagebox.showinfo("Sucesso", f"Disciplina '{nome}' cadastrada com sucesso no banco de dados!")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar no banco de dados:\n{e}")


if __name__ == "__main__":
    root = ctk.CTk()
    root.withdraw()
    app = TelaDisciplinas(root)
    root.mainloop()
