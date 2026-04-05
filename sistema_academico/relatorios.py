import customtkinter as ctk
from tkinter import messagebox, filedialog
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from fpdf import FPDF
import os
import tempfile
from datetime import datetime

from database import (
    contar_registros, alunos_por_cidade, alunos_por_sexo,
    professores_por_grau, cursos_por_carga, listar_alunos,
    listar_cursos, listar_disciplinas, listar_professores
)


class TelaRelatorios(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)

        self.title("Sistema RAD - Relatorios e Graficos")

        largura, altura = 900, 700
        x = (self.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.winfo_screenheight() // 2) - (altura // 2)
        self.geometry(f"{largura}x{altura}+{x}+{y}")

        self.grab_set()
        self.focus_set()

        # Frame superior com botoes
        frame_topo = ctk.CTkFrame(self, fg_color="transparent")
        frame_topo.pack(pady=10, padx=10, fill="x")

        ctk.CTkLabel(frame_topo, text="RELATORIOS E GRAFICOS",
                     font=("Roboto", 22, "bold")).pack(side="left", padx=20)

        btn_pdf = ctk.CTkButton(frame_topo, text="EXPORTAR PDF",
                                command=self.exportar_pdf,
                                fg_color="#e74c3c", hover_color="#c0392b",
                                font=("Roboto", 14, "bold"), width=150)
        btn_pdf.pack(side="right", padx=10)

        # Frame de selecao de grafico
        frame_selecao = ctk.CTkFrame(self, fg_color="transparent")
        frame_selecao.pack(pady=5, padx=10, fill="x")

        ctk.CTkLabel(frame_selecao, text="Tipo de Grafico:",
                     font=("Roboto", 13)).pack(side="left", padx=10)

        self.combo_grafico = ctk.CTkComboBox(
            frame_selecao,
            values=[
                "Resumo Geral (Total de Cadastros)",
                "Alunos por Cidade",
                "Alunos por Sexo",
                "Professores por Grau Academico",
                "Cursos por Carga Horaria"
            ],
            width=350,
            command=self.atualizar_grafico
        )
        self.combo_grafico.set("Resumo Geral (Total de Cadastros)")
        self.combo_grafico.pack(side="left", padx=10)

        btn_atualizar = ctk.CTkButton(frame_selecao, text="Atualizar",
                                      command=lambda: self.atualizar_grafico(self.combo_grafico.get()),
                                      fg_color="#3498db", hover_color="#2980b9",
                                      width=100)
        btn_atualizar.pack(side="left", padx=10)

        # Frame para o grafico
        self.frame_grafico = ctk.CTkFrame(self, fg_color="white", corner_radius=10)
        self.frame_grafico.pack(pady=10, padx=20, fill="both", expand=True)

        # Frame inferior com resumo
        self.frame_resumo = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_resumo.pack(pady=5, padx=10, fill="x")

        self.lbl_resumo = ctk.CTkLabel(self.frame_resumo, text="", font=("Roboto", 12))
        self.lbl_resumo.pack()

        self.canvas_widget = None
        self.fig = None

        # Carregar grafico inicial
        self.atualizar_grafico("Resumo Geral (Total de Cadastros)")

    def limpar_grafico(self):
        if self.canvas_widget:
            self.canvas_widget.get_tk_widget().destroy()
            self.canvas_widget = None
        if self.fig:
            plt.close(self.fig)
            self.fig = None

    def atualizar_grafico(self, escolha):
        self.limpar_grafico()

        self.fig, ax = plt.subplots(figsize=(8, 4.5), dpi=100)
        self.fig.patch.set_facecolor("white")

        cores = ["#3498db", "#2ecc71", "#e74c3c", "#f39c12", "#9b59b6",
                 "#1abc9c", "#e67e22", "#34495e", "#16a085", "#c0392b"]

        if escolha == "Resumo Geral (Total de Cadastros)":
            dados = contar_registros()
            labels = ["Alunos", "Cursos", "Disciplinas", "Professores"]
            valores = [dados["alunos"], dados["cursos"], dados["disciplinas"], dados["professores"]]
            barras = ax.bar(labels, valores, color=cores[:4], edgecolor="white", linewidth=1.5)
            for barra, val in zip(barras, valores):
                ax.text(barra.get_x() + barra.get_width() / 2, barra.get_height() + 0.3,
                        str(val), ha="center", va="bottom", fontweight="bold", fontsize=12)
            ax.set_title("Total de Cadastros por Categoria", fontsize=14, fontweight="bold", pad=15)
            ax.set_ylabel("Quantidade")
            total = sum(valores)
            self.lbl_resumo.configure(text=f"Total geral de registros: {total}")

        elif escolha == "Alunos por Cidade":
            dados = alunos_por_cidade()
            if not dados:
                ax.text(0.5, 0.5, "Nenhum aluno cadastrado", ha="center", va="center",
                        fontsize=14, transform=ax.transAxes)
                self.lbl_resumo.configure(text="Nenhum dado disponivel")
            else:
                cidades = [d[0] if d[0] else "N/A" for d in dados[:10]]
                qtds = [d[1] for d in dados[:10]]
                barras = ax.barh(cidades, qtds, color=cores[:len(cidades)], edgecolor="white")
                for barra, val in zip(barras, qtds):
                    ax.text(barra.get_width() + 0.1, barra.get_y() + barra.get_height() / 2,
                            str(val), ha="left", va="center", fontweight="bold")
                ax.set_title("Alunos por Cidade (Top 10)", fontsize=14, fontweight="bold", pad=15)
                ax.set_xlabel("Quantidade")
                ax.invert_yaxis()
                self.lbl_resumo.configure(text=f"Total de cidades: {len(dados)}")

        elif escolha == "Alunos por Sexo":
            dados = alunos_por_sexo()
            if not dados:
                ax.text(0.5, 0.5, "Nenhum aluno cadastrado", ha="center", va="center",
                        fontsize=14, transform=ax.transAxes)
                self.lbl_resumo.configure(text="Nenhum dado disponivel")
            else:
                labels = [d[0] if d[0] else "N/A" for d in dados]
                valores = [d[1] for d in dados]
                wedges, texts, autotexts = ax.pie(valores, labels=labels, autopct="%1.1f%%",
                                                   colors=cores[:len(labels)],
                                                   startangle=90, textprops={"fontsize": 11})
                for t in autotexts:
                    t.set_fontweight("bold")
                ax.set_title("Distribuicao de Alunos por Sexo", fontsize=14, fontweight="bold", pad=15)
                total = sum(valores)
                self.lbl_resumo.configure(text=f"Total de alunos: {total}")

        elif escolha == "Professores por Grau Academico":
            dados = professores_por_grau()
            if not dados:
                ax.text(0.5, 0.5, "Nenhum professor cadastrado", ha="center", va="center",
                        fontsize=14, transform=ax.transAxes)
                self.lbl_resumo.configure(text="Nenhum dado disponivel")
            else:
                labels = [d[0] for d in dados]
                valores = [d[1] for d in dados]
                wedges, texts, autotexts = ax.pie(valores, labels=labels, autopct="%1.1f%%",
                                                   colors=cores[:len(labels)],
                                                   startangle=90, textprops={"fontsize": 11})
                for t in autotexts:
                    t.set_fontweight("bold")
                ax.set_title("Professores por Grau Academico", fontsize=14, fontweight="bold", pad=15)
                total = sum(valores)
                self.lbl_resumo.configure(text=f"Total de professores com formacao: {total}")

        elif escolha == "Cursos por Carga Horaria":
            dados = cursos_por_carga()
            if not dados:
                ax.text(0.5, 0.5, "Nenhum curso cadastrado", ha="center", va="center",
                        fontsize=14, transform=ax.transAxes)
                self.lbl_resumo.configure(text="Nenhum dado disponivel")
            else:
                nomes = [d[0][:20] for d in dados[:10]]
                cargas = [d[1] if d[1] else 0 for d in dados[:10]]
                barras = ax.bar(nomes, cargas, color=cores[:len(nomes)], edgecolor="white", linewidth=1.5)
                for barra, val in zip(barras, cargas):
                    ax.text(barra.get_x() + barra.get_width() / 2, barra.get_height() + 1,
                            f"{val}h", ha="center", va="bottom", fontweight="bold", fontsize=10)
                ax.set_title("Cursos por Carga Horaria (Top 10)", fontsize=14, fontweight="bold", pad=15)
                ax.set_ylabel("Carga Horaria (h)")
                plt.xticks(rotation=30, ha="right", fontsize=9)
                self.lbl_resumo.configure(text=f"Total de cursos: {len(dados)}")

        self.fig.tight_layout()

        self.canvas_widget = FigureCanvasTkAgg(self.fig, master=self.frame_grafico)
        self.canvas_widget.draw()
        self.canvas_widget.get_tk_widget().pack(fill="both", expand=True)

    def exportar_pdf(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialname=f"relatorio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        if not filepath:
            return

        try:
            pdf = FPDF()
            pdf.set_auto_page_break(auto=True, margin=15)

            # Pagina 1: Capa
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 24)
            pdf.cell(0, 60, "", ln=True)
            pdf.cell(0, 15, "SISTEMA DE GESTAO ACADEMICA", ln=True, align="C")
            pdf.set_font("Helvetica", "", 16)
            pdf.cell(0, 10, "Relatorio Geral", ln=True, align="C")
            pdf.cell(0, 10, f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}", ln=True, align="C")

            # Pagina 2: Resumo
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 18)
            pdf.cell(0, 15, "RESUMO GERAL", ln=True, align="C")
            pdf.ln(10)

            totais = contar_registros()
            pdf.set_font("Helvetica", "", 14)
            pdf.cell(0, 10, f"Total de Alunos: {totais['alunos']}", ln=True)
            pdf.cell(0, 10, f"Total de Cursos: {totais['cursos']}", ln=True)
            pdf.cell(0, 10, f"Total de Disciplinas: {totais['disciplinas']}", ln=True)
            pdf.cell(0, 10, f"Total de Professores: {totais['professores']}", ln=True)
            pdf.ln(5)
            total_geral = sum(totais.values())
            pdf.set_font("Helvetica", "B", 14)
            pdf.cell(0, 10, f"TOTAL GERAL: {total_geral} registros", ln=True)

            # Salvar grafico atual como imagem temporaria
            if self.fig:
                tmp_img = os.path.join(tempfile.gettempdir(), "grafico_temp.png")
                self.fig.savefig(tmp_img, dpi=150, bbox_inches="tight", facecolor="white")
                pdf.add_page()
                pdf.set_font("Helvetica", "B", 18)
                pdf.cell(0, 15, "GRAFICO", ln=True, align="C")
                pdf.ln(5)
                pdf.image(tmp_img, x=15, w=180)
                os.remove(tmp_img)

            # Pagina: Lista de Alunos
            alunos = listar_alunos()
            if alunos:
                pdf.add_page()
                pdf.set_font("Helvetica", "B", 16)
                pdf.cell(0, 12, "LISTA DE ALUNOS", ln=True, align="C")
                pdf.ln(5)
                pdf.set_font("Helvetica", "B", 9)
                pdf.cell(50, 8, "Nome", border=1)
                pdf.cell(30, 8, "CPF", border=1)
                pdf.cell(25, 8, "Sexo", border=1)
                pdf.cell(35, 8, "Telefone", border=1)
                pdf.cell(50, 8, "Cidade", border=1)
                pdf.ln()
                pdf.set_font("Helvetica", "", 8)
                for a in alunos:
                    pdf.cell(50, 7, str(a.get("nome", ""))[:25], border=1)
                    pdf.cell(30, 7, str(a.get("cpf", ""))[:15], border=1)
                    pdf.cell(25, 7, str(a.get("sexo", ""))[:12], border=1)
                    pdf.cell(35, 7, str(a.get("telefone", ""))[:18], border=1)
                    pdf.cell(50, 7, str(a.get("cidade", ""))[:25], border=1)
                    pdf.ln()

            # Pagina: Lista de Cursos
            cursos_list = listar_cursos()
            if cursos_list:
                pdf.add_page()
                pdf.set_font("Helvetica", "B", 16)
                pdf.cell(0, 12, "LISTA DE CURSOS", ln=True, align="C")
                pdf.ln(5)
                pdf.set_font("Helvetica", "B", 10)
                pdf.cell(40, 8, "Codigo", border=1)
                pdf.cell(80, 8, "Nome", border=1)
                pdf.cell(40, 8, "Carga Horaria", border=1)
                pdf.ln()
                pdf.set_font("Helvetica", "", 10)
                for c in cursos_list:
                    pdf.cell(40, 7, str(c.get("codigo", ""))[:20], border=1)
                    pdf.cell(80, 7, str(c.get("nome", ""))[:40], border=1)
                    pdf.cell(40, 7, f"{c.get('carga_horaria', 0)}h", border=1)
                    pdf.ln()

            # Pagina: Lista de Disciplinas
            disc_list = listar_disciplinas()
            if disc_list:
                pdf.add_page()
                pdf.set_font("Helvetica", "B", 16)
                pdf.cell(0, 12, "LISTA DE DISCIPLINAS", ln=True, align="C")
                pdf.ln(5)
                pdf.set_font("Helvetica", "B", 10)
                pdf.cell(50, 8, "Codigo", border=1)
                pdf.cell(100, 8, "Nome", border=1)
                pdf.ln()
                pdf.set_font("Helvetica", "", 10)
                for d in disc_list:
                    pdf.cell(50, 7, str(d.get("codigo", ""))[:25], border=1)
                    pdf.cell(100, 7, str(d.get("nome", ""))[:50], border=1)
                    pdf.ln()

            # Pagina: Lista de Professores
            profs = listar_professores()
            if profs:
                pdf.add_page()
                pdf.set_font("Helvetica", "B", 16)
                pdf.cell(0, 12, "LISTA DE PROFESSORES", ln=True, align="C")
                pdf.ln(5)
                pdf.set_font("Helvetica", "B", 9)
                pdf.cell(45, 8, "Nome", border=1)
                pdf.cell(30, 8, "CPF", border=1)
                pdf.cell(35, 8, "Instituicao", border=1)
                pdf.cell(30, 8, "Grau", border=1)
                pdf.cell(40, 8, "Cidade", border=1)
                pdf.ln()
                pdf.set_font("Helvetica", "", 8)
                for p in profs:
                    pdf.cell(45, 7, str(p.get("nome", ""))[:22], border=1)
                    pdf.cell(30, 7, str(p.get("cpf", ""))[:15], border=1)
                    pdf.cell(35, 7, str(p.get("instituicao", ""))[:18], border=1)
                    pdf.cell(30, 7, str(p.get("grau", ""))[:15], border=1)
                    pdf.cell(40, 7, str(p.get("cidade", ""))[:20], border=1)
                    pdf.ln()

            pdf.output(filepath)
            messagebox.showinfo("Sucesso", f"Relatorio PDF gerado com sucesso!\n\n{filepath}")

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao gerar PDF:\n{e}")

    def destroy(self):
        self.limpar_grafico()
        super().destroy()
