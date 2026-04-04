"""
config.py - Arquivo de Configuracao do Bot Moderador WhatsApp
=============================================================

Aqui voce define TODAS as configuracoes do bot:
- Numero do administrador (seu numero)
- Nome do grupo a ser monitorado
- Lista de palavroes proibidos
- Regras personalizadas
- Intervalo de verificacao

COMO USAR:
1. Altere NUMERO_ADMIN para o seu numero com DDI+DDD (ex: 5511999998888)
2. Altere NOME_GRUPO para o nome exato do seu grupo no WhatsApp
3. Adicione ou remova palavras na lista PALAVROES_PROIBIDOS
4. Adicione suas regras personalizadas em REGRAS_PERSONALIZADAS
"""

# =============================================================
# CONFIGURACAO DO ADMINISTRADOR
# =============================================================

# Seu numero de WhatsApp com DDI (55 = Brasil) + DDD + numero
# Exemplo: "5511999998888"
NUMERO_ADMIN = "5511999998888"

# Nome que aparece no seu perfil do WhatsApp
NOME_ADMIN = "Administrador"

# =============================================================
# CONFIGURACAO DO GRUPO
# =============================================================

# Nome EXATO do grupo que sera monitorado (como aparece no WhatsApp)
NOME_GRUPO = "Minha Comunidade"

# =============================================================
# LISTA DE PALAVROES / PALAVRAS PROIBIDAS
# =============================================================
# Adicione quantas palavras quiser. O bot detecta mesmo com
# variacoes (maiusculas, minusculas, acentos parciais).

PALAVROES_PROIBIDOS = [
    # Palavroes comuns (adicione ou remova conforme necessidade)
    "merda",
    "porra",
    "caralho",
    "puta",
    "fdp",
    "filho da puta",
    "vai se fuder",
    "foda-se",
    "fudido",
    "arrombado",
    "viado",
    "desgraca",
    "corno",
    "vagabundo",
    "vagabunda",
    "piranha",
    "otario",
    "otaria",
    "imbecil",
    "idiota",
    "babaca",
    "bosta",
    "cuzao",
    "pqp",
    "vsf",
    "vtnc",
    "tnc",
    "krl",
    "puta que pariu",
    "vai tomar no cu",
]

# =============================================================
# REGRAS PERSONALIZADAS DO GRUPO
# =============================================================
# Cada regra tem:
#   - "id": identificador unico da regra
#   - "descricao": texto explicativo da regra
#   - "ativa": True (ligada) ou False (desligada)
#   - "tipo": tipo de verificacao
#       * "palavra_proibida" -> verifica palavroes (usa a lista acima)
#       * "foto_perfil" -> verifica se o usuario tem foto de perfil
#       * "link_proibido" -> bloqueia envio de links
#       * "spam_mensagens" -> detecta spam (muitas mensagens rapidas)
#       * "mensagem_muito_longa" -> limita tamanho da mensagem
#       * "palavra_chave" -> bloqueia palavras-chave especificas
#   - "parametros": configuracoes extras da regra (opcional)

REGRAS_PERSONALIZADAS = [
    {
        "id": "R001",
        "descricao": "Proibido enviar palavroes ou linguagem ofensiva",
        "ativa": True,
        "tipo": "palavra_proibida",
        "penalidade": "advertencia",
    },
    {
        "id": "R002",
        "descricao": "Todos os participantes devem ter foto de perfil visivel para todos",
        "ativa": True,
        "tipo": "foto_perfil",
        "penalidade": "advertencia",
    },
    {
        "id": "R003",
        "descricao": "Proibido enviar links externos no grupo",
        "ativa": True,
        "tipo": "link_proibido",
        "penalidade": "advertencia",
        "parametros": {
            # Links permitidos (excecoes) - adicione dominios confiáveis
            "excecoes": ["youtube.com", "google.com"],
        },
    },
    {
        "id": "R004",
        "descricao": "Proibido enviar mais de 5 mensagens em 30 segundos (anti-spam)",
        "ativa": True,
        "tipo": "spam_mensagens",
        "penalidade": "advertencia",
        "parametros": {
            "max_mensagens": 5,
            "intervalo_segundos": 30,
        },
    },
    {
        "id": "R005",
        "descricao": "Mensagens nao podem ter mais de 1000 caracteres",
        "ativa": True,
        "tipo": "mensagem_muito_longa",
        "penalidade": "advertencia",
        "parametros": {
            "max_caracteres": 1000,
        },
    },
]

# =============================================================
# CONFIGURACOES DE PENALIDADE
# =============================================================
# Define o que acontece quando um usuario quebra regras

# Numero maximo de advertencias antes de acao mais severa
MAX_ADVERTENCIAS = 3

# Mensagem enviada ao usuario quando recebe advertencia
MENSAGEM_ADVERTENCIA = (
    "AVISO AUTOMATICO: Voce violou uma regra do grupo.\n"
    "Regra: {regra}\n"
    "Detalhes: {detalhes}\n"
    "Advertencias acumuladas: {total_advertencias}/{max_advertencias}\n\n"
    "Por favor, respeite as regras da comunidade."
)

# Mensagem enviada ao ADMIN quando alguem quebra uma regra
MENSAGEM_NOTIFICACAO_ADMIN = (
    "ALERTA DE INFRACAO\n"
    "========================\n"
    "Grupo: {grupo}\n"
    "Usuario: {usuario}\n"
    "Numero: {numero}\n"
    "Regra violada: [{regra_id}] {regra_descricao}\n"
    "Detalhes: {detalhes}\n"
    "Data/Hora: {data_hora}\n"
    "Total de advertencias: {total_advertencias}/{max_advertencias}\n"
    "========================\n"
    "Status: {status}"
)

# =============================================================
# CONFIGURACOES TECNICAS
# =============================================================

# Intervalo em segundos entre cada verificacao de novas mensagens
INTERVALO_VERIFICACAO = 5

# Tempo maximo (em segundos) para aguardar o QR Code ser escaneado
TEMPO_ESPERA_QRCODE = 180

# Caminho para salvar o arquivo de log das infracoes
ARQUIVO_LOG = "log_infracoes.json"

# Caminho para salvar o registro de advertencias dos usuarios
ARQUIVO_ADVERTENCIAS = "advertencias.json"

# Modo debug - mostra mensagens detalhadas no terminal
MODO_DEBUG = True
