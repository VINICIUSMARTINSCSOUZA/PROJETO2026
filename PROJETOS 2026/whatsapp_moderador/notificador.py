"""
notificador.py - Modulo de Notificacao ao Administrador
========================================================

Este modulo e responsavel por:
- Enviar mensagens de advertencia ao usuario infrator
- Notificar o administrador sobre infracoes no grupo
- Registrar todas as infracoes em um arquivo de log (JSON)
- Gerenciar o historico de advertencias de cada usuario

Todas as notificacoes sao enviadas via WhatsApp Web usando Selenium.
"""

import json
import os
import time
import urllib.parse
from datetime import datetime

from config import (
    ARQUIVO_ADVERTENCIAS,
    ARQUIVO_LOG,
    MAX_ADVERTENCIAS,
    MENSAGEM_ADVERTENCIA,
    MENSAGEM_NOTIFICACAO_ADMIN,
    MODO_DEBUG,
    NOME_GRUPO,
    NUMERO_ADMIN,
)


class Notificador:
    """
    Classe responsavel por enviar notificacoes e gerenciar advertencias.

    Exemplo de uso:
        notificador = Notificador(driver_whatsapp)
        notificador.registrar_infracao("5511999998888", "R001",
                                       "Palavrao detectado")
        notificador.notificar_admin("5511999998888", "R001",
                                    "Palavrao detectado")
    """

    def __init__(self, driver=None):
        """
        Inicializa o notificador.

        Parametros:
            driver: Instancia do Selenium WebDriver conectada ao
                    WhatsApp Web. Se None, opera apenas em modo log.
        """
        self.driver = driver
        self.advertencias = self._carregar_advertencias()
        self.log_infracoes = self._carregar_log()

    # =============================================================
    # GERENCIAMENTO DE ADVERTENCIAS
    # =============================================================

    def _carregar_advertencias(self):
        """
        Carrega o arquivo de advertencias do disco.

        Retorno:
            dict: Dicionario com advertencias por usuario.
                  Formato: {"numero": {"total": int, "historico": [...]}}
        """
        if os.path.exists(ARQUIVO_ADVERTENCIAS):
            try:
                with open(ARQUIVO_ADVERTENCIAS, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}

    def _salvar_advertencias(self):
        """Salva as advertencias no arquivo JSON."""
        try:
            with open(ARQUIVO_ADVERTENCIAS, "w", encoding="utf-8") as f:
                json.dump(self.advertencias, f, ensure_ascii=False, indent=2)
        except IOError as e:
            self._log_debug(f"Erro ao salvar advertencias: {e}")

    def obter_total_advertencias(self, numero_usuario):
        """
        Retorna o total de advertencias de um usuario.

        Parametros:
            numero_usuario (str): Numero do usuario.

        Retorno:
            int: Total de advertencias acumuladas.
        """
        if numero_usuario in self.advertencias:
            return self.advertencias[numero_usuario]["total"]
        return 0

    def adicionar_advertencia(self, numero_usuario, regra_id, detalhes):
        """
        Adiciona uma advertencia ao registro do usuario.

        Parametros:
            numero_usuario (str): Numero do usuario infrator.
            regra_id (str): ID da regra violada.
            detalhes (str): Descricao da infracao.

        Retorno:
            int: Total de advertencias apos a adicao.
        """
        agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        # Cria registro do usuario se nao existir
        if numero_usuario not in self.advertencias:
            self.advertencias[numero_usuario] = {
                "total": 0,
                "historico": [],
            }

        # Adiciona a advertencia
        self.advertencias[numero_usuario]["total"] += 1
        self.advertencias[numero_usuario]["historico"].append({
            "regra_id": regra_id,
            "detalhes": detalhes,
            "data_hora": agora,
        })

        # Salva no arquivo
        self._salvar_advertencias()

        total = self.advertencias[numero_usuario]["total"]
        self._log_debug(
            f"Advertencia #{total} para {numero_usuario}: "
            f"[{regra_id}] {detalhes}"
        )

        return total

    # =============================================================
    # REGISTRO DE INFRACOES (LOG)
    # =============================================================

    def _carregar_log(self):
        """
        Carrega o arquivo de log de infracoes.

        Retorno:
            list: Lista de infracoes registradas.
        """
        if os.path.exists(ARQUIVO_LOG):
            try:
                with open(ARQUIVO_LOG, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []

    def _salvar_log(self):
        """Salva o log de infracoes no arquivo JSON."""
        try:
            with open(ARQUIVO_LOG, "w", encoding="utf-8") as f:
                json.dump(self.log_infracoes, f, ensure_ascii=False, indent=2)
        except IOError as e:
            self._log_debug(f"Erro ao salvar log: {e}")

    def registrar_infracao(self, numero_usuario, regra_id, regra_descricao,
                           detalhes):
        """
        Registra uma infracao no log permanente.

        Parametros:
            numero_usuario (str): Numero do infrator.
            regra_id (str): ID da regra violada.
            regra_descricao (str): Descricao da regra.
            detalhes (str): O que foi detectado.
        """
        agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        registro = {
            "numero": numero_usuario,
            "regra_id": regra_id,
            "regra_descricao": regra_descricao,
            "detalhes": detalhes,
            "data_hora": agora,
            "grupo": NOME_GRUPO,
        }

        self.log_infracoes.append(registro)
        self._salvar_log()

        self._log_debug(
            f"LOG: [{agora}] {numero_usuario} violou [{regra_id}] "
            f"{regra_descricao}"
        )

    # =============================================================
    # ENVIO DE NOTIFICACOES VIA WHATSAPP
    # =============================================================

    def notificar_admin(self, numero_usuario, regra_id, regra_descricao,
                        detalhes):
        """
        Envia uma mensagem privada ao administrador reportando a infracao.

        Parametros:
            numero_usuario (str): Numero do infrator.
            regra_id (str): ID da regra violada.
            regra_descricao (str): Descricao da regra.
            detalhes (str): O que foi detectado.
        """
        total_adv = self.obter_total_advertencias(numero_usuario)
        agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        # Define o status baseado no numero de advertencias
        if total_adv >= MAX_ADVERTENCIAS:
            status = "CRITICO - Excedeu limite de advertencias!"
        elif total_adv >= MAX_ADVERTENCIAS - 1:
            status = "ALERTA - Proxima infracao excede o limite"
        else:
            status = "Advertido"

        # Monta a mensagem usando o template do config.py
        mensagem = MENSAGEM_NOTIFICACAO_ADMIN.format(
            grupo=NOME_GRUPO,
            usuario=numero_usuario,
            numero=numero_usuario,
            regra_id=regra_id,
            regra_descricao=regra_descricao,
            detalhes=detalhes,
            data_hora=agora,
            total_advertencias=total_adv,
            max_advertencias=MAX_ADVERTENCIAS,
            status=status,
        )

        # Envia a mensagem ao admin via WhatsApp Web
        self._enviar_mensagem_whatsapp(NUMERO_ADMIN, mensagem)

        self._log_debug(
            f"NOTIFICACAO enviada ao admin sobre {numero_usuario}"
        )

    def enviar_advertencia_usuario(self, numero_usuario, regra_descricao,
                                   detalhes):
        """
        Envia uma mensagem de advertencia diretamente ao usuario infrator.

        Parametros:
            numero_usuario (str): Numero do usuario.
            regra_descricao (str): Descricao da regra violada.
            detalhes (str): O que foi detectado.
        """
        total_adv = self.obter_total_advertencias(numero_usuario)

        mensagem = MENSAGEM_ADVERTENCIA.format(
            regra=regra_descricao,
            detalhes=detalhes,
            total_advertencias=total_adv,
            max_advertencias=MAX_ADVERTENCIAS,
        )

        self._enviar_mensagem_whatsapp(numero_usuario, mensagem)

        self._log_debug(
            f"ADVERTENCIA enviada para {numero_usuario}: {regra_descricao}"
        )

    def _enviar_mensagem_whatsapp(self, numero_destino, mensagem):
        """
        Envia uma mensagem via WhatsApp Web usando Selenium.

        Parametros:
            numero_destino (str): Numero do destinatario.
            mensagem (str): Texto da mensagem.
        """
        if self.driver is None:
            self._log_debug(
                f"[MODO LOG] Mensagem para {numero_destino}: {mensagem}"
            )
            return

        try:
            # Importa aqui para evitar erro circular
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.support.ui import WebDriverWait

            # Codifica a mensagem para URL
            msg_codificada = urllib.parse.quote(mensagem)
            url = (
                f"https://web.whatsapp.com/send?"
                f"phone={numero_destino}&text={msg_codificada}"
            )

            self.driver.get(url)

            # Espera o botao de enviar aparecer
            xpath_enviar = (
                '//span[@data-icon="send"] | '
                '//button[@data-testid="compose-btn-send"] | '
                '//span[@data-testid="send"]'
            )

            botao = WebDriverWait(self.driver, 30).until(
                EC.element_to_be_clickable((By.XPATH, xpath_enviar))
            )

            time.sleep(2)  # Aguarda a mensagem ser carregada completamente
            botao.click()
            time.sleep(3)  # Aguarda o envio

            self._log_debug(
                f"Mensagem enviada com sucesso para {numero_destino}"
            )

        except Exception as e:
            self._log_debug(
                f"ERRO ao enviar mensagem para {numero_destino}: {e}"
            )

    # =============================================================
    # PROCESSAR INFRACAO COMPLETA
    # =============================================================

    def processar_infracao(self, numero_usuario, regra_id, regra_descricao,
                           detalhes):
        """
        Processa uma infracao completa:
        1. Registra no log
        2. Adiciona advertencia
        3. Notifica o administrador
        4. Envia advertencia ao usuario

        Parametros:
            numero_usuario (str): Numero do infrator.
            regra_id (str): ID da regra violada.
            regra_descricao (str): Descricao da regra.
            detalhes (str): O que foi detectado.

        Retorno:
            dict: Resumo do processamento.
        """
        # 1. Registrar no log
        self.registrar_infracao(
            numero_usuario, regra_id, regra_descricao, detalhes
        )

        # 2. Adicionar advertencia
        total = self.adicionar_advertencia(
            numero_usuario, regra_id, detalhes
        )

        # 3. Notificar o administrador
        self.notificar_admin(
            numero_usuario, regra_id, regra_descricao, detalhes
        )

        # 4. Enviar advertencia ao usuario
        self.enviar_advertencia_usuario(
            numero_usuario, regra_descricao, detalhes
        )

        return {
            "numero": numero_usuario,
            "regra_id": regra_id,
            "total_advertencias": total,
            "excedeu_limite": total >= MAX_ADVERTENCIAS,
        }

    # =============================================================
    # RELATORIOS
    # =============================================================

    def gerar_relatorio_usuario(self, numero_usuario):
        """
        Gera um relatorio completo de um usuario especifico.

        Parametros:
            numero_usuario (str): Numero do usuario.

        Retorno:
            str: Texto formatado com o relatorio.
        """
        if numero_usuario not in self.advertencias:
            return f"Usuario {numero_usuario}: Nenhuma infracao registrada."

        dados = self.advertencias[numero_usuario]
        texto = f"RELATORIO DO USUARIO: {numero_usuario}\n"
        texto += "=" * 40 + "\n"
        texto += f"Total de advertencias: {dados['total']}/{MAX_ADVERTENCIAS}\n\n"

        for i, item in enumerate(dados["historico"], 1):
            texto += f"{i}. [{item['regra_id']}] {item['detalhes']}\n"
            texto += f"   Data: {item['data_hora']}\n\n"

        if dados["total"] >= MAX_ADVERTENCIAS:
            texto += "STATUS: LIMITE DE ADVERTENCIAS EXCEDIDO!\n"
        else:
            restantes = MAX_ADVERTENCIAS - dados["total"]
            texto += f"STATUS: {restantes} advertencia(s) restante(s)\n"

        return texto

    def gerar_relatorio_geral(self):
        """
        Gera um relatorio geral de todas as infracoes do grupo.

        Retorno:
            str: Texto formatado com o relatorio geral.
        """
        if not self.log_infracoes:
            return "Nenhuma infracao registrada ate o momento."

        texto = "RELATORIO GERAL DE INFRACOES\n"
        texto += "=" * 40 + "\n"
        texto += f"Total de infracoes: {len(self.log_infracoes)}\n"
        texto += f"Usuarios com advertencias: {len(self.advertencias)}\n\n"

        for i, registro in enumerate(self.log_infracoes[-20:], 1):
            texto += (
                f"{i}. [{registro['data_hora']}] "
                f"{registro['numero']} -> "
                f"[{registro['regra_id']}] {registro['detalhes']}\n"
            )

        texto += "\n" + "=" * 40

        return texto

    # =============================================================
    # FUNCOES AUXILIARES
    # =============================================================

    def _log_debug(self, mensagem):
        """
        Exibe mensagem de debug no terminal se o modo debug estiver ativo.

        Parametros:
            mensagem (str): Texto para exibir.
        """
        if MODO_DEBUG:
            agora = datetime.now().strftime("%H:%M:%S")
            print(f"[{agora}] {mensagem}")

    def resetar_advertencias_usuario(self, numero_usuario):
        """
        Reseta as advertencias de um usuario especifico.

        Parametros:
            numero_usuario (str): Numero do usuario.

        Retorno:
            bool: True se resetou, False se o usuario nao tinha advertencias.
        """
        if numero_usuario in self.advertencias:
            self.advertencias[numero_usuario] = {
                "total": 0,
                "historico": [],
            }
            self._salvar_advertencias()
            return True
        return False
