"""
bot_moderador.py - Bot Principal de Moderacao WhatsApp
======================================================

Este e o arquivo PRINCIPAL do bot. Ele:
1. Abre o WhatsApp Web no navegador
2. Aguarda voce escanear o QR Code
3. Entra no grupo configurado
4. Monitora TODAS as mensagens em tempo real
5. Detecta infracoes automaticamente
6. Notifica o administrador e adverte o usuario

COMO EXECUTAR:
    python bot_moderador.py

PRE-REQUISITOS:
    1. Python 3.8 ou superior instalado
    2. Google Chrome instalado
    3. Instalar dependencias: pip install -r requirements.txt
    4. Configurar o arquivo config.py com seus dados
"""

import os
import re
import sys
import time

# Importacoes do Selenium
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.support.ui import WebDriverWait
    from webdriver_manager.chrome import ChromeDriverManager
except ImportError:
    print("=" * 50)
    print("ERRO: Bibliotecas necessarias nao instaladas!")
    print("Execute: pip install -r requirements.txt")
    print("=" * 50)
    sys.exit(1)

# Importacoes dos modulos do bot
from config import (
    INTERVALO_VERIFICACAO,
    MODO_DEBUG,
    NOME_GRUPO,
    NUMERO_ADMIN,
    TEMPO_ESPERA_QRCODE,
)
from detector import DetectorInfracoes
from notificador import Notificador
from regras import GerenciadorRegras


def imprimir_cabecalho():
    """Exibe o cabecalho do bot no terminal."""
    print()
    print("=" * 60)
    print("   BOT MODERADOR DE WHATSAPP")
    print("   Monitoramento Automatico de Grupos")
    print("=" * 60)
    print(f"   Grupo alvo    : {NOME_GRUPO}")
    print(f"   Admin          : {NUMERO_ADMIN}")
    print(f"   Modo debug     : {'Ativo' if MODO_DEBUG else 'Desativado'}")
    print(f"   Intervalo      : {INTERVALO_VERIFICACAO}s")
    print("=" * 60)
    print()


def iniciar_navegador():
    """
    Inicia o Google Chrome com o WhatsApp Web.

    Retorno:
        WebDriver: Instancia do navegador Chrome configurada.
    """
    print("[1/4] Iniciando o navegador Chrome...")

    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-notifications")
    # Manter os dados do navegador para nao precisar escanear QR toda vez
    chrome_options.add_argument(
        f"--user-data-dir={os.path.join(os.getcwd(), 'chrome_data')}"
    )

    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        print("   Chrome iniciado com sucesso!")
        return driver
    except Exception as e:
        print(f"   ERRO ao iniciar Chrome: {e}")
        print("   Verifique se o Google Chrome esta instalado.")
        sys.exit(1)


def aguardar_login(driver):
    """
    Abre o WhatsApp Web e aguarda o usuario escanear o QR Code.

    Parametros:
        driver: Instancia do WebDriver.
    """
    print("[2/4] Abrindo WhatsApp Web...")
    driver.get("https://web.whatsapp.com")

    print(f"   Escaneie o QR Code no celular (tempo limite: "
          f"{TEMPO_ESPERA_QRCODE}s)")
    print("   Abra WhatsApp > Configuracoes > Aparelhos conectados > "
          "Conectar aparelho")

    try:
        # Aguarda ate que o painel lateral do WhatsApp apareca
        # (indicando que o login foi feito)
        WebDriverWait(driver, TEMPO_ESPERA_QRCODE).until(
            EC.presence_of_element_located((By.ID, "pane-side"))
        )
        print("   Login realizado com sucesso!")
    except Exception:
        print("   ERRO: Tempo esgotado para escanear o QR Code.")
        print("   Reinicie o bot e tente novamente.")
        driver.quit()
        sys.exit(1)


def abrir_grupo(driver, nome_grupo):
    """
    Localiza e abre o grupo especificado no WhatsApp Web.

    Parametros:
        driver: Instancia do WebDriver.
        nome_grupo (str): Nome do grupo a ser aberto.

    Retorno:
        bool: True se o grupo foi aberto com sucesso.
    """
    print(f"[3/4] Procurando o grupo: '{nome_grupo}'...")

    try:
        # Clica na barra de pesquisa
        barra_pesquisa = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located(
                (By.XPATH,
                 '//div[@contenteditable="true"][@data-tab="3"]')
            )
        )
        barra_pesquisa.clear()
        barra_pesquisa.click()
        time.sleep(1)

        # Digita o nome do grupo
        barra_pesquisa.send_keys(nome_grupo)
        time.sleep(2)

        # Clica no grupo encontrado
        grupo_elemento = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH,
                 f'//span[@title="{nome_grupo}"]')
            )
        )
        grupo_elemento.click()
        time.sleep(2)

        print(f"   Grupo '{nome_grupo}' aberto com sucesso!")
        return True

    except Exception as e:
        print(f"   ERRO ao abrir grupo: {e}")
        print(f"   Verifique se o nome '{nome_grupo}' esta correto "
              f"no config.py")
        return False


def _retornar_ao_grupo(driver, nome_grupo):
    """
    Retorna ao grupo monitorado apos o navegador ter saido
    (por exemplo, apos enviar notificacoes privadas).

    Parametros:
        driver: Instancia do WebDriver.
        nome_grupo (str): Nome do grupo a retornar.
    """
    try:
        # Verifica se ainda estamos no grupo verificando o titulo
        try:
            titulo = driver.find_element(
                By.CSS_SELECTOR,
                'header span[title]'
            )
            if titulo.get_attribute("title") == nome_grupo:
                return  # Ja estamos no grupo, nao precisa navegar
        except Exception:
            pass

        # Precisa voltar ao grupo - usa a barra de pesquisa
        barra_pesquisa = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH,
                 '//div[@contenteditable="true"][@data-tab="3"]')
            )
        )
        barra_pesquisa.clear()
        barra_pesquisa.click()
        time.sleep(1)
        barra_pesquisa.send_keys(nome_grupo)
        time.sleep(2)

        grupo_elemento = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH, f'//span[@title="{nome_grupo}"]')
            )
        )
        grupo_elemento.click()
        time.sleep(2)

        if MODO_DEBUG:
            print(f"   Retornou ao grupo '{nome_grupo}'")

    except Exception as e:
        if MODO_DEBUG:
            print(f"   Erro ao retornar ao grupo: {e}")


def extrair_mensagens_novas(driver, ultima_mensagem_id):
    """
    Extrai as mensagens novas do grupo que ainda nao foram processadas.

    Parametros:
        driver: Instancia do WebDriver.
        ultima_mensagem_id (str): ID da ultima mensagem processada.

    Retorno:
        tuple: (lista_de_mensagens, novo_ultimo_id)
               Cada mensagem e um dict com "remetente", "texto", "id".
    """
    mensagens_novas = []

    try:
        # Busca todos os elementos de mensagem no chat
        elementos_msg = driver.find_elements(
            By.CSS_SELECTOR,
            'div.message-in'
        )

        if not elementos_msg:
            return mensagens_novas, ultima_mensagem_id

        # Flag para indicar que passamos da ultima mensagem processada
        encontrou_ultima = ultima_mensagem_id is None

        for elemento in elementos_msg:
            try:
                # Obtem o ID unico da mensagem
                msg_id = elemento.get_attribute("data-id")
                if not msg_id:
                    continue

                # Se ainda nao encontramos a ultima processada, continua
                if not encontrou_ultima:
                    if msg_id == ultima_mensagem_id:
                        encontrou_ultima = True
                    continue

                # Tenta extrair o remetente (nome ou numero)
                remetente = "Desconhecido"
                try:
                    elem_remetente = elemento.find_element(
                        By.CSS_SELECTOR,
                        'span[data-testid="author"]'
                    )
                    remetente = elem_remetente.text
                except Exception:
                    try:
                        elem_remetente = elemento.find_element(
                            By.CSS_SELECTOR,
                            'span.copyable-text'
                        )
                        remetente = elem_remetente.get_attribute(
                            "data-pre-plain-text"
                        )
                        if remetente:
                            # Formato: "[HH:MM, DD/MM/YYYY] Nome:"
                            match = re.search(r'\]\s*(.+?):', remetente)
                            if match:
                                remetente = match.group(1).strip()
                    except Exception:
                        pass

                # Extrai o texto da mensagem
                texto = ""
                try:
                    elem_texto = elemento.find_element(
                        By.CSS_SELECTOR,
                        'span.selectable-text'
                    )
                    texto = elem_texto.text
                except Exception:
                    continue  # Pula mensagens sem texto (midia, etc.)

                if texto:
                    mensagens_novas.append({
                        "id": msg_id,
                        "remetente": remetente,
                        "texto": texto,
                    })

            except Exception:
                continue

        # Atualiza o ultimo ID processado
        if mensagens_novas:
            ultima_mensagem_id = mensagens_novas[-1]["id"]

    except Exception as e:
        if MODO_DEBUG:
            print(f"   Erro ao extrair mensagens: {e}")

    return mensagens_novas, ultima_mensagem_id


def monitorar_grupo(driver, detector, notificador, gerenciador_regras):
    """
    Loop principal de monitoramento do grupo.

    Esta funcao roda CONTINUAMENTE, verificando novas mensagens
    e aplicando as regras a cada intervalo definido no config.py.

    Parametros:
        driver: Instancia do WebDriver.
        detector: Instancia do DetectorInfracoes.
        notificador: Instancia do Notificador.
        gerenciador_regras: Instancia do GerenciadorRegras.
    """
    print("[4/4] Iniciando monitoramento do grupo...")
    print(f"   Verificando a cada {INTERVALO_VERIFICACAO} segundos")
    print("   Pressione Ctrl+C para encerrar o bot")
    print()

    # Obtem as regras ativas
    regras_ativas = gerenciador_regras.listar_regras_ativas()

    print(f"   Regras ativas: {len(regras_ativas)}")
    for regra in regras_ativas:
        print(f"   - [{regra['id']}] {regra['descricao']}")
    print()

    ultima_mensagem_id = None

    # Para ignorar mensagens que ja estavam no grupo antes do bot iniciar,
    # marca a ultima mensagem atual como "ja processada"
    _, ultima_mensagem_id = extrair_mensagens_novas(driver, None)
    if ultima_mensagem_id:
        print("   Mensagens antigas ignoradas. Monitorando apenas novas...")
    print("=" * 60)
    print("   BOT ATIVO - Monitorando o grupo em tempo real...")
    print("=" * 60)
    print()

    while True:
        try:
            # Extrai mensagens novas
            mensagens, ultima_mensagem_id = extrair_mensagens_novas(
                driver, ultima_mensagem_id
            )

            # Processa cada mensagem nova
            for msg in mensagens:
                remetente = msg["remetente"]
                texto = msg["texto"]

                if MODO_DEBUG:
                    print(f"   [MSG] {remetente}: {texto[:50]}...")

                # Executa TODAS as verificacoes de regras na mensagem
                violacoes = detector.verificar_mensagem_completa(
                    mensagem=texto,
                    numero_usuario=remetente,
                    regras_ativas=regras_ativas,
                )

                # Processa cada violacao encontrada
                for violacao in violacoes:
                    regra = gerenciador_regras.buscar_regra_por_id(
                        violacao["regra_id"]
                    )
                    regra_descricao = (
                        regra["descricao"] if regra
                        else "Regra desconhecida"
                    )

                    print(f"   *** INFRACAO DETECTADA ***")
                    print(f"   Usuario: {remetente}")
                    print(f"   Regra: [{violacao['regra_id']}] "
                          f"{regra_descricao}")
                    print(f"   Detalhes: {violacao['detalhes']}")
                    print()

                    # Processa a infracao completa
                    # (log + advertencia + notificacao admin + aviso usuario)
                    resultado = notificador.processar_infracao(
                        numero_usuario=remetente,
                        regra_id=violacao["regra_id"],
                        regra_descricao=regra_descricao,
                        detalhes=violacao["detalhes"],
                    )

                    if resultado["excedeu_limite"]:
                        print(
                            f"   !!! ALERTA: {remetente} excedeu o "
                            f"limite de advertencias !!!"
                        )

            # Apos processar todas as mensagens e enviar notificacoes,
            # o navegador pode ter saido do grupo (ao enviar mensagens
            # privadas ao admin/usuario). Precisamos voltar ao grupo.
            if mensagens:
                _retornar_ao_grupo(driver, NOME_GRUPO)

            # Aguarda antes da proxima verificacao
            time.sleep(INTERVALO_VERIFICACAO)

        except KeyboardInterrupt:
            print()
            print("=" * 60)
            print("   Bot encerrado pelo administrador (Ctrl+C)")
            print("=" * 60)
            break

        except Exception as e:
            print(f"   Erro durante monitoramento: {e}")
            print(f"   Tentando novamente em {INTERVALO_VERIFICACAO}s...")
            time.sleep(INTERVALO_VERIFICACAO)


def main():
    """
    Funcao principal que orquestra todo o funcionamento do bot.

    Fluxo:
    1. Exibe cabecalho
    2. Inicia o navegador Chrome
    3. Aguarda login no WhatsApp Web
    4. Abre o grupo configurado
    5. Inicia o monitoramento continuo
    """
    imprimir_cabecalho()

    # Inicializa os modulos
    gerenciador_regras = GerenciadorRegras()
    detector = DetectorInfracoes(gerenciador_regras.palavroes)

    # Inicia o navegador
    driver = iniciar_navegador()

    try:
        # Aguarda login no WhatsApp Web
        aguardar_login(driver)

        # Inicializa o notificador COM o driver do WhatsApp
        notificador = Notificador(driver)

        # Abre o grupo
        if not abrir_grupo(driver, NOME_GRUPO):
            print("Nao foi possivel abrir o grupo. Encerrando...")
            driver.quit()
            sys.exit(1)

        # Inicia o monitoramento
        monitorar_grupo(driver, detector, notificador, gerenciador_regras)

    except Exception as e:
        print(f"Erro inesperado: {e}")

    finally:
        print("Fechando o navegador...")
        try:
            driver.quit()
        except Exception:
            pass
        print("Bot encerrado.")


# =============================================================
# PONTO DE ENTRADA DO PROGRAMA
# =============================================================

if __name__ == "__main__":
    main()
