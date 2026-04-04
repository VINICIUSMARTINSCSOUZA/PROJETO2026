"""
detector.py - Modulo de Deteccao de Infracoes
===============================================

Este modulo analisa as mensagens e atividades do grupo para
detectar violacoes das regras estabelecidas no config.py.

Tipos de deteccao:
- Palavroes e linguagem ofensiva
- Links externos proibidos
- Spam de mensagens
- Mensagens muito longas
- Foto de perfil ausente

Cada funcao retorna um dicionario com:
- "violou": True/False (se houve violacao)
- "regra_id": ID da regra violada
- "detalhes": Descricao do que foi detectado
"""

import re
import time
from config import PALAVROES_PROIBIDOS


class DetectorInfracoes:
    """
    Classe responsavel por detectar infracoes nas mensagens do grupo.

    Exemplo de uso:
        detector = DetectorInfracoes()
        resultado = detector.verificar_palavrao("Voce e um idiota!")
        if resultado["violou"]:
            print(f"Infracao detectada: {resultado['detalhes']}")
    """

    def __init__(self, palavroes=None):
        """
        Inicializa o detector com a lista de palavroes proibidos.

        Parametros:
            palavroes (list): Lista customizada de palavroes.
                              Se None, usa a lista do config.py.
        """
        if palavroes is not None:
            self.palavroes = palavroes
        else:
            self.palavroes = list(PALAVROES_PROIBIDOS)

        # Dicionario para rastrear mensagens por usuario (anti-spam)
        # Formato: {"numero_usuario": [timestamp1, timestamp2, ...]}
        self.historico_mensagens = {}

    # =============================================================
    # DETECCAO DE PALAVROES
    # =============================================================

    def verificar_palavrao(self, mensagem):
        """
        Verifica se a mensagem contem palavroes proibidos.

        A funcao normaliza o texto (minusculas, remove acentos parciais)
        e procura correspondencias na lista de palavroes.

        Parametros:
            mensagem (str): Texto da mensagem a ser analisada.

        Retorno:
            dict: {"violou": bool, "regra_id": str, "detalhes": str}
        """
        # Normaliza a mensagem para comparacao
        texto_normalizado = self._normalizar_texto(mensagem)

        # Verifica cada palavrao da lista
        palavroes_encontrados = []
        for palavrao in self.palavroes:
            palavrao_normalizado = self._normalizar_texto(palavrao)
            # Usa regex para encontrar a palavra mesmo no meio de outras
            padrao = re.compile(
                r'\b' + re.escape(palavrao_normalizado) + r'\b',
                re.IGNORECASE
            )
            if padrao.search(texto_normalizado):
                palavroes_encontrados.append(palavrao)

        if palavroes_encontrados:
            return {
                "violou": True,
                "regra_id": "R001",
                "detalhes": (
                    f"Palavras proibidas detectadas: "
                    f"{', '.join(palavroes_encontrados)}"
                ),
            }

        return {"violou": False, "regra_id": "R001", "detalhes": ""}

    # =============================================================
    # DETECCAO DE LINKS PROIBIDOS
    # =============================================================

    def verificar_link(self, mensagem, excecoes=None):
        """
        Verifica se a mensagem contem links externos proibidos.

        Parametros:
            mensagem (str): Texto da mensagem.
            excecoes (list): Lista de dominios permitidos
                             (ex: ["youtube.com", "google.com"]).

        Retorno:
            dict: {"violou": bool, "regra_id": str, "detalhes": str}
        """
        if excecoes is None:
            excecoes = []

        # Padrao regex para detectar URLs
        padrao_url = re.compile(
            r'https?://[^\s]+|www\.[^\s]+|[a-zA-Z0-9-]+\.[a-z]{2,}[^\s]*',
            re.IGNORECASE
        )

        links_encontrados = padrao_url.findall(mensagem)

        if not links_encontrados:
            return {"violou": False, "regra_id": "R003", "detalhes": ""}

        # Verifica se algum link NAO esta nas excecoes
        links_proibidos = []
        for link in links_encontrados:
            link_lower = link.lower()
            permitido = False
            for excecao in excecoes:
                if excecao.lower() in link_lower:
                    permitido = True
                    break
            if not permitido:
                links_proibidos.append(link)

        if links_proibidos:
            return {
                "violou": True,
                "regra_id": "R003",
                "detalhes": (
                    f"Links proibidos detectados: "
                    f"{', '.join(links_proibidos)}"
                ),
            }

        return {"violou": False, "regra_id": "R003", "detalhes": ""}

    # =============================================================
    # DETECCAO DE SPAM
    # =============================================================

    def verificar_spam(self, numero_usuario, max_mensagens=5,
                       intervalo_segundos=30):
        """
        Verifica se um usuario esta enviando mensagens em excesso (spam).

        Parametros:
            numero_usuario (str): Numero do usuario que enviou a mensagem.
            max_mensagens (int): Maximo de mensagens permitidas no intervalo.
            intervalo_segundos (int): Janela de tempo em segundos.

        Retorno:
            dict: {"violou": bool, "regra_id": str, "detalhes": str}
        """
        agora = time.time()

        # Inicializa o historico do usuario se nao existir
        if numero_usuario not in self.historico_mensagens:
            self.historico_mensagens[numero_usuario] = []

        # Adiciona o timestamp da mensagem atual
        self.historico_mensagens[numero_usuario].append(agora)

        # Remove timestamps antigos (fora da janela de tempo)
        limite = agora - intervalo_segundos
        self.historico_mensagens[numero_usuario] = [
            ts for ts in self.historico_mensagens[numero_usuario]
            if ts >= limite
        ]

        # Verifica se excedeu o limite
        total_mensagens = len(self.historico_mensagens[numero_usuario])

        if total_mensagens > max_mensagens:
            return {
                "violou": True,
                "regra_id": "R004",
                "detalhes": (
                    f"Spam detectado: {total_mensagens} mensagens "
                    f"em {intervalo_segundos} segundos "
                    f"(limite: {max_mensagens})"
                ),
            }

        return {"violou": False, "regra_id": "R004", "detalhes": ""}

    # =============================================================
    # DETECCAO DE MENSAGEM LONGA
    # =============================================================

    def verificar_tamanho_mensagem(self, mensagem, max_caracteres=1000):
        """
        Verifica se a mensagem excede o tamanho maximo permitido.

        Parametros:
            mensagem (str): Texto da mensagem.
            max_caracteres (int): Numero maximo de caracteres permitidos.

        Retorno:
            dict: {"violou": bool, "regra_id": str, "detalhes": str}
        """
        tamanho = len(mensagem)

        if tamanho > max_caracteres:
            return {
                "violou": True,
                "regra_id": "R005",
                "detalhes": (
                    f"Mensagem muito longa: {tamanho} caracteres "
                    f"(limite: {max_caracteres})"
                ),
            }

        return {"violou": False, "regra_id": "R005", "detalhes": ""}

    # =============================================================
    # VERIFICACAO COMPLETA (TODAS AS REGRAS DE UMA VEZ)
    # =============================================================

    def verificar_mensagem_completa(self, mensagem, numero_usuario,
                                    regras_ativas=None):
        """
        Executa TODAS as verificacoes em uma mensagem de uma so vez.

        Parametros:
            mensagem (str): Texto da mensagem.
            numero_usuario (str): Numero de quem enviou.
            regras_ativas (list): Lista de regras ativas para verificar.

        Retorno:
            list: Lista de violacoes encontradas (cada uma e um dict).
                  Lista vazia se nao houve violacao.
        """
        violacoes = []

        if regras_ativas is None:
            regras_ativas = []

        for regra in regras_ativas:
            tipo = regra.get("tipo", "")
            parametros = regra.get("parametros", {})

            if tipo == "palavra_proibida":
                resultado = self.verificar_palavrao(mensagem)
                if resultado["violou"]:
                    violacoes.append(resultado)

            elif tipo == "link_proibido":
                excecoes = parametros.get("excecoes", [])
                resultado = self.verificar_link(mensagem, excecoes)
                if resultado["violou"]:
                    violacoes.append(resultado)

            elif tipo == "spam_mensagens":
                max_msg = parametros.get("max_mensagens", 5)
                intervalo = parametros.get("intervalo_segundos", 30)
                resultado = self.verificar_spam(
                    numero_usuario, max_msg, intervalo
                )
                if resultado["violou"]:
                    violacoes.append(resultado)

            elif tipo == "mensagem_muito_longa":
                max_chars = parametros.get("max_caracteres", 1000)
                resultado = self.verificar_tamanho_mensagem(
                    mensagem, max_chars
                )
                if resultado["violou"]:
                    violacoes.append(resultado)

            elif tipo == "foto_perfil":
                # A verificacao de foto de perfil e feita separadamente
                # pelo bot_moderador.py ao verificar os participantes
                # do grupo, nao pela analise de mensagens individuais.
                # Este tipo e tratado no loop de monitoramento.
                pass

        return violacoes

    # =============================================================
    # FUNCOES AUXILIARES
    # =============================================================

    def _normalizar_texto(self, texto):
        """
        Normaliza o texto removendo acentos comuns e convertendo
        para minusculas para facilitar a comparacao.

        Parametros:
            texto (str): Texto a ser normalizado.

        Retorno:
            str: Texto normalizado.
        """
        texto = texto.lower().strip()

        # Substituicoes de acentos comuns em portugues
        substituicoes = {
            "\u00e1": "a", "\u00e0": "a", "\u00e3": "a", "\u00e2": "a",
            "\u00e9": "e", "\u00ea": "e",
            "\u00ed": "i",
            "\u00f3": "o", "\u00f4": "o", "\u00f5": "o",
            "\u00fa": "u", "\u00fc": "u",
            "\u00e7": "c",
        }
        for acentuado, sem_acento in substituicoes.items():
            texto = texto.replace(acentuado, sem_acento)

        return texto

    def limpar_historico_spam(self, numero_usuario=None):
        """
        Limpa o historico de spam de um usuario ou de todos.

        Parametros:
            numero_usuario (str): Numero do usuario para limpar.
                                  Se None, limpa todos.
        """
        if numero_usuario:
            self.historico_mensagens.pop(numero_usuario, None)
        else:
            self.historico_mensagens.clear()
