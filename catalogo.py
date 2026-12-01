"""
catalogo.py - System FPV, versão 1 (passo 3).

A classe Catalogo é a "ponte" entre o banco de dados e o resto do
programa. Ela lê as peças do banco uma única vez, transforma cada linha
em um objeto Peca e guarda tudo na memória. Depois disso, o programa
consulta o Catalogo, sem precisar falar com o banco de novo.
"""

import sqlite3
from pathlib import Path

from modelos import DronePronto, Peca

PASTA_DO_PROJETO = Path(__file__).parent
CAMINHO_BANCO = PASTA_DO_PROJETO / "system_fpv.db"

# Consulta SQL que traz todas as peças já com os nomes (e não só os
# números) da categoria, do sistema de vídeo e do protocolo de rádio.
#
# JOIN        -> só traz peças que têm correspondência na outra tabela
#                (toda peça tem categoria, então JOIN basta).
# LEFT JOIN   -> traz a peça mesmo quando não há correspondência
#                (muitas peças não têm sistema de vídeo nem protocolo).
SQL_LISTAR_PECAS = """
SELECT
    peca.*,
    categoria.nome       AS categoria_nome,
    sistema_video.nome   AS sistema_video_nome,
    protocolo_radio.nome AS protocolo_radio_nome
FROM peca
JOIN categoria
    ON categoria.id = peca.categoria_id
LEFT JOIN sistema_video
    ON sistema_video.id = peca.sistema_video_id
LEFT JOIN protocolo_radio
    ON protocolo_radio.id = peca.protocolo_radio_id
ORDER BY categoria.id, peca.nome
"""


# Consulta SQL dos drones prontos, já com o nome do sistema de vídeo.
SQL_LISTAR_DRONES = """
SELECT
    drone_pronto.*,
    sistema_video.nome AS sistema_video_nome
FROM drone_pronto
JOIN sistema_video
    ON sistema_video.id = drone_pronto.sistema_video_id
ORDER BY drone_pronto.id
"""


class Catalogo:
    """Peças e drones prontos disponíveis, carregados do banco."""

    def __init__(self, caminho_banco=CAMINHO_BANCO):
        # Se o banco não existe, avisamos com uma mensagem clara.
        if not Path(caminho_banco).exists():
            raise FileNotFoundError(
                "Banco não encontrado. Rode antes: python3 criar_banco.py"
            )

        # Duas listas internas (o "_" indica uso interno da classe).
        self._categorias = []
        self._pecas = []
        self._drones = []
        self._carregar(caminho_banco)

    def _carregar(self, caminho_banco):
        """Lê as categorias e as peças do banco para a memória."""
        conexao = sqlite3.connect(caminho_banco)
        # Row permite acessar as colunas pelo nome: linha["nome"].
        conexao.row_factory = sqlite3.Row

        try:
            cursor = conexao.cursor()

            cursor.execute("SELECT nome FROM categoria ORDER BY id")
            self._categorias = [linha["nome"] for linha in cursor]

            cursor.execute(SQL_LISTAR_PECAS)
            for linha in cursor:
                self._pecas.append(self._linha_para_peca(linha))

            self._carregar_drones(conexao)
        finally:
            conexao.close()

    def _carregar_drones(self, conexao):
        """Lê os drones prontos, com protocolos e componentes."""
        # fetchall() traz todas as linhas de uma vez, o que permite
        # usar a mesma conexão para novas consultas dentro do laço.
        for linha in conexao.execute(SQL_LISTAR_DRONES).fetchall():
            drone_id = linha["id"]

            protocolos = [
                p["nome"] for p in conexao.execute(
                    "SELECT protocolo_radio.nome AS nome "
                    "FROM drone_protocolo "
                    "JOIN protocolo_radio ON protocolo_radio.id = "
                    "drone_protocolo.protocolo_radio_id "
                    "WHERE drone_protocolo.drone_id = ? "
                    "ORDER BY protocolo_radio.id",
                    (drone_id,),
                )
            ]
            componentes = [
                (c["rotulo"], c["valor"]) for c in conexao.execute(
                    "SELECT rotulo, valor FROM drone_componente "
                    "WHERE drone_id = ? ORDER BY ordem",
                    (drone_id,),
                )
            ]
            conectores = [
                c.strip()
                for c in (linha["bateria_conectores"] or "").split(",")
                if c.strip()
            ]

            self._drones.append(DronePronto(
                id=drone_id,
                nome=linha["nome"],
                marca=linha["marca"],
                tipo=linha["tipo"],
                sistema_video=linha["sistema_video_nome"],
                receptor_integrado=bool(linha["receptor_integrado"]),
                protocolos=protocolos,
                bateria_celulas=linha["bateria_celulas"],
                bateria_conectores=conectores,
                bateria_mah_min=linha["bateria_mah_min"],
                bateria_mah_max=linha["bateria_mah_max"],
                bateria_recomendada=linha["bateria_recomendada"],
                bateria_nota=linha["bateria_nota"],
                preco_brl=linha["preco_brl"],
                preco_usd_min=linha["preco_usd_min"],
                preco_usd_max=linha["preco_usd_max"],
                fonte_preco=linha["fonte_preco"],
                data_preco=linha["data_preco"],
                observacoes=linha["observacoes"],
                componentes=componentes,
            ))

    @staticmethod
    def _linha_para_peca(linha):
        """Converte uma linha do banco em um objeto Peca."""
        # @staticmethod: função que fica dentro da classe, mas não usa
        # o "self" (não precisa de nada do objeto para funcionar).
        return Peca(
            id=linha["id"],
            categoria=linha["categoria_nome"],
            nome=linha["nome"],
            marca=linha["marca"],
            preco=linha["preco"],
            tamanho_polegadas=linha["tamanho_polegadas"],
            padrao_furacao_motor=linha["padrao_furacao_motor"],
            padrao_stack=linha["padrao_stack"],
            formato_camera=linha["formato_camera"],
            celulas_min=linha["celulas_min"],
            celulas_max=linha["celulas_max"],
            corrente_a=linha["corrente_a"],
            kv=linha["kv"],
            capacidade_mah=linha["capacidade_mah"],
            conector=linha["conector"],
            sistema_video=linha["sistema_video_nome"],
            protocolo_radio=linha["protocolo_radio_nome"],
            fonte_preco=linha["fonte_preco"],
            data_preco=linha["data_preco"],
            url_fonte=linha["url_fonte"],
            moeda=linha["moeda"],
            observacoes=linha["observacoes"],
        )

    def categorias(self):
        """Lista os nomes das categorias, na ordem do banco."""
        # list(...) devolve uma cópia, para que ninguém de fora altere
        # a lista interna sem querer.
        return list(self._categorias)

    def pecas_da_categoria(self, categoria):
        """Lista as peças de uma categoria."""
        return [p for p in self._pecas if p.categoria == categoria]

    def buscar_por_nome(self, nome):
        """Devolve a peça com esse nome exato."""
        for peca in self._pecas:
            if peca.nome == nome:
                return peca
        raise ValueError(f"Peça não encontrada no catálogo: {nome}")

    def buscar_por_id(self, id_peca):
        """Devolve a peça com esse id, ou None se não existir."""
        # Diferente de buscar_por_nome, aqui devolvemos None em vez de
        # dar erro. O id vem do navegador e pode estar errado (ou ter
        # sido alterado à mão na barra de endereço), então o programa
        # precisa lidar com isso com calma.
        for peca in self._pecas:
            if peca.id == id_peca:
                return peca
        return None

    def drones(self):
        """Lista os drones prontos."""
        return list(self._drones)

    def buscar_drone_por_id(self, id_drone):
        """Devolve o drone pronto com esse id, ou None."""
        for drone in self._drones:
            if drone.id == id_drone:
                return drone
        return None
