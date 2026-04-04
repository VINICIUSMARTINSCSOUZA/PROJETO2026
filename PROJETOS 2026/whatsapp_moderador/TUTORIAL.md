# TUTORIAL COMPLETO - Bot Moderador de WhatsApp em Python

## Video Explicativo (Transcricao)

### Introducao

Ola! Neste tutorial vou explicar passo a passo como funciona o **Bot Moderador de WhatsApp** que criamos em Python. Este bot foi desenvolvido para automatizar a moderacao de grupos e comunidades no WhatsApp, detectando infracoes e notificando o administrador em tempo real.

---

## 1. O QUE O BOT FAZ?

O bot funciona como um **moderador automatico** para seu grupo de WhatsApp. Ele:

- **Monitora todas as mensagens** do grupo em tempo real
- **Detecta palavroes** e linguagem ofensiva automaticamente
- **Bloqueia links** externos nao autorizados
- **Detecta spam** (muitas mensagens em pouco tempo)
- **Limita o tamanho** das mensagens
- **Verifica foto de perfil** dos participantes
- **Notifica voce (administrador)** por mensagem privada quando alguem comete uma infracao
- **Adverte o usuario** automaticamente
- **Registra tudo** em um arquivo de log para consulta posterior

---

## 2. ESTRUTURA DOS ARQUIVOS

O projeto esta organizado em **5 arquivos**, cada um com uma responsabilidade:

```
whatsapp_moderador/
|
|-- config.py          -> Todas as configuracoes (seu numero, regras, palavroes)
|-- regras.py          -> Gerenciamento das regras (adicionar, remover, ativar)
|-- detector.py        -> Deteccao de infracoes (palavroes, links, spam)
|-- notificador.py     -> Envio de notificacoes (admin e usuario infrator)
|-- bot_moderador.py   -> Script principal que roda o bot
|-- requirements.txt   -> Lista de bibliotecas necessarias
|-- __init__.py        -> Arquivo que marca a pasta como pacote Python
```

### Por que separar em arquivos?
- **Organizacao**: Cada arquivo tem UMA funcao clara
- **Manutencao**: Facil de modificar sem quebrar o resto
- **Reutilizacao**: Voce pode usar os modulos separadamente

---

## 3. COMO INSTALAR

### Passo 1: Instalar o Python
- Baixe em: https://www.python.org/downloads/
- Durante a instalacao, marque a opcao **"Add Python to PATH"**

### Passo 2: Instalar o Google Chrome
- Baixe em: https://www.google.com/chrome/
- O bot usa o Chrome para acessar o WhatsApp Web

### Passo 3: Instalar as dependencias
Abra o terminal (Prompt de Comando) na pasta do projeto e execute:

```bash
pip install -r requirements.txt
```

Isso instalara:
- **selenium**: Biblioteca que controla o navegador automaticamente
- **webdriver-manager**: Gerencia o driver do Chrome automaticamente

---

## 4. COMO CONFIGURAR

### Abra o arquivo `config.py` e altere:

#### Seu numero de administrador:
```python
NUMERO_ADMIN = "5511999998888"  # Coloque SEU numero aqui
```
O formato e: 55 (Brasil) + DDD + Numero

#### Nome do grupo:
```python
NOME_GRUPO = "Minha Comunidade"  # Nome EXATO do seu grupo
```

#### Lista de palavroes:
```python
PALAVROES_PROIBIDOS = [
    "merda",
    "porra",
    # Adicione quantas quiser...
]
```

#### Regras personalizadas:
Cada regra tem um ID, descricao, tipo e pode ser ativada/desativada:
```python
REGRAS_PERSONALIZADAS = [
    {
        "id": "R001",
        "descricao": "Proibido enviar palavroes",
        "ativa": True,    # True = ligada, False = desligada
        "tipo": "palavra_proibida",
        "penalidade": "advertencia",
    },
    # ... mais regras
]
```

---

## 5. COMO EXECUTAR

### Passo 1: Abra o terminal na pasta do projeto
```bash
cd caminho/para/whatsapp_moderador
```

### Passo 2: Execute o bot
```bash
python bot_moderador.py
```

### Passo 3: Escaneie o QR Code
- O Chrome vai abrir automaticamente com o WhatsApp Web
- Abra o WhatsApp no celular
- Va em **Configuracoes > Aparelhos conectados > Conectar aparelho**
- Escaneie o QR Code que aparece na tela

### Passo 4: O bot comeca a monitorar
- Apos o login, o bot abre o grupo automaticamente
- Ele comeca a verificar TODAS as novas mensagens
- Quando detecta uma infracao, age automaticamente

---

## 6. COMO FUNCIONA CADA MODULO (EXPLICACAO DETALHADA)

### 6.1 config.py - O "Cerebro" das Configuracoes

Este arquivo e como o **painel de controle** do bot. Aqui voce define TUDO:

- **NUMERO_ADMIN**: Seu numero. E para la que o bot envia os alertas.
- **NOME_GRUPO**: O grupo que sera monitorado.
- **PALAVROES_PROIBIDOS**: Lista de todas as palavras bloqueadas.
- **REGRAS_PERSONALIZADAS**: Array de regras com ID, descricao e tipo.
- **MAX_ADVERTENCIAS**: Quantas chances o usuario tem antes de acao severa (padrao: 3).
- **MENSAGEM_ADVERTENCIA**: Template da mensagem enviada ao infrator.
- **MENSAGEM_NOTIFICACAO_ADMIN**: Template da mensagem enviada a voce.

### 6.2 regras.py - Gerenciador de Regras

A classe `GerenciadorRegras` permite:

```python
gerenciador = GerenciadorRegras()

# Listar regras ativas
regras = gerenciador.listar_regras_ativas()

# Ativar/desativar uma regra pelo ID
gerenciador.desativar_regra("R003")  # Desativa bloqueio de links
gerenciador.ativar_regra("R003")     # Reativa

# Adicionar nova regra personalizada
gerenciador.adicionar_regra(
    regra_id="R006",
    descricao="Proibido enviar audios longos",
    tipo="palavra_chave"
)

# Adicionar/remover palavroes
gerenciador.adicionar_palavrao("nova_palavra")
gerenciador.remover_palavrao("palavra_existente")

# Exibir regras formatadas (para enviar no grupo)
texto = gerenciador.formatar_regras_para_exibicao()
print(texto)
```

### 6.3 detector.py - Detetive de Infracoes

A classe `DetectorInfracoes` analisa cada mensagem:

```python
detector = DetectorInfracoes()

# Verificar palavrao
resultado = detector.verificar_palavrao("Voce e um idiota!")
# resultado = {"violou": True, "regra_id": "R001", "detalhes": "..."}

# Verificar link proibido
resultado = detector.verificar_link("Acesse http://site-spam.com")
# resultado = {"violou": True, "regra_id": "R003", "detalhes": "..."}

# Verificar spam (mesma pessoa enviando muitas mensagens)
resultado = detector.verificar_spam("5511999998888", max_mensagens=5)

# Verificar tamanho da mensagem
resultado = detector.verificar_tamanho_mensagem(texto_longo, max_caracteres=1000)

# OU verificar TUDO de uma vez:
violacoes = detector.verificar_mensagem_completa(
    mensagem="texto da mensagem",
    numero_usuario="5511999998888",
    regras_ativas=regras_ativas
)
```

**Como funciona a deteccao de palavroes:**
1. O texto e convertido para minusculas
2. Acentos sao removidos (normalizado)
3. Cada palavra da lista e procurada usando regex
4. Se encontrar, retorna a violacao com detalhes

### 6.4 notificador.py - Central de Notificacoes

A classe `Notificador` gerencia todo o processo de notificacao:

```python
notificador = Notificador(driver_whatsapp)

# Processar uma infracao completa (faz TUDO automaticamente):
resultado = notificador.processar_infracao(
    numero_usuario="5511888887777",
    regra_id="R001",
    regra_descricao="Proibido enviar palavroes",
    detalhes="Palavra detectada: idiota"
)
```

O metodo `processar_infracao` faz 4 coisas automaticamente:
1. **Registra** a infracao no arquivo de log (`log_infracoes.json`)
2. **Adiciona** uma advertencia ao usuario (`advertencias.json`)
3. **Notifica o admin** com mensagem privada detalhada
4. **Envia advertencia** ao usuario infrator

**Mensagem que o ADMIN recebe:**
```
ALERTA DE INFRACAO
========================
Grupo: Minha Comunidade
Usuario: 5511888887777
Numero: 5511888887777
Regra violada: [R001] Proibido enviar palavroes
Detalhes: Palavra detectada: idiota
Data/Hora: 04/04/2026 10:30:15
Total de advertencias: 2/3
========================
Status: Advertido
```

### 6.5 bot_moderador.py - O Maestro

Este e o arquivo principal que orquestra tudo:

1. **Inicia o Chrome** com WhatsApp Web
2. **Aguarda o QR Code** ser escaneado
3. **Abre o grupo** configurado
4. Entra em **loop infinito** de monitoramento:
   - A cada X segundos (configuravel), le as novas mensagens
   - Para CADA mensagem nova, roda todas as verificacoes
   - Se encontra violacao, aciona o `Notificador`
   - Continua monitorando ate voce pressionar Ctrl+C

---

## 7. FLUXO DE FUNCIONAMENTO (PASSO A PASSO)

```
[Inicio]
   |
   v
[Chrome abre WhatsApp Web]
   |
   v
[Voce escaneia o QR Code]
   |
   v
[Bot abre o grupo configurado]
   |
   v
[Loop de Monitoramento (repete a cada 5 segundos)]
   |
   +---> [Le mensagens novas do grupo]
   |        |
   |        v
   |     [Para cada mensagem nova:]
   |        |
   |        +---> [Verifica palavroes] ---> Violou? ---> [Notifica Admin]
   |        |                                         |-> [Adverte Usuario]
   |        +---> [Verifica links]    ---> Violou? ---> [Notifica Admin]
   |        |                                         |-> [Adverte Usuario]
   |        +---> [Verifica spam]     ---> Violou? ---> [Notifica Admin]
   |        |                                         |-> [Adverte Usuario]
   |        +---> [Verifica tamanho]  ---> Violou? ---> [Notifica Admin]
   |                                                  |-> [Adverte Usuario]
   |
   +---> [Aguarda intervalo]
   |
   +---> [Repete o loop...]
```

---

## 8. COMO ADICIONAR NOVAS REGRAS

### Exemplo: Bloquear palavra "proibida123"

1. Abra `config.py`
2. Adicione na lista `PALAVROES_PROIBIDOS`:
```python
PALAVROES_PROIBIDOS = [
    # ... palavras existentes ...
    "proibida123",  # Nova palavra adicionada
]
```

### Exemplo: Criar uma regra totalmente nova

1. Abra `config.py`
2. Adicione em `REGRAS_PERSONALIZADAS`:
```python
{
    "id": "R006",
    "descricao": "Proibido mencionar politica no grupo",
    "ativa": True,
    "tipo": "palavra_chave",
    "penalidade": "advertencia",
    "parametros": {
        "palavras_chave": ["politica", "eleicao", "partido"],
    },
},
```

3. No `detector.py`, adicione a logica para o novo tipo no metodo
   `verificar_mensagem_completa`.

---

## 9. ARQUIVOS DE LOG

O bot cria automaticamente 2 arquivos JSON:

### `log_infracoes.json` - Historico de TODAS as infracoes
```json
[
    {
        "numero": "5511888887777",
        "regra_id": "R001",
        "regra_descricao": "Proibido enviar palavroes",
        "detalhes": "Palavra detectada: idiota",
        "data_hora": "04/04/2026 10:30:15",
        "grupo": "Minha Comunidade"
    }
]
```

### `advertencias.json` - Advertencias por usuario
```json
{
    "5511888887777": {
        "total": 2,
        "historico": [
            {
                "regra_id": "R001",
                "detalhes": "Palavra detectada: idiota",
                "data_hora": "04/04/2026 10:30:15"
            }
        ]
    }
}
```

---

## 10. PERGUNTAS FREQUENTES

### O bot funciona 24 horas?
Sim, enquanto o computador estiver ligado e o Chrome aberto com o WhatsApp Web conectado.

### Preciso manter o celular conectado a internet?
Sim, o WhatsApp Web precisa que seu celular esteja online.

### O bot pode ser detectado?
O bot usa o WhatsApp Web oficial, entao aparece como uma sessao web normal na lista de aparelhos conectados.

### Posso monitorar mais de um grupo?
Na versao atual, o bot monitora um grupo por vez. Para monitorar mais grupos, execute multiplas instancias do bot com configuracoes diferentes.

### O que acontece se a internet cair?
O bot tenta se reconectar automaticamente. Se nao conseguir, ele exibe uma mensagem de erro e voce pode reinicia-lo.

### Como parar o bot?
Pressione **Ctrl+C** no terminal onde ele esta rodando.

---

## 11. RESUMO DOS COMANDOS

```bash
# Instalar dependencias
pip install -r requirements.txt

# Executar o bot
python bot_moderador.py

# Parar o bot
Ctrl+C
```

---

## 12. DICAS IMPORTANTES

1. **Teste primeiro** com um grupo de teste antes de usar no grupo principal
2. **Mantenha o Chrome** aberto e visivel (nao minimize)
3. **Nao use** o WhatsApp Web manualmente enquanto o bot esta rodando
4. **Verifique os logs** periodicamente para acompanhar as infracoes
5. **Atualize a lista** de palavroes conforme necessidade
6. **Configure o MAX_ADVERTENCIAS** de acordo com a severidade desejada

---

*Bot Moderador de WhatsApp - Desenvolvido em Python*
*Projeto 2026 - Codigo Livre*
