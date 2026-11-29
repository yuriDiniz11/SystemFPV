"""
criar_banco.py - System FPV, versão 1 (esqueleto).

O que este script faz:
    1. Apaga o banco antigo (se existir) para começar sempre do zero.
    2. Cria as tabelas do banco de dados (a "estrutura").
    3. Cadastra os dados fixos: categorias, sistemas de vídeo e
       protocolos de rádio.
    4. Cadastra 25 peças de EXEMPLO para podermos testar o montador.

Como rodar (dentro da pasta do projeto):
    python3 criar_banco.py

Resultado: aparece o arquivo "system_fpv.db" na mesma pasta.

ATENÇÃO: os nomes, as especificações e os preços das peças abaixo são
dados de exemplo. Revise com o seu conhecimento de FPV e corrija o que
for necessário. Os dados fixos e as peças ficam em listas no meio do
arquivo, então é fácil editar.
"""

import sqlite3
from pathlib import Path

# ---------------------------------------------------------------------
# Configurações
# ---------------------------------------------------------------------

# Path(__file__).parent é a pasta onde este arquivo está salvo.
# Assim o banco é criado ao lado do script, não importa de onde você
# execute o comando.
PASTA_DO_PROJETO = Path(__file__).parent
CAMINHO_BANCO = PASTA_DO_PROJETO / "system_fpv.db"

# ---------------------------------------------------------------------
# Estrutura do banco (SQL)
# ---------------------------------------------------------------------
# SQL é a linguagem usada para conversar com o banco de dados.
# CREATE TABLE cria uma tabela. Cada linha dentro dos parênteses é uma
# coluna: nome, tipo e regras.
#
# Regras usadas abaixo:
#   PRIMARY KEY AUTOINCREMENT -> identificador único, gerado sozinho.
#   NOT NULL                  -> a coluna não pode ficar vazia.
#   UNIQUE                    -> não pode haver dois valores iguais.
#   CHECK (...)               -> o valor precisa respeitar a condição.
#   FOREIGN KEY ... REFERENCES -> a coluna aponta para o id de outra
#                                 tabela (é a "ligação" entre tabelas).

SQL_CRIAR_TABELAS = """
-- Tipos de peça: Frame, Motor, ESC, etc.
CREATE TABLE categoria (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE
);

-- Sistemas de vídeo: Analógico (v1). Digitais entram depois.
CREATE TABLE sistema_video (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    nome      TEXT NOT NULL UNIQUE,
    descricao TEXT
);

-- Protocolos de rádio: ExpressLRS e Crossfire (v1).
CREATE TABLE protocolo_radio (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    nome      TEXT NOT NULL UNIQUE,
    descricao TEXT
);

-- Tabela principal: todas as peças ficam aqui.
-- As colunas depois de "preco" são as especificações. Cada categoria
-- usa só as que fazem sentido para ela; as outras ficam vazias (NULL).
CREATE TABLE peca (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    categoria_id         INTEGER NOT NULL,
    nome                 TEXT NOT NULL UNIQUE,
    marca                TEXT NOT NULL,
    preco                REAL NOT NULL CHECK (preco >= 0),

    -- Frame: tamanho máximo de hélice. Hélice: tamanho dela.
    tamanho_polegadas    REAL,
    -- Frame e Motor: distância entre os furos do motor (ex.: 16x16).
    padrao_furacao_motor TEXT,
    -- Frame, ESC e Controladora: padrão de montagem do "stack".
    padrao_stack         TEXT,
    -- Frame e Câmera: formato da câmera (nano, micro).
    formato_camera       TEXT,
    -- Motor, ESC, Controladora, VTX, Bateria: faixa de células (S).
    celulas_min          INTEGER,
    celulas_max          INTEGER,
    -- ESC: corrente contínua por motor. Motor: corrente máxima usada.
    corrente_a           REAL,
    -- Motor: KV (rotações por volt).
    kv                   INTEGER,
    -- Bateria: capacidade em mAh.
    capacidade_mah       INTEGER,
    -- Bateria e ESC: tipo de conector (XT60, XT30).
    conector             TEXT,
    -- Câmera, VTX e Óculos: a qual sistema de vídeo pertencem.
    sistema_video_id     INTEGER,
    -- Receptor e Rádio: qual protocolo usam.
    protocolo_radio_id   INTEGER,

    CHECK (celulas_min IS NULL OR celulas_max IS NULL
           OR celulas_min <= celulas_max),
    FOREIGN KEY (categoria_id)       REFERENCES categoria (id),
    FOREIGN KEY (sistema_video_id)   REFERENCES sistema_video (id),
    FOREIGN KEY (protocolo_radio_id) REFERENCES protocolo_radio (id)
);
"""

# ---------------------------------------------------------------------
# Dados fixos
# ---------------------------------------------------------------------

CATEGORIAS = [
    "Frame",
    "Motor",
    "Hélice",
    "ESC",
    "Controladora de voo",
    "Câmera FPV",
    "Transmissor de vídeo (VTX)",
    "Óculos",
    "Receptor (RX)",
    "Rádio controle (TX)",
    "Bateria",
]

# Cada item é uma tupla: (nome, descrição).
# Para adicionar um sistema de vídeo no futuro, basta incluir uma
# linha aqui (ou inserir direto no banco). Nenhum código muda.
SISTEMAS_VIDEO = [
    ("Analógico", "Vídeo analógico 5.8 GHz, o mais simples e barato."),
]

PROTOCOLOS_RADIO = [
    ("ExpressLRS", "Protocolo open source, muito popular e acessível."),
    ("Crossfire", "Protocolo da TBS, conhecido pelo longo alcance."),
]

# ---------------------------------------------------------------------
# Peças de exemplo
# ---------------------------------------------------------------------
# Cada peça é um dicionário. As chaves "categoria", "nome", "marca" e
# "preco" são obrigatórias. As demais dependem do tipo de peça.
# Preços em reais, valores fictícios só para teste.
#
# Algumas peças foram colocadas de propósito para NÃO combinarem entre
# si (ex.: hélice de 7 polegadas, bateria com conector diferente do
# ESC). Assim, o montador poderá mostrar avisos de incompatibilidade.

PECAS_EXEMPLO = [
    # --- Frames ---
    {"categoria": "Frame", "nome": "Frame 5pol Exemplo A",
     "marca": "Marca Exemplo", "preco": 280.00,
     "tamanho_polegadas": 5, "padrao_furacao_motor": "16x16",
     "padrao_stack": "30.5x30.5", "formato_camera": "micro"},
    {"categoria": "Frame", "nome": "Frame 3pol Exemplo B",
     "marca": "Marca Exemplo", "preco": 190.00,
     "tamanho_polegadas": 3, "padrao_furacao_motor": "12x12",
     "padrao_stack": "20x20", "formato_camera": "nano"},

    # --- Motores ---
    {"categoria": "Motor", "nome": "Motor 2207 1960KV Exemplo",
     "marca": "Marca Exemplo", "preco": 150.00,
     "padrao_furacao_motor": "16x16", "kv": 1960,
     "celulas_min": 4, "celulas_max": 6, "corrente_a": 38},
    {"categoria": "Motor", "nome": "Motor 1507 3600KV Exemplo",
     "marca": "Marca Exemplo", "preco": 110.00,
     "padrao_furacao_motor": "12x12", "kv": 3600,
     "celulas_min": 3, "celulas_max": 4, "corrente_a": 18},

    # --- Hélices ---
    {"categoria": "Hélice", "nome": "Hélice 5pol tripá Exemplo",
     "marca": "Marca Exemplo", "preco": 25.00, "tamanho_polegadas": 5},
    {"categoria": "Hélice", "nome": "Hélice 3pol tripá Exemplo",
     "marca": "Marca Exemplo", "preco": 18.00, "tamanho_polegadas": 3},
    {"categoria": "Hélice", "nome": "Hélice 7pol bipá Exemplo",
     "marca": "Marca Exemplo", "preco": 35.00, "tamanho_polegadas": 7},

    # --- ESCs ---
    {"categoria": "ESC", "nome": "ESC 4 em 1 50A 30.5 Exemplo",
     "marca": "Marca Exemplo", "preco": 420.00,
     "padrao_stack": "30.5x30.5", "celulas_min": 3, "celulas_max": 6,
     "corrente_a": 50, "conector": "XT60"},
    {"categoria": "ESC", "nome": "ESC 4 em 1 25A 20x20 Exemplo",
     "marca": "Marca Exemplo", "preco": 260.00,
     "padrao_stack": "20x20", "celulas_min": 2, "celulas_max": 4,
     "corrente_a": 25, "conector": "XT30"},

    # --- Controladoras de voo ---
    {"categoria": "Controladora de voo", "nome": "Controladora F7 30.5 Exemplo",
     "marca": "Marca Exemplo", "preco": 380.00,
     "padrao_stack": "30.5x30.5", "celulas_min": 3, "celulas_max": 6},
    {"categoria": "Controladora de voo", "nome": "Controladora F4 20x20 Exemplo",
     "marca": "Marca Exemplo", "preco": 240.00,
     "padrao_stack": "20x20", "celulas_min": 2, "celulas_max": 4},

    # --- Câmeras (todas analógicas na v1) ---
    {"categoria": "Câmera FPV", "nome": "Câmera analógica micro Exemplo",
     "marca": "Marca Exemplo", "preco": 120.00,
     "formato_camera": "micro", "sistema_video": "Analógico"},
    {"categoria": "Câmera FPV", "nome": "Câmera analógica nano Exemplo",
     "marca": "Marca Exemplo", "preco": 105.00,
     "formato_camera": "nano", "sistema_video": "Analógico"},

    # --- VTX ---
    {"categoria": "Transmissor de vídeo (VTX)",
     "nome": "VTX analógico 800mW Exemplo",
     "marca": "Marca Exemplo", "preco": 190.00,
     "celulas_min": 3, "celulas_max": 6, "sistema_video": "Analógico"},
    {"categoria": "Transmissor de vídeo (VTX)",
     "nome": "VTX analógico 25mW Exemplo",
     "marca": "Marca Exemplo", "preco": 90.00,
     "celulas_min": 2, "celulas_max": 4, "sistema_video": "Analógico"},

    # --- Óculos ---
    {"categoria": "Óculos", "nome": "Óculos analógico Exemplo A",
     "marca": "Marca Exemplo", "preco": 650.00,
     "sistema_video": "Analógico"},
    {"categoria": "Óculos", "nome": "Óculos analógico Exemplo B",
     "marca": "Marca Exemplo", "preco": 420.00,
     "sistema_video": "Analógico"},

    # --- Receptores ---
    {"categoria": "Receptor (RX)", "nome": "Receptor ExpressLRS Exemplo",
     "marca": "Marca Exemplo", "preco": 80.00,
     "protocolo_radio": "ExpressLRS"},
    {"categoria": "Receptor (RX)", "nome": "Receptor Crossfire Exemplo",
     "marca": "Marca Exemplo", "preco": 220.00,
     "protocolo_radio": "Crossfire"},

    # --- Rádios controle ---
    {"categoria": "Rádio controle (TX)",
     "nome": "Rádio controle ExpressLRS Exemplo",
     "marca": "Marca Exemplo", "preco": 900.00,
     "protocolo_radio": "ExpressLRS"},
    {"categoria": "Rádio controle (TX)",
     "nome": "Rádio controle Crossfire Exemplo",
     "marca": "Marca Exemplo", "preco": 1500.00,
     "protocolo_radio": "Crossfire"},

    # --- Baterias ---
    {"categoria": "Bateria", "nome": "Bateria LiPo 6S 1300mAh XT60 Exemplo",
     "marca": "Marca Exemplo", "preco": 210.00,
     "celulas_min": 6, "celulas_max": 6,
     "capacidade_mah": 1300, "conector": "XT60"},
    {"categoria": "Bateria", "nome": "Bateria LiPo 4S 1500mAh XT60 Exemplo",
     "marca": "Marca Exemplo", "preco": 160.00,
     "celulas_min": 4, "celulas_max": 4,
     "capacidade_mah": 1500, "conector": "XT60"},
    {"categoria": "Bateria", "nome": "Bateria LiPo 4S 850mAh XT30 Exemplo",
     "marca": "Marca Exemplo", "preco": 120.00,
     "celulas_min": 4, "celulas_max": 4,
     "capacidade_mah": 850, "conector": "XT30"},
    # Conector XT30 de propósito: não combina com o ESC de 50A (XT60).
    {"categoria": "Bateria", "nome": "Bateria LiPo 6S 1100mAh XT30 Exemplo",
     "marca": "Marca Exemplo", "preco": 190.00,
     "celulas_min": 6, "celulas_max": 6,
     "capacidade_mah": 1100, "conector": "XT30"},
]

# Colunas de especificação que uma peça pode ter (as opcionais).
# Serve para conferir erros de digitação nas chaves dos dicionários.
COLUNAS_OPCIONAIS = (
    "tamanho_polegadas",
    "padrao_furacao_motor",
    "padrao_stack",
    "formato_camera",
    "celulas_min",
    "celulas_max",
    "corrente_a",
    "kv",
    "capacidade_mah",
    "conector",
)

# Chaves aceitas em cada dicionário de peça (obrigatórias + extras).
CHAVES_VALIDAS = set(COLUNAS_OPCIONAIS) | {
    "categoria", "nome", "marca", "preco",
    "sistema_video", "protocolo_radio",
}

# Tabelas permitidas na função buscar_id (proteção contra erro de uso).
TABELAS_DE_NOMES = ("categoria", "sistema_video", "protocolo_radio")


# ---------------------------------------------------------------------
# Funções
# ---------------------------------------------------------------------

def criar_tabelas(cursor):
    """Executa o SQL que cria todas as tabelas."""
    # executescript roda vários comandos SQL de uma vez.
    cursor.executescript(SQL_CRIAR_TABELAS)


def popular_dados_fixos(cursor):
    """Cadastra categorias, sistemas de vídeo e protocolos de rádio."""
    # O "?" é um espaço reservado: o valor real é passado separado.
    # Essa é a forma segura e correta de enviar valores ao SQL.
    for nome in CATEGORIAS:
        cursor.execute("INSERT INTO categoria (nome) VALUES (?)", (nome,))

    for nome, descricao in SISTEMAS_VIDEO:
        cursor.execute(
            "INSERT INTO sistema_video (nome, descricao) VALUES (?, ?)",
            (nome, descricao),
        )

    for nome, descricao in PROTOCOLOS_RADIO:
        cursor.execute(
            "INSERT INTO protocolo_radio (nome, descricao) VALUES (?, ?)",
            (nome, descricao),
        )


def buscar_id(cursor, tabela, nome):
    """Devolve o id de uma linha, procurando pelo nome.

    Exemplo: buscar_id(cursor, "categoria", "Motor") devolve 2.
    """
    if tabela not in TABELAS_DE_NOMES:
        raise ValueError(f"Tabela não permitida: {tabela}")

    # Aqui o nome da tabela entra no texto do SQL (não dá para usar "?"
    # para nomes de tabela). Por isso a lista de tabelas permitidas
    # acima: só aceitamos valores que nós mesmos definimos.
    cursor.execute(f"SELECT id FROM {tabela} WHERE nome = ?", (nome,))
    linha = cursor.fetchone()

    if linha is None:
        raise ValueError(f"'{nome}' não encontrado na tabela {tabela}.")
    return linha[0]


def inserir_peca(cursor, dados):
    """Cadastra uma peça a partir de um dicionário de dados."""
    # Confere se não há chave com erro de digitação.
    chaves_erradas = set(dados) - CHAVES_VALIDAS
    if chaves_erradas:
        raise ValueError(f"Chaves desconhecidas: {chaves_erradas}")

    # Converte nomes (texto) em ids, que é o que o banco guarda.
    categoria_id = buscar_id(cursor, "categoria", dados["categoria"])

    sistema_video_id = None
    if "sistema_video" in dados:
        sistema_video_id = buscar_id(
            cursor, "sistema_video", dados["sistema_video"]
        )

    protocolo_radio_id = None
    if "protocolo_radio" in dados:
        protocolo_radio_id = buscar_id(
            cursor, "protocolo_radio", dados["protocolo_radio"]
        )

    # Monta os valores. dados.get(coluna) devolve None (vazio) quando
    # a peça não tem aquela especificação.
    valores = {coluna: dados.get(coluna) for coluna in COLUNAS_OPCIONAIS}
    valores.update({
        "categoria_id": categoria_id,
        "nome": dados["nome"],
        "marca": dados["marca"],
        "preco": dados["preco"],
        "sistema_video_id": sistema_video_id,
        "protocolo_radio_id": protocolo_radio_id,
    })

    # Os ":nome" são espaços reservados com nome, preenchidos pelo
    # dicionário "valores".
    cursor.execute(
        """
        INSERT INTO peca (
            categoria_id, nome, marca, preco,
            tamanho_polegadas, padrao_furacao_motor, padrao_stack,
            formato_camera, celulas_min, celulas_max, corrente_a, kv,
            capacidade_mah, conector, sistema_video_id,
            protocolo_radio_id
        ) VALUES (
            :categoria_id, :nome, :marca, :preco,
            :tamanho_polegadas, :padrao_furacao_motor, :padrao_stack,
            :formato_camera, :celulas_min, :celulas_max, :corrente_a,
            :kv, :capacidade_mah, :conector, :sistema_video_id,
            :protocolo_radio_id
        )
        """,
        valores,
    )


def main():
    """Ponto de entrada: monta o banco do zero."""
    # Se já existe um banco, apaga para recomeçar limpo.
    if CAMINHO_BANCO.exists():
        CAMINHO_BANCO.unlink()

    # connect cria o arquivo do banco (se não existir) e abre a conexão.
    conexao = sqlite3.connect(CAMINHO_BANCO)

    try:
        # O SQLite só confere as ligações entre tabelas (FOREIGN KEY)
        # se pedirmos isso em cada conexão.
        conexao.execute("PRAGMA foreign_keys = ON")

        # O cursor é quem "carrega" os comandos SQL até o banco.
        cursor = conexao.cursor()

        criar_tabelas(cursor)
        popular_dados_fixos(cursor)

        for dados in PECAS_EXEMPLO:
            inserir_peca(cursor, dados)

        # commit grava tudo de forma definitiva. Sem ele, nada é salvo.
        conexao.commit()

        print(f"Banco criado em: {CAMINHO_BANCO}")
        print(f"Categorias: {len(CATEGORIAS)}")
        print(f"Peças cadastradas: {len(PECAS_EXEMPLO)}")
    finally:
        # Fecha a conexão mesmo que algo dê erro no meio do caminho.
        conexao.close()


# Esta condição faz o main() rodar só quando o arquivo é executado
# diretamente (python3 criar_banco.py), e não quando é importado por
# outro arquivo.
if __name__ == "__main__":
    main()
