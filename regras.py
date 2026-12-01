"""
regras.py - System FPV, versão 1 (passo 3).

As nove regras de compatibilidade do montador. Cada regra é uma função
que recebe uma Montagem e devolve um ResultadoRegra com um destes
resultados:

    compatível       -> as peças escolhidas combinam.
    incompatível     -> há um problema (a mensagem explica qual).
    não verificável  -> faltam peças (ou dados) para conferir a regra.

Uso básico:
    resultados = verificar_montagem(montagem)
"""

from modelos import (
    CAT_BATERIA,
    CAT_CAMERA,
    CAT_CONTROLADORA,
    CAT_ESC,
    CAT_FRAME,
    CAT_HELICE,
    CAT_MOTOR,
    CAT_OCULOS,
    CAT_RADIO,
    CAT_RECEPTOR,
    CAT_VTX,
    STATUS_COMPATIVEL,
    STATUS_INCOMPATIVEL,
    STATUS_NAO_VERIFICAVEL,
    ResultadoRegra,
)


# ---------------------------------------------------------------------
# Funções de apoio (usadas por várias regras)
# ---------------------------------------------------------------------

def _categorias_faltando(montagem, categorias):
    """Lista as categorias (da lista dada) sem peça escolhida."""
    return [c for c in categorias if montagem.obter(c) is None]


def _nao_verificavel(numero, nome, mensagem):
    """Cria um resultado do tipo 'não verificável'."""
    return ResultadoRegra(numero, nome, STATUS_NAO_VERIFICAVEL, mensagem)


def _mensagem_faltando(faltando):
    """Texto padrão que lista o que falta escolher."""
    return "Escolha mais peças para verificar. Faltam: " + (
        ", ".join(faltando) + "."
    )


def _regra_de_igualdade(numero, nome, montagem, categorias, atributo,
                        rotulo, dica=""):
    """Regra genérica: o atributo deve ser IGUAL em todas as peças.

    Serve para as regras em que as peças precisam "falar a mesma
    língua" (mesmo sistema de vídeo, mesmo protocolo, mesmo conector...).

    Parâmetros:
        categorias -> categorias das peças que serão comparadas.
        atributo   -> nome do atributo da Peca a comparar
                      (ex.: "conector").
        rotulo     -> como o atributo aparece nas mensagens
                      (ex.: "conector").
        dica       -> texto extra, mostrado só quando há incompatibilidade.
    """
    # Pega só as peças que já foram escolhidas.
    escolhidas = []
    for categoria in categorias:
        peca = montagem.obter(categoria)
        if peca is not None:
            escolhidas.append(peca)

    # Precisamos de pelo menos duas peças para comparar.
    if len(escolhidas) < 2:
        faltando = _categorias_faltando(montagem, categorias)
        return _nao_verificavel(numero, nome, _mensagem_faltando(faltando))

    # getattr(objeto, "nome") lê o atributo cujo nome está num texto.
    # Ex.: getattr(peca, "conector") é o mesmo que peca.conector.
    valores = {p.categoria: getattr(p, atributo) for p in escolhidas}

    # Se alguma peça não tem o dado, não dá para concluir.
    if any(valor is None for valor in valores.values()):
        return _nao_verificavel(
            numero, nome, f"Há peça sem a informação de {rotulo}."
        )

    # set(...) elimina repetidos: se sobrou 1 valor, todos são iguais.
    if len(set(valores.values())) == 1:
        valor = next(iter(valores.values()))
        return ResultadoRegra(
            numero, nome, STATUS_COMPATIVEL,
            f"Todas usam o mesmo {rotulo}: {valor}.",
        )

    detalhes = "; ".join(f"{cat}: {val}" for cat, val in valores.items())
    mensagem = f"{rotulo.capitalize()} diferente entre as peças ({detalhes})."
    if dica:
        mensagem += " " + dica
    return ResultadoRegra(numero, nome, STATUS_INCOMPATIVEL, mensagem)


# ---------------------------------------------------------------------
# As nove regras
# ---------------------------------------------------------------------

def regra_sistema_de_video(montagem):
    """Regra 1: câmera, VTX e óculos no mesmo sistema de vídeo."""
    return _regra_de_igualdade(
        1, "Mesmo sistema de vídeo", montagem,
        (CAT_CAMERA, CAT_VTX, CAT_OCULOS),
        "sistema_video", "sistema de vídeo",
    )


def regra_protocolo_de_radio(montagem):
    """Regra 2: receptor e rádio no mesmo protocolo."""
    return _regra_de_igualdade(
        2, "Mesmo protocolo de rádio", montagem,
        (CAT_RECEPTOR, CAT_RADIO),
        "protocolo_radio", "protocolo de rádio",
    )


def regra_helice_cabe_no_frame(montagem):
    """Regra 3: a hélice não pode ser maior que o máximo do frame."""
    numero, nome = 3, "Hélice cabe no frame"

    faltando = _categorias_faltando(montagem, (CAT_FRAME, CAT_HELICE))
    if faltando:
        return _nao_verificavel(numero, nome, _mensagem_faltando(faltando))

    frame = montagem.obter(CAT_FRAME)
    helice = montagem.obter(CAT_HELICE)

    if frame.tamanho_polegadas is None or helice.tamanho_polegadas is None:
        return _nao_verificavel(
            numero, nome, "Há peça sem a informação de tamanho."
        )

    if helice.tamanho_polegadas <= frame.tamanho_polegadas:
        mensagem = (
            f"Hélice de {helice.tamanho_polegadas:g} pol cabe no frame "
            f"(máximo {frame.tamanho_polegadas:g} pol)."
        )
        return ResultadoRegra(numero, nome, STATUS_COMPATIVEL, mensagem)

    mensagem = (
        f"Hélice de {helice.tamanho_polegadas:g} pol é maior que o "
        f"máximo do frame ({frame.tamanho_polegadas:g} pol)."
    )
    return ResultadoRegra(numero, nome, STATUS_INCOMPATIVEL, mensagem)


def regra_furacao_do_motor(montagem):
    """Regra 4: motor e frame com o mesmo padrão de furação."""
    return _regra_de_igualdade(
        4, "Furação do motor", montagem,
        (CAT_MOTOR, CAT_FRAME),
        "padrao_furacao_motor", "padrão de furação do motor",
    )


def regra_padrao_do_stack(montagem):
    """Regra 5: controladora, ESC e frame no mesmo padrão de stack."""
    return _regra_de_igualdade(
        5, "Padrão do stack", montagem,
        (CAT_CONTROLADORA, CAT_ESC, CAT_FRAME),
        "padrao_stack", "padrão de stack",
    )


def regra_celulas_da_bateria(montagem):
    """Regra 6: células da bateria dentro da faixa de cada peça."""
    numero, nome = 6, "Células da bateria"

    bateria = montagem.obter(CAT_BATERIA)
    if bateria is None:
        return _nao_verificavel(
            numero, nome, _mensagem_faltando([CAT_BATERIA])
        )

    # Peças que têm limite de células e já foram escolhidas.
    categorias = (CAT_MOTOR, CAT_ESC, CAT_CONTROLADORA, CAT_VTX)
    outras = [montagem.obter(c) for c in categorias]
    outras = [p for p in outras if p is not None]

    if not outras:
        return _nao_verificavel(
            numero, nome,
            "Escolha ao menos uma entre: " + ", ".join(categorias) + ".",
        )

    # A bateria tem um número fixo de células (celulas_min == max).
    celulas = bateria.celulas_min
    if celulas is None:
        return _nao_verificavel(
            numero, nome, "A bateria está sem a informação de células."
        )

    problemas = []
    for peca in outras:
        # Peça sem faixa cadastrada é ignorada.
        if peca.celulas_min is None or peca.celulas_max is None:
            continue
        if not peca.celulas_min <= celulas <= peca.celulas_max:
            problemas.append(
                f"{peca.categoria} aceita de {peca.celulas_min}S "
                f"a {peca.celulas_max}S"
            )

    if not problemas:
        return ResultadoRegra(
            numero, nome, STATUS_COMPATIVEL,
            f"Bateria de {celulas}S está dentro da faixa das peças.",
        )

    mensagem = f"Bateria de {celulas}S não serve: " + "; ".join(problemas)
    return ResultadoRegra(numero, nome, STATUS_INCOMPATIVEL, mensagem + ".")


def regra_corrente_do_esc(montagem):
    """Regra 7: o ESC aguenta a corrente do motor."""
    numero, nome = 7, "Corrente do ESC"

    faltando = _categorias_faltando(montagem, (CAT_ESC, CAT_MOTOR))
    if faltando:
        return _nao_verificavel(numero, nome, _mensagem_faltando(faltando))

    esc = montagem.obter(CAT_ESC)
    motor = montagem.obter(CAT_MOTOR)

    if esc.corrente_a is None or motor.corrente_a is None:
        return _nao_verificavel(
            numero, nome, "Há peça sem a informação de corrente."
        )

    if esc.corrente_a >= motor.corrente_a:
        mensagem = (
            f"ESC de {esc.corrente_a:g}A aguenta o motor "
            f"({motor.corrente_a:g}A)."
        )
        return ResultadoRegra(numero, nome, STATUS_COMPATIVEL, mensagem)

    mensagem = (
        f"ESC de {esc.corrente_a:g}A não aguenta o motor, que pode "
        f"pedir {motor.corrente_a:g}A."
    )
    return ResultadoRegra(numero, nome, STATUS_INCOMPATIVEL, mensagem)


def regra_conector_da_bateria(montagem):
    """Regra 8: bateria e ESC com o mesmo conector."""
    return _regra_de_igualdade(
        8, "Conector da bateria", montagem,
        (CAT_BATERIA, CAT_ESC),
        "conector", "conector",
        dica="Será preciso trocar o conector de um dos lados.",
    )


def regra_formato_da_camera(montagem):
    """Regra 9: câmera e frame com o mesmo formato."""
    return _regra_de_igualdade(
        9, "Formato da câmera", montagem,
        (CAT_CAMERA, CAT_FRAME),
        "formato_camera", "formato da câmera",
    )


# ---------------------------------------------------------------------
# Lista de regras e função principal
# ---------------------------------------------------------------------

# Funções também podem ser guardadas em listas. Para criar uma regra
# nova, basta escrever a função e incluí-la aqui.
REGRAS = [
    regra_sistema_de_video,
    regra_protocolo_de_radio,
    regra_helice_cabe_no_frame,
    regra_furacao_do_motor,
    regra_padrao_do_stack,
    regra_celulas_da_bateria,
    regra_corrente_do_esc,
    regra_conector_da_bateria,
    regra_formato_da_camera,
]


def verificar_montagem(montagem):
    """Roda todas as regras e devolve a lista de resultados."""
    return [regra(montagem) for regra in REGRAS]
