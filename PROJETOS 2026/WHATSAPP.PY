import tkinter as tk
from tkinter import messagebox, scrolledtext
import threading
import time
import re
import urllib.parse
import sys

# Importações do Selenium
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from webdriver_manager.chrome import ChromeDriverManager
except ImportError:
    print("Erro: Bibliotecas não instaladas. Rode: pip install selenium webdriver-manager")
    sys.exit(1)

def formatar_numero(numero_bruto):
    num_limpo = re.sub(r'\D', '', numero_bruto)
    if len(num_limpo) in [10, 11]:
        return "55" + num_limpo
    elif (len(num_limpo) in [12, 13]) and num_limpo.startswith("55"):
        return num_limpo
    return None

def adicionar_log(texto, cor="black"):
    def _inserir():
        text_relatorio.config(state=tk.NORMAL)
        timestamp = time.strftime("[%H:%M:%S] ")
        text_relatorio.insert(tk.END, timestamp + texto + "\n", cor)
        text_relatorio.see(tk.END)
        text_relatorio.config(state=tk.DISABLED)
    root.after(0, _inserir)

def limpar_campos():
    if messagebox.askyesno("Limpar", "Deseja apagar todos os dados e o relatório?"):
        text_numeros.delete("1.0", tk.END)
        text_mensagem.delete("1.0", tk.END)
        text_relatorio.config(state=tk.NORMAL)
        text_relatorio.delete("1.0", tk.END)
        text_relatorio.config(state=tk.DISABLED)
        lbl_status.config(text="Status: Campos limpos.", fg="gray")

def rotina_de_envio(numeros_validos, mensagem):
    adicionar_log("🔍 Verificando navegador...", "blue")
    
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-notifications")
    
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
    except Exception as e:
        adicionar_log(f"❌ ERRO AO INICIAR CHROME: Verifique sua internet.", "red")
        root.after(0, lambda: btn_enviar.config(state=tk.NORMAL))
        return

    try:
        driver.get("https://web.whatsapp.com")
        adicionar_log("⏳ Aguardando leitura do QR Code...", "orange")
        
        WebDriverWait(driver, 150).until(
            EC.presence_of_element_located((By.ID, "pane-side"))
        )
        adicionar_log("✅ Login detectado!", "green")

        for index, numero in enumerate(numeros_validos):
            adicionar_log(f"Enviando para: {numero} ({index+1}/{len(numeros_validos)})")
            
            msg_codificada = urllib.parse.quote(mensagem)
            link = f"https://web.whatsapp.com/send?phone={numero}&text={msg_codificada}"
            driver.get(link)
            
            try:
                xpath_hibrido = (
                    '//span[@data-icon="send"] | '
                    '//button[@data-testid="compose-btn-send"] | '
                    '//span[@data-testid="send"]'
                )
                
                botao_enviar = WebDriverWait(driver, 45).until(
                    EC.element_to_be_clickable((By.XPATH, xpath_hibrido))
                )
                
                time.sleep(3) 
                botao_enviar.click()
                
                adicionar_log(f"✔️ Sucesso: {numero}", "green")
                time.sleep(5) 
                
            except Exception:
                adicionar_log(f"⚠️ Falha no número {numero}", "red")
                time.sleep(2)

        adicionar_log("🏁 FIM DA OPERAÇÃO.", "blue")
        root.after(0, lambda: messagebox.showinfo("Sucesso", "Disparo concluído!"))
        
    except Exception as e:
        adicionar_log(f"💥 ERRO: {str(e)}", "red")
    
    finally:
        driver.quit()
        root.after(0, lambda: btn_enviar.config(state=tk.NORMAL))
        root.after(0, lambda: lbl_status.config(text="Status: Finalizado", fg="gray"))

def preparar_envio():
    numeros_raw = text_numeros.get("1.0", tk.END).strip().split("\n")
    mensagem = text_mensagem.get("1.0", tk.END).strip()
    
    if not any(n.strip() for n in numeros_raw) or not mensagem:
        messagebox.showwarning("Atenção", "Preencha os campos!")
        return

    numeros_validos = []
    for n in numeros_raw:
        resultado = formatar_numero(n)
        if resultado:
            numeros_validos.append(resultado)

    if not numeros_validos:
        messagebox.showerror("Erro", "Números inválidos.")
        return

    btn_enviar.config(state=tk.DISABLED)
    lbl_status.config(text="Status: Executando...", fg="blue")
    
    thread = threading.Thread(target=rotina_de_envio, args=(numeros_validos, mensagem))
    thread.daemon = True
    thread.start()

# --- INTERFACE ---
root = tk.Tk()
root.title("WhatsApp Automation PRO v3.6")
root.geometry("950x650")

frame_main = tk.Frame(root)
frame_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

# Coluna Esquerda
frame_input = tk.Frame(frame_main, padx=15, pady=10, relief=tk.RIDGE, borderwidth=1)
frame_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

tk.Label(frame_input, text="🚀 DISPARADOR", font=("Arial", 13, "bold")).pack(pady=10)

tk.Label(frame_input, text="Lista de Números:").pack(anchor="w")
text_numeros = tk.Text(frame_input, height=10, width=40)
text_numeros.pack(pady=5)

tk.Label(frame_input, text="Mensagem:").pack(anchor="w")
text_mensagem = tk.Text(frame_input, height=10, width=40)
text_mensagem.pack(pady=5)

btn_enviar = tk.Button(frame_input, text="INICIAR", bg="#25D366", fg="white", font=("Arial", 12, "bold"), command=preparar_envio)
btn_enviar.pack(fill="x", pady=10)

btn_limpar = tk.Button(frame_input, text="LIMPAR", bg="#e74c3c", fg="white", command=limpar_campos)
btn_limpar.pack(fill="x")

lbl_status = tk.Label(frame_input, text="Status: Aguardando...", fg="gray")
lbl_status.pack(pady=10)

# Coluna Direita (Relatório) - CORRIGIDO: marginLeft removido e trocado por padx
frame_log = tk.Frame(frame_main, padx=15, pady=10, bg="white", relief=tk.RIDGE, borderwidth=1)
frame_log.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0)) # Margem à esquerda corrigida

tk.Label(frame_log, text="📊 RELATÓRIO", font=("Arial", 13, "bold"), bg="white").pack(pady=10)

text_relatorio = scrolledtext.ScrolledText(frame_log, height=30, width=50, state=tk.DISABLED)
text_relatorio.pack(pady=5, fill=tk.BOTH, expand=True)

text_relatorio.tag_config("green", foreground="green")
text_relatorio.tag_config("red", foreground="red")
text_relatorio.tag_config("blue", foreground="blue")
text_relatorio.tag_config("orange", foreground="orange")

root.mainloop()
