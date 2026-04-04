"""
regras.py - Modulo de Gerenciamento de Regras
==============================================

Este modulo carrega, valida e gerencia as regras definidas no config.py.
Ele fornece funcoes para:
- Listar todas as regras ativas
- Verificar se uma regra esta habilitada
- Adicionar/remover regras em tempo de execucao
- Exibir as regras formatadas para o usuario
"""

from config import REGRAS_PERSONALIZADAS, PALAVROES_PROIBIDOS


class GerenciadorRegras:
    """
    Classe responsavel por gerenciar todas as regras do grupo.

    Exemplo de uso:
        gerenciador = GerenciadorRegras()
        regras_ativas = gerenciador.listar_regras_ativas()
        print(regras_ativas)
    """

    def __init__(self):
        """Inicializa o gerenciador carregando as regras do config.py."""
        # Copia as regras para nao alterar o original
        self.regras = list(REGRAS_PERSONALIZADAS)
        self.palavroes = list(PALAVROES_PROIBIDOS)

    def listar_todas_regras(self):
        """
        Retorna TODAS as regras (ativas e inativas).

        Retorno:
            list: Lista de dicionarios com todas as regras.
        """
        return self.regras

    def listar_regras_ativas(self):
        """
        Retorna apenas as regras que estao ATIVAS.

        Retorno:
            list: Lista de dicionarios com regras ativas.
        """
        return [regra for regra in self.regras if regra.get("ativa", False)]

    def buscar_regra_por_id(self, regra_id):
        """
        Busca uma regra especifica pelo seu ID.

        Parametros:
            regra_id (str): ID da regra (ex: "R001")

        Retorno:
            dict ou None: A regra encontrada ou None se nao existir.
        """
        for regra in self.regras:
            if regra["id"] == regra_id:
                return regra
        return None

    def ativar_regra(self, regra_id):
        """
        Ativa uma regra pelo seu ID.

        Parametros:
            regra_id (str): ID da regra a ser ativada.

        Retorno:
            bool: True se ativou com sucesso, False se a regra nao existe.
        """
        regra = self.buscar_regra_por_id(regra_id)
        if regra:
            regra["ativa"] = True
            return True
        return False

    def desativar_regra(self, regra_id):
        """
        Desativa uma regra pelo seu ID.

        Parametros:
            regra_id (str): ID da regra a ser desativada.

        Retorno:
            bool: True se desativou com sucesso, False se nao existe.
        """
        regra = self.buscar_regra_por_id(regra_id)
        if regra:
            regra["ativa"] = False
            return True
        return False

    def adicionar_regra(self, regra_id, descricao, tipo, penalidade="advertencia",
                        parametros=None):
        """
        Adiciona uma nova regra personalizada.

        Parametros:
            regra_id (str): ID unico da nova regra (ex: "R006")
            descricao (str): Descricao da regra
            tipo (str): Tipo de verificacao
            penalidade (str): Tipo de penalidade (padrao: "advertencia")
            parametros (dict): Configuracoes extras (opcional)

        Retorno:
            bool: True se adicionou, False se o ID ja existe.
        """
        # Verifica se o ID ja existe
        if self.buscar_regra_por_id(regra_id):
            return False

        nova_regra = {
            "id": regra_id,
            "descricao": descricao,
            "ativa": True,
            "tipo": tipo,
            "penalidade": penalidade,
        }
        if parametros:
            nova_regra["parametros"] = parametros

        self.regras.append(nova_regra)
        return True

    def remover_regra(self, regra_id):
        """
        Remove uma regra pelo seu ID.

        Parametros:
            regra_id (str): ID da regra a ser removida.

        Retorno:
            bool: True se removeu, False se nao encontrou.
        """
        regra = self.buscar_regra_por_id(regra_id)
        if regra:
            self.regras.remove(regra)
            return True
        return False

    def adicionar_palavrao(self, palavra):
        """
        Adiciona uma nova palavra a lista de palavroes proibidos.

        Parametros:
            palavra (str): Palavra a ser adicionada.
        """
        palavra_lower = palavra.lower().strip()
        if palavra_lower not in self.palavroes:
            self.palavroes.append(palavra_lower)

    def remover_palavrao(self, palavra):
        """
        Remove uma palavra da lista de palavroes proibidos.

        Parametros:
            palavra (str): Palavra a ser removida.

        Retorno:
            bool: True se removeu, False se nao encontrou.
        """
        palavra_lower = palavra.lower().strip()
        if palavra_lower in self.palavroes:
            self.palavroes.remove(palavra_lower)
            return True
        return False

    def formatar_regras_para_exibicao(self):
        """
        Formata todas as regras ativas em um texto legivel
        para enviar no grupo ou exibir na interface.

        Retorno:
            str: Texto formatado com todas as regras.
        """
        texto = "REGRAS DO GRUPO\n"
        texto += "=" * 40 + "\n\n"

        for i, regra in enumerate(self.listar_regras_ativas(), 1):
            texto += f"{i}. [{regra['id']}] {regra['descricao']}\n"
            texto += f"   Penalidade: {regra['penalidade']}\n\n"

        texto += "=" * 40 + "\n"
        texto += "Respeite as regras para manter a harmonia do grupo!"

        return texto
