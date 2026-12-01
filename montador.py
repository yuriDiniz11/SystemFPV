"""
montador.py - System FPV, versão 1 (passo 3).

Programa de terminal do montador de drones. Dois modos:

    python3 montador.py           -> modo interativo (você escolhe as
                                     peças por um menu)
    python3 montador.py --demo    -> modo demonstração (monta três
                                     drones prontos e mostra o resultado)

Antes, rode uma vez: python3 criar_banco.py
"""

import sys

from catalogo import Catalogo
from modelos import (
    STATUS_COMPATIVEL,
    STATUS_INCOMPATIVEL,
    STATUS_NAO_VERIFICAVEL,
    Montagem,
    formatar_preco,
    quantidade_da_categoria,
)
from regras import verificar_montagem

# Marcador mostrado ao lado de cada regra, conforme o resultado.
MARCADORES = {
    STATUS_COMPATIVEL: "[OK]   ",
    STATUS_INCOMPATIVEL: "[ERRO] ",
    STATUS_NAO_VERIFICAVEL: "[?]    ",
}

# Montagens usadas no modo demonstração: (título, nomes das peças).
# Os nomes precisam ser iguais aos cadastrados no banco. As peças com
# "Exemplo" no nome são fictícias; as da iFlight são reais.
DEMONSTRACOES = [
    (
        "Drone 5 polegadas completo (peças reais + exemplos)",
        [
            "iFlight Nazgul Evoque F5X V2 (frame)",
            "iFlight XING2 2207 1855KV (unidade)",
            "Hélice 5pol tripá Exemplo",
            "iFlight BLITZ Mini E55 4 em 1",
            "iFlight BLITZ Mini F7 V1.2",
            "Câmera analógica micro Exemplo",
            "VTX analógico 800mW Exemplo",
            "Óculos analógico Exemplo A",
            "Receptor ExpressLRS Exemplo",
            "Rádio controle ExpressLRS Exemplo",
            "Bateria LiPo 6S 1300mAh XT60 Exemplo",
        ],
    ),
    (
        "Drone com erros de propósito",
        [
            "iFlight Nazgul Evoque F5X V2 (frame)",
            "iFlight XING2 2207 1855KV (unidade)",
            "Hélice 7pol bipá Exemplo",
            "iFlight BLITZ Mini E55 4 em 1",
            "iFlight BLITZ Mini F7 V1.2",
            "VTX analógico 25mW Exemplo",
            "Receptor ExpressLRS Exemplo",
            "Rádio controle Crossfire Exemplo",
            "Bateria LiPo 4S 1500mAh XT60 Exemplo",
        ],
    ),
    (
        "Montagem incompleta (faltam peças para verificar)",
        [
            "iFlight Nazgul Evoque F5X V2 (frame)",
            "iFlight XING2 2207 1855KV (unidade)",
            "Bateria LiPo 6S 1300mAh XT60 Exemplo",
        ],
    ),
]


# ---------------------------------------------------------------------
# Funções de exibição
# ---------------------------------------------------------------------

def mostrar_montagem(catalogo, montagem):
    """Mostra a lista de categorias e a peça escolhida em cada uma."""
    print("\n--- SUA MONTAGEM ---")
    for categoria in catalogo.categorias():
        peca = montagem.obter(categoria)
        if peca is None:
            texto = "(não escolhida)"
        else:
            quantidade = quantidade_da_categoria(categoria)
            prefixo = f"{quantidade}x " if quantidade > 1 else ""
            texto = prefixo + peca.nome
        print(f"{categoria:<28} {texto}")


def mostrar_verificacao(catalogo, montagem):
    """Mostra o custo total e o resultado de cada regra."""
    print("\n--- CUSTO ---")
    print(f"Peças escolhidas: {montagem.quantidade_de_pecas()}")
    print(f"Custo total:      {formatar_preco(montagem.custo_total())}")

    print("\n--- COMPATIBILIDADE ---")
    resultados = verificar_montagem(montagem)

    # Contadores para o resumo no final.
    contagem = {
        STATUS_COMPATIVEL: 0,
        STATUS_INCOMPATIVEL: 0,
        STATUS_NAO_VERIFICAVEL: 0,
    }

    for resultado in resultados:
        contagem[resultado.status] += 1
        marcador = MARCADORES[resultado.status]
        print(f"{marcador}Regra {resultado.numero}: {resultado.nome}")
        print(f"        {resultado.mensagem}")

    print(
        f"\nResumo: {contagem[STATUS_COMPATIVEL]} compatíveis, "
        f"{contagem[STATUS_INCOMPATIVEL]} incompatíveis, "
        f"{contagem[STATUS_NAO_VERIFICAVEL]} não verificáveis."
    )


# ---------------------------------------------------------------------
# Funções de entrada do usuário
# ---------------------------------------------------------------------

def ler_numero(mensagem, maximo):
    """Pede um número de 1 até 'maximo'. Enter vazio devolve None."""
    while True:
        texto = input(mensagem).strip()

        if texto == "":
            return None
        # isdigit() confere se o texto tem só dígitos (sem letras).
        if texto.isdigit() and 1 <= int(texto) <= maximo:
            return int(texto)

        print(f"Digite um número de 1 a {maximo} (ou Enter para voltar).")


def escolher_peca(catalogo, montagem):
    """Pergunta a categoria e depois a peça, e adiciona à montagem."""
    categorias = catalogo.categorias()

    print("\nEscolha a categoria:")
    # enumerate(lista, start=1) devolve pares (número, item) contando
    # a partir de 1.
    for numero, categoria in enumerate(categorias, start=1):
        print(f"  [{numero}] {categoria}")

    indice = ler_numero("Categoria (Enter para voltar): ", len(categorias))
    if indice is None:
        return

    categoria = categorias[indice - 1]
    pecas = catalogo.pecas_da_categoria(categoria)

    print(f"\n{categoria}:")
    for numero, peca in enumerate(pecas, start=1):
        aviso = "  [exemplo]" if peca.eh_exemplo else ""
        print(
            f"  [{numero}] {peca.nome} - "
            f"{formatar_preco(peca.preco)}{aviso}"
        )
        print(f"       {peca.especificacoes()}")

    indice = ler_numero("Peça (Enter para voltar): ", len(pecas))
    if indice is None:
        return

    peca = pecas[indice - 1]
    montagem.adicionar(peca)
    print(f"Escolhida: {peca.nome}")


def remover_peca(catalogo, montagem):
    """Pergunta a categoria e remove a peça escolhida dela."""
    categorias = catalogo.categorias()

    print("\nRemover peça de qual categoria?")
    for numero, categoria in enumerate(categorias, start=1):
        print(f"  [{numero}] {categoria}")

    indice = ler_numero("Categoria (Enter para voltar): ", len(categorias))
    if indice is None:
        return

    montagem.remover(categorias[indice - 1])
    print("Peça removida.")


# ---------------------------------------------------------------------
# Modos de execução
# ---------------------------------------------------------------------

def executar_demonstracao(catalogo):
    """Monta os drones de exemplo e mostra o resultado de cada um."""
    for titulo, nomes in DEMONSTRACOES:
        montagem = Montagem()
        for nome in nomes:
            montagem.adicionar(catalogo.buscar_por_nome(nome))

        print("\n" + "=" * 60)
        print(titulo.upper())
        print("=" * 60)
        mostrar_montagem(catalogo, montagem)
        mostrar_verificacao(catalogo, montagem)


def executar_modo_interativo(catalogo):
    """Menu principal: o usuário monta o drone peça por peça."""
    montagem = Montagem()

    print("=== MONTADOR DE DRONE FPV ===")

    while True:
        mostrar_montagem(catalogo, montagem)

        print("\n[1] Escolher ou trocar uma peça")
        print("[2] Remover uma peça")
        print("[3] Ver compatibilidade e custo total")
        print("[4] Limpar a montagem")
        print("[0] Sair")
        opcao = input("Opção: ").strip()

        if opcao == "1":
            escolher_peca(catalogo, montagem)
        elif opcao == "2":
            remover_peca(catalogo, montagem)
        elif opcao == "3":
            mostrar_verificacao(catalogo, montagem)
        elif opcao == "4":
            montagem.limpar()
            print("Montagem limpa.")
        elif opcao == "0":
            print("Até a próxima!")
            break
        else:
            print("Opção inválida.")


def main():
    """Ponto de entrada: escolhe o modo conforme os argumentos."""
    try:
        catalogo = Catalogo()
    except FileNotFoundError as erro:
        print(erro)
        return

    # sys.argv é a lista do que foi digitado no comando.
    # Ex.: "python3 montador.py --demo" -> ["montador.py", "--demo"]
    try:
        if "--demo" in sys.argv:
            executar_demonstracao(catalogo)
        else:
            executar_modo_interativo(catalogo)
    except (EOFError, KeyboardInterrupt):
        # Ctrl+C ou fim da entrada: encerra sem mostrar erro feio.
        print("\nEncerrando.")


if __name__ == "__main__":
    main()
