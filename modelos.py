"""
modelos.py - System FPV, versão 1 (passo 3).

Aqui ficam as "classes" do projeto, isto é, os moldes que representam
as coisas do mundo real dentro do programa:

    Peca            -> uma peça do catálogo (ex.: um motor).
    Montagem        -> o drone que o usuário está montando (um
                       conjunto de peças, no máximo uma por categoria).
    ResultadoRegra  -> a resposta de uma regra de compatibilidade
                       (compatível, incompatível ou não verificável).

Este arquivo não conversa com o banco de dados e não usa o terminal.
Ele só define os moldes. Quem lê o banco é o catalogo.py.
"""

from dataclasses import dataclass, field
from typing import Optional

# ---------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------

# Nomes das categorias, exatamente como foram cadastrados no banco.
# Usar constantes evita erro de digitação espalhado pelo código.
CAT_FRAME = "Frame"
CAT_MOTOR = "Motor"
CAT_HELICE = "Hélice"
CAT_ESC = "ESC"
CAT_CONTROLADORA = "Controladora de voo"
CAT_CAMERA = "Câmera FPV"
CAT_VTX = "Transmissor de vídeo (VTX)"
CAT_OCULOS = "Óculos"
CAT_RECEPTOR = "Receptor (RX)"
CAT_RADIO = "Rádio controle (TX)"
CAT_BATERIA = "Bateria"

# Os três resultados possíveis de uma regra.
STATUS_COMPATIVEL = "compativel"
STATUS_INCOMPATIVEL = "incompativel"
STATUS_NAO_VERIFICAVEL = "nao_verificavel"

# Quantas unidades de cada categoria entram num drone. Todas valem 1,
# exceto o motor: um quadricóptero usa 4. O preço do motor no catálogo
# é o de UMA unidade; o da hélice é o do jogo (pacote).
# ATENÇÃO: confira se isso bate com os preços do catálogo.
QUANTIDADE_POR_CATEGORIA = {CAT_MOTOR: 4}


# ---------------------------------------------------------------------
# Funções de apoio
# ---------------------------------------------------------------------

def quantidade_da_categoria(categoria):
    """Devolve quantas unidades da categoria entram em um drone."""
    # .get(chave, padrao) devolve o padrão (1) se a chave não existir.
    return QUANTIDADE_POR_CATEGORIA.get(categoria, 1)


# Símbolo de cada moeda aceita no catálogo.
SIMBOLOS_MOEDA = {"BRL": "R$", "USD": "US$"}


def formatar_preco(valor, moeda="USD"):
    """Transforma 1500.0 em 'R$ 1.500,00' (ou 'US$ 1.500,00')."""
    # Primeiro formata no padrão americano (1,500.00) e depois troca
    # os separadores. O "X" é um caractere temporário para a troca.
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{SIMBOLOS_MOEDA[moeda]} {texto}"


def formatar_custos(custos):
    """Transforma {'BRL': 289.0, 'USD': 12.5} em 'R$ 289,00 + US$ 12,50'.

    Moedas diferentes NUNCA são somadas entre si (isso exigiria câmbio):
    cada moeda aparece com o seu próprio total.
    """
    if not custos:
        return formatar_preco(0.0)
    # Real primeiro, depois dólar.
    ordem = ("BRL", "USD")
    partes = [formatar_preco(custos[m], m) for m in ordem if m in custos]
    return " + ".join(partes)


def formatar_faixa_usd(minimo, maximo):
    """Texto para uma faixa de preço em dólar (ou um preço só)."""
    if minimo is None:
        return ""
    if maximo is None or minimo == maximo:
        return formatar_preco(minimo, "USD")
    return f"{formatar_preco(minimo, 'USD')} a {formatar_preco(maximo, 'USD')}"


# ---------------------------------------------------------------------
# Classe Peca
# ---------------------------------------------------------------------

# O @dataclass é um atalho do Python. Sem ele, teríamos que escrever o
# método __init__ à mão, com uma linha "self.x = x" para cada atributo.
# Com ele, basta listar os atributos (nome: tipo) e o Python cria o
# __init__ sozinho. O "= None" define o valor padrão quando a peça não
# tem aquela especificação.
@dataclass
class Peca:
    """Uma peça do catálogo, com todas as suas especificações."""

    id: int
    categoria: str
    nome: str
    marca: str
    preco: float
    tamanho_polegadas: Optional[float] = None
    padrao_furacao_motor: Optional[str] = None
    padrao_stack: Optional[str] = None
    formato_camera: Optional[str] = None
    celulas_min: Optional[int] = None
    celulas_max: Optional[int] = None
    corrente_a: Optional[float] = None
    kv: Optional[int] = None
    capacidade_mah: Optional[int] = None
    conector: Optional[str] = None
    sistema_video: Optional[str] = None
    protocolo_radio: Optional[str] = None
    # De onde veio o preço. Peças de exemplo ficam sem esses dados.
    fonte_preco: Optional[str] = None
    data_preco: Optional[str] = None   # formato AAAA-MM-DD
    url_fonte: Optional[str] = None
    moeda: str = "USD"                 # "USD" (dólar) ou "BRL" (real)
    observacoes: Optional[str] = None  # avisos sobre a peça

    @property
    def eh_exemplo(self):
        """True se a peça é de exemplo (sem fonte de preço)."""
        # @property permite usar como atributo: peca.eh_exemplo,
        # sem parênteses, embora por trás seja uma função.
        return self.data_preco is None

    def data_preco_br(self):
        """Devolve a data do preço como DD/MM/AAAA (ou texto vazio)."""
        if not self.data_preco:
            return ""
        ano, mes, dia = self.data_preco.split("-")
        return f"{dia}/{mes}/{ano}"

    def especificacoes(self):
        """Devolve um texto curto com as especificações da peça."""
        itens = []

        # Cada "if" só adiciona o item se a peça tiver aquele dado.
        if self.tamanho_polegadas is not None:
            # O formato :g tira o ".0" desnecessário (5.0 vira 5).
            itens.append(f"{self.tamanho_polegadas:g} pol")
        if self.padrao_furacao_motor:
            itens.append(f"furação {self.padrao_furacao_motor}")
        if self.padrao_stack:
            itens.append(f"stack {self.padrao_stack}")
        if self.formato_camera:
            itens.append(f"câmera {self.formato_camera}")
        if self.celulas_min is not None:
            if self.celulas_min == self.celulas_max:
                itens.append(f"{self.celulas_min}S")
            else:
                itens.append(f"{self.celulas_min}S a {self.celulas_max}S")
        if self.corrente_a is not None:
            itens.append(f"{self.corrente_a:g}A")
        if self.kv is not None:
            itens.append(f"{self.kv}KV")
        if self.capacidade_mah is not None:
            itens.append(f"{self.capacidade_mah}mAh")
        if self.conector:
            itens.append(f"conector {self.conector}")
        if self.sistema_video:
            itens.append(f"vídeo {self.sistema_video}")
        if self.protocolo_radio:
            itens.append(f"rádio {self.protocolo_radio}")

        # " | ".join(lista) junta os itens separados por " | ".
        return " | ".join(itens)


# ---------------------------------------------------------------------
# Classe Montagem
# ---------------------------------------------------------------------

class Montagem:
    """O drone em construção: no máximo uma peça por categoria."""

    def __init__(self):
        # Dicionário: a chave é o nome da categoria e o valor é a peça
        # escolhida. O "_" no início do nome é uma convenção do Python:
        # significa "uso interno da classe, não mexa de fora".
        self._pecas = {}

    def adicionar(self, peca):
        """Escolhe uma peça. Se já havia uma da categoria, troca."""
        self._pecas[peca.categoria] = peca

    def remover(self, categoria):
        """Tira a peça da categoria (não dá erro se não houver)."""
        self._pecas.pop(categoria, None)

    def limpar(self):
        """Remove todas as peças."""
        self._pecas.clear()

    def obter(self, categoria):
        """Devolve a peça escolhida da categoria, ou None."""
        return self._pecas.get(categoria)

    def quantidade_de_pecas(self):
        """Quantas categorias já têm peça escolhida."""
        return len(self._pecas)

    def pecas_escolhidas(self):
        """Devolve a lista das peças escolhidas (uma cópia)."""
        return list(self._pecas.values())

    def custos_por_moeda(self):
        """Soma o preço das peças, considerando a quantidade.

        Devolve um dicionário com um total para cada moeda, por
        exemplo {'BRL': 289.0, 'USD': 703.45}. Moedas diferentes não
        são somadas entre si.
        """
        totais = {}
        for peca in self._pecas.values():
            subtotal = peca.preco * quantidade_da_categoria(peca.categoria)
            totais[peca.moeda] = totais.get(peca.moeda, 0.0) + subtotal
        return totais


# ---------------------------------------------------------------------
# Classe ResultadoRegra
# ---------------------------------------------------------------------

@dataclass
class ResultadoRegra:
    """A resposta de uma regra de compatibilidade."""

    numero: int      # número da regra (1 a 9)
    nome: str        # nome curto da regra
    status: str      # um dos três STATUS_...
    mensagem: str    # explicação para o usuário


# ---------------------------------------------------------------------
# Classe DronePronto
# ---------------------------------------------------------------------

@dataclass
class DronePronto:
    """Um drone vendido completo, na configuração de fábrica.

    O preço é do CONJUNTO. Os componentes internos (lista em
    'componentes') são só para consulta e não têm preço próprio.
    """

    id: int
    nome: str
    marca: str
    tipo: str
    sistema_video: str
    receptor_integrado: bool
    protocolos: list              # protocolos de rádio das versões
    bateria_celulas: Optional[int] = None
    bateria_conectores: list = field(default_factory=list)
    bateria_mah_min: Optional[int] = None
    bateria_mah_max: Optional[int] = None
    bateria_recomendada: Optional[str] = None
    bateria_nota: Optional[str] = None
    preco_brl: Optional[float] = None
    preco_usd_min: Optional[float] = None
    preco_usd_max: Optional[float] = None
    fonte_preco: Optional[str] = None
    data_preco: Optional[str] = None
    observacoes: Optional[str] = None
    componentes: list = field(default_factory=list)  # (rótulo, valor)

    def data_preco_br(self):
        """Devolve a data do preço como DD/MM/AAAA (ou texto vazio)."""
        if not self.data_preco:
            return ""
        ano, mes, dia = self.data_preco.split("-")
        return f"{dia}/{mes}/{ano}"

    def preco_brl_texto(self):
        """Preço em reais, ou aviso se não foi confirmado."""
        if self.preco_brl is None:
            return "não confirmado"
        return formatar_preco(self.preco_brl, "BRL")

    def preco_usd_texto(self):
        """Preço (ou faixa) em dólar, ou aviso se não houver."""
        texto = formatar_faixa_usd(self.preco_usd_min, self.preco_usd_max)
        return texto or "não informado"
