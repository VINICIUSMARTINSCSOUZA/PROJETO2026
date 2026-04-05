import customtkinter as ctk
from tkinter import messagebox
from database import inserir_curso


class TelaCursos(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)

        self.title("Sistema RAD - Cadastro de Cursos")
        largura, altura = 450, 500
        x = (self.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.winfo_screenheight() // 2) - (altura // 2)
        self.geometry(f"{largura}x{altura}+{x}+{y}")

        self.grab_set()
        self.focus_set()

        ctk.CTkLabel(self, text="CADASTRO DE CURSO", font=("Roboto", 22, "bold")).pack(pady=30)

        ctk.CTkLabel(self, text="Nome do Curso *", font=("Roboto", 12)).pack(anchor="w", padx=45)
        self.entry_nome_curso = ctk.CTkEntry(self, placeholder_text="Ex: Engenharia de Software", width=360, height=35)
        self.entry_nome_curso.pack(pady=(0, 20))

        ctk.CTkLabel(self, text="Carga Horaria (Horas) *", font=("Roboto", 12)).pack(anchor="w", padx=45)
        self.entry_carga = ctk.CTkEntry(self, placeholder_text="Ex: 120", width=360, height=35)
        self.entry_carga.pack(pady=(0, 30))

        self.btn_salvar = ctk.CTkButton(self, text="SALVAR CURSO",
                                        command=self.salvar_curso,
                                        fg_color="#2ecc71", hover_color="#27ae60",
                                        font=("Roboto", 16, "bold"), height=45)
        self.btn_salvar.pack(pady=10, padx=45, fill="x")

        self.btn_cancelar = ctk.CTkButton(self, text="CANCELAR",
                                          command=self.destroy,
                                          fg_color="#e74c3c", hover_color="#c0392b",
                                          font=("Roboto", 14))
        self.btn_cancelar.pack(pady=10, padx=45, fill="x")

    def salvar_curso(self):
        nome = self.entry_nome_curso.get().strip()
        carga = self.entry_carga.get().strip()

        if not nome or not carga:
            messagebox.showwarning("Erro de Cadastro", "Por favor, preencha todos os campos obrigatorios (*)")
            return

        if not carga.isdigit():
            messagebox.showerror("Erro de Formato", "A carga horaria deve conter apenas numeros!")
            return

        dados = {
            "codigo": f"CURSO-{nome[:3].upper()}-{carga}",
            "nome": nome,
            "carga_horaria": int(carga)
        }

        try:
            inserir_curso(dados)
            messagebox.showinfo("Sistema RAD", f"Curso '{nome}' cadastrado com sucesso no banco de dados!")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar no banco de dados:\n{e}")


if __name__ == "__main__":
    root = ctk.CTk()
    root.withdraw()
    app = TelaCursos(root)
    root.mainloop()
