"""
consultar_banco.py - System FPV, versão 1 (esqueleto).

Mostra no terminal o que está dentro do banco criado por
criar_banco.py. Serve para "fuçar": ver os dados, entender como as
tabelas se ligam e testar consultas (SELECT).

Como rodar (depois de rodar criar_banco.py):
    python3 consultar_banco.py
"""

import sqlite3
from pathlib import Path

PASTA_DO_PROJETO = Path(__file__).parent
CAMINHO_BANCO = PASTA_DO_PROJETO / "system_fpv.db"


def formatar_preco(valor):
    """Transforma 1500.0 em 'R$ 1.500,00' (padrão brasileiro)."""
    # Primeiro formata no padrão americano (1,500.00) e depois troca
    # os separadores. O "X" é um caractere temporário para a troca.
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def mostrar_resumo(cursor):
    """Mostra quantas peças existem em cada categoria."""
    print("=== PEÇAS POR CATEGORIA ===")

    # JOIN junta duas tabelas usando a ligação entre elas:
    # peca.categoria_id aponta para categoria.id.
    # GROUP BY agrupa as linhas por categoria, e COUNT(*) conta quantas
    # peças há em cada grupo.
    cursor.execute(
        """
        SELECT categoria.nome AS categoria, COUNT(peca.id) AS total
        FROM categoria
        LEFT JOIN peca ON peca.categoria_id = categoria.id
        GROUP BY categoria.id
        ORDER BY categoria.id
        """
    )
    for linha in cursor.fetchall():
        print(f"{linha['categoria']:<30} {linha['total']}")
    print()


def mostrar_catalogo(cursor):
    """Lista todas as peças, agrupadas por categoria."""
    print("=== CATÁLOGO COMPLETO ===")

    cursor.execute(
        """
        SELECT categoria.nome AS categoria, peca.nome, peca.preco
        FROM peca
        JOIN categoria ON categoria.id = peca.categoria_id
        ORDER BY categoria.id, peca.nome
        """
    )

    categoria_atual = None
    for linha in cursor.fetchall():
        # Imprime o título da categoria só quando ela muda.
        if linha["categoria"] != categoria_atual:
            categoria_atual = linha["categoria"]
            print(f"\n[{categoria_atual}]")
        print(f"  {linha['nome']:<42} {formatar_preco(linha['preco'])}")
    print()


def mostrar_por_protocolo(cursor):
    """Mostra quais receptores e rádios usam cada protocolo."""
    print("=== PEÇAS POR PROTOCOLO DE RÁDIO ===")

    cursor.execute(
        """
        SELECT protocolo_radio.nome AS protocolo, peca.nome
        FROM peca
        JOIN protocolo_radio
            ON protocolo_radio.id = peca.protocolo_radio_id
        ORDER BY protocolo_radio.nome, peca.nome
        """
    )
    for linha in cursor.fetchall():
        print(f"{linha['protocolo']:<12} {linha['nome']}")
    print()


def mostrar_exemplo_filtro(cursor):
    """Exemplo de filtro: baterias com conector XT60."""
    print("=== BATERIAS COM CONECTOR XT60 ===")

    # WHERE filtra as linhas. O "?" recebe os valores da tupla.
    cursor.execute(
        """
        SELECT peca.nome, peca.celulas_min AS celulas
        FROM peca
        JOIN categoria ON categoria.id = peca.categoria_id
        WHERE categoria.nome = ? AND peca.conector = ?
        ORDER BY peca.nome
        """,
        ("Bateria", "XT60"),
    )
    for linha in cursor.fetchall():
        print(f"{linha['celulas']}S  {linha['nome']}")
    print()


def main():
    """Abre o banco e mostra as consultas de exemplo."""
    if not CAMINHO_BANCO.exists():
        print("Banco não encontrado. Rode antes: python3 criar_banco.py")
        return

    conexao = sqlite3.connect(CAMINHO_BANCO)
    try:
        # Com Row, podemos acessar as colunas pelo nome
        # (linha["nome"]) em vez de pela posição (linha[0]).
        conexao.row_factory = sqlite3.Row
        cursor = conexao.cursor()

        mostrar_resumo(cursor)
        mostrar_catalogo(cursor)
        mostrar_por_protocolo(cursor)
        mostrar_exemplo_filtro(cursor)
    finally:
        conexao.close()


if __name__ == "__main__":
    main()
