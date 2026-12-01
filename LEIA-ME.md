# System FPV (versão 2)

Plataforma para ajudar iniciantes e pilotos a escolher, montar e comprar
peças de drone FPV, evitando erros de compatibilidade.
Projeto pessoal e de aprendizado (uso privado).

## Estado atual

| Passo | O que é | Situação |
|---|---|---|
| 1 | Modelagem do banco de dados | Pronto |
| 2 | Criar e popular o banco (SQLite) | Pronto |
| 3 | Regras de compatibilidade e classes em Python | Pronto |
| 4 | Interface web (Flask): montador e catálogo | Pronto |
| 5 | Versão 2: contas de usuário e montagens salvas | Pronto |
| 6 | Catálogo com peças reais | Parcial: 4 peças reais, 17 de exemplo |

## Decisões do projeto

| Tema | Decisão |
|---|---|
| Escopo da v1 | Catálogo de peças + montador com compatibilidade e custo total |
| Escopo da v2 | Cadastro, login e montagens salvas por usuário |
| Fora até agora | Questionário de recomendação, trilha de aprendizado, marketplace |
| Drones | Só FPV montado. Drones regulares (DJI Mini, Mavic...) ficam de fora |
| Vídeo | Só analógico. Digitais (DJI, Walksnail, HDZero) entram depois |
| Rádio | ExpressLRS e Crossfire |
| Tecnologia | Python (orientação a objetos) + SQLite + Flask |
| Moeda | Dólar (US$), porque as lojas pesquisadas vendem em dólar. Sem frete e sem impostos de importação |
| Método | O código é escrito por IA com comentários explicativos; o dono do projeto lê, roda e mexe para aprender |

## Como rodar

Dentro desta pasta, no terminal:

```bash
python3 criar_banco.py      # cria o banco do catálogo (system_fpv.db)
python3 consultar_banco.py  # mostra o conteúdo do banco no terminal
python3 montador.py --demo  # monta 3 drones de exemplo e verifica
python3 montador.py         # modo interativo: você escolhe as peças
```

Rodar o `criar_banco.py` de novo apaga o banco do catálogo e recria do
zero. As contas e as montagens salvas ficam em outro arquivo
(`usuarios.db`) e **não** são apagadas.
Os scripts de terminal só precisam do Python 3 (o SQLite já vem junto).

### Interface web (precisa do Flask)

Instalação, a mais segura, em um ambiente virtual (recomendada no Linux Mint):

```bash
python3 -m venv .venv            # cria o ambiente (só na primeira vez)
source .venv/bin/activate        # ativa o ambiente (a cada novo terminal)
pip install -r requirements.txt  # instala o Flask (só na primeira vez)
```

Se o `venv` reclamar que falta o pacote, instale com
`sudo apt install python3-venv`. Outra opção, sem ambiente virtual:
`sudo apt install python3-flask`.

Depois de instalar:

```bash
python3 criar_banco.py   # se o banco ainda não existir
python3 app.py           # sobe o site em http://127.0.0.1:5000
```

Abra o endereço no navegador. Para parar o servidor, aperte Ctrl+C.
O site só abre neste computador (127.0.0.1), por escolha, por ser de uso privado.

Na primeira vez que o site sobe, ele cria sozinho dois arquivos:
`chave_secreta.txt` (protege o login) e `usuarios.db` (contas e montagens).
**Não compartilhe nem envie ao GitHub** esses dois arquivos. O `.gitignore`
já os ignora.

## Arquivos

| Arquivo | Função |
|---|---|
| `criar_banco.py` | Cria as tabelas do catálogo e cadastra as peças |
| `consultar_banco.py` | Exemplos de consultas para explorar o banco |
| `modelos.py` | Classes: `Peca`, `Montagem`, `ResultadoRegra` |
| `catalogo.py` | Classe `Catalogo`: lê o banco e entrega objetos `Peca` |
| `regras.py` | As 9 regras de compatibilidade |
| `montador.py` | Programa de terminal (menu e modo demonstração) |
| `usuarios.py` | Classe `BancoUsuarios`: contas e montagens salvas (`usuarios.db`) |
| `app.py` | Aplicação web (Flask): páginas, login, CSRF e montagens |
| `templates/` | Páginas HTML: base, montador, catálogo, cadastro, entrar, montagens, erro |
| `static/estilo.css` | Aparência do site (tema claro e escuro) |
| `requirements.txt` | Lista das dependências (Flask) |
| `.gitignore` | Arquivos que não devem ir para o GitHub |
| `system_fpv.db` | Banco do catálogo gerado (pode ser apagado e recriado) |

## Páginas do site

| Endereço | O que faz | Precisa de login? |
|---|---|---|
| `/` | Montador: escolher peças, ver custo e compatibilidade | Não (salvar exige) |
| `/catalogo` | Lista de peças, com fonte e data dos preços | Não |
| `/cadastro` | Criar conta | Não |
| `/entrar` | Entrar | Não |
| `/montagens` | Montagens salvas: abrir ou excluir | Sim |

## Catálogo: peças reais e de exemplo

Pesquisa feita em 28/11/2026. Preços em US$, como apareciam nas lojas,
sem frete e sem impostos. **Preços mudam o tempo todo: confira na loja.**

| Categoria | Peça real | Preço | Fonte |
|---|---|---|---|
| Frame | iFlight Nazgul Evoque F5X V2 | US$ 89,99 | Defiance RC |
| Motor (unidade) | iFlight XING2 2207 1855KV | US$ 19,52 | iFlight (loja oficial) |
| Controladora | iFlight BLITZ Mini F7 V1.2 | US$ 54,39 | iFlight (loja oficial) |
| ESC | iFlight BLITZ Mini E55 4 em 1 | US$ 83,99 | iFlight (loja oficial) |

Especificações confirmadas: frame com furação de motor 16x16 e stack de
20x20 (5 polegadas); motor 16x16, 6S, corrente de pico de 35,08 A;
controladora e ESC com stack de 20x20 e entrada 2-6S; ESC com 55 A
contínuos.

**Dado importante da pesquisa:** o frame Evoque F5 V2 aceita stack de
**20x20**. O stack SpeedyBee F405 V4 de 30x30, muito popular, **não serve**
nele. Por isso o catálogo usa o stack BLITZ Mini (20x20).

Especificação **não confirmada** fica vazia no banco (por exemplo, o
formato de câmera do frame e o conector do ESC). O montador então
responde "não verificável" naquela regra, em vez de adivinhar.

Ainda **de exemplo** (valores fictícios, marcados como "exemplo" no site):
hélices, câmeras, VTX, óculos, receptores, rádios e baterias.

## Estrutura do banco do catálogo

| Tabela | Para que serve | Colunas principais |
|---|---|---|
| `categoria` | Tipos de peça (Frame, Motor, ESC...) | `id`, `nome` |
| `sistema_video` | Sistemas de vídeo (hoje só Analógico) | `id`, `nome`, `descricao` |
| `protocolo_radio` | Protocolos de rádio (ExpressLRS, Crossfire) | `id`, `nome`, `descricao` |
| `peca` | Todas as peças do catálogo | ver tabela abaixo |

Para acrescentar um sistema de vídeo ou protocolo novo, basta inserir uma
linha na tabela correspondente. Nenhum código precisa mudar.

### Colunas da tabela `peca`

| Coluna | Usada por | Significado |
|---|---|---|
| `categoria_id` | todas | Ligação com `categoria` |
| `nome`, `marca`, `preco` | todas | Dados básicos (preço em US$) |
| `fonte_preco`, `data_preco`, `url_fonte` | peças reais | De onde veio o preço. Vazios nas peças de exemplo |
| `tamanho_polegadas` | Frame, Hélice | Frame: hélice máxima. Hélice: tamanho dela |
| `padrao_furacao_motor` | Frame, Motor | Distância entre furos do motor (ex.: 16x16) |
| `padrao_stack` | Frame, ESC, Controladora | Padrão de montagem do stack (ex.: 20x20) |
| `formato_camera` | Frame, Câmera | nano ou micro |
| `celulas_min`, `celulas_max` | Motor, ESC, Controladora, VTX, Bateria | Faixa de células (S) suportada |
| `corrente_a` | ESC, Motor | ESC: corrente contínua por motor. Motor: corrente máxima |
| `kv` | Motor | Rotações por volt |
| `capacidade_mah` | Bateria | Capacidade |
| `conector` | Bateria, ESC | XT60, XT30 |
| `sistema_video_id` | Câmera, VTX, Óculos | Ligação com `sistema_video` |
| `protocolo_radio_id` | Receptor, Rádio | Ligação com `protocolo_radio` |

Colunas que não se aplicam à categoria da peça ficam vazias (NULL).

## Estrutura do banco de usuários (`usuarios.db`)

| Tabela | Para que serve |
|---|---|
| `usuario` | Nome, e-mail (único, em minúsculas) e o **hash** da senha |
| `montagem` | Montagens salvas: dono, nome e data |
| `montagem_peca` | Peças de cada montagem, guardadas pelo **nome** da peça |

As peças são guardadas pelo nome (e não pelo número), porque o número pode
mudar quando o catálogo é recriado. Se uma peça sair do catálogo, a
montagem salva continua existindo e o site avisa.

## Segurança do login (o que foi feito)

| Cuidado | Como |
|---|---|
| Senha | Só o hash é guardado (scrypt, via Werkzeug). Nunca a senha em texto |
| Cookie de login | Assinado com chave secreta aleatória; HttpOnly; SameSite=Lax |
| CSRF | Todo formulário POST leva um token; sem ele, o pedido é recusado (erro 400) |
| Mensagem de login | A mesma para e-mail inexistente e senha errada |
| Sair | É um POST, para um link qualquer não deslogar você |
| Dados de outros usuários | Toda consulta filtra pelo dono; abrir a montagem de outro dá 404 |
| SQL | Sempre com `?` (nunca texto colado), contra injeção de SQL |
| HTML | O Jinja escapa tudo; nome de montagem com `<script>` aparece como texto |

## Regras de compatibilidade

| # | Regra | Peças |
|---|---|---|
| 1 | Mesmo sistema de vídeo | câmera + VTX + óculos |
| 2 | Mesmo protocolo | receptor + rádio |
| 3 | Hélice não maior que o máximo do frame | hélice + frame |
| 4 | Mesmo padrão de furação | motor + frame |
| 5 | Mesmo padrão de stack | controladora + ESC + frame |
| 6 | Células da bateria dentro da faixa de cada peça | bateria + motor + ESC + controladora + VTX |
| 7 | Corrente do ESC maior ou igual à do motor | ESC + motor |
| 8 | Mesmo conector | bateria + ESC |
| 9 | Mesmo formato de câmera | câmera + frame |

Resultado de cada regra: **compatível**, **incompatível** (com o motivo)
ou **não verificável** (falta escolher peça ou falta o dado da peça).
O custo total é a soma dos preços das peças escolhidas (motor conta 4).

## Limitações conhecidas

- O servidor do Flask é o de desenvolvimento: serve para uso local e
  aprendizado, não para publicar na internet.
- Não há limite de tentativas de login nem recuperação de senha. Isso é
  aceitável para uso local, mas seria obrigatório antes de publicar.
- Não há confirmação de e-mail.
- Só 4 peças são reais. As demais categorias são de exemplo.
- Os preços estão em dólar, sem frete e sem imposto de importação.
- O custo considera 4 motores (preço por unidade) e 1 jogo de hélices.
- Cada frame guarda um único formato de câmera, mas na prática muitos
  aceitam mais de um.
- Rádio controle e receptor guardam um protocolo só, embora alguns rádios
  aceitem módulos de vários protocolos.
- A tabela `peca` é "larga" (muitas colunas opcionais). É simples de
  entender agora, e pode ser dividida em tabelas por categoria no futuro.

## Próximos passos possíveis (nada começou ainda)

| Ideia | O que envolve |
|---|---|
| Pesquisar peças reais das categorias que faltam | Hélice, câmera, VTX, óculos, receptor, rádio e bateria, com fonte e data |
| Preço em reais | Decidir como tratar câmbio e imposto de importação |
| Regra extra: hélice combinando com o motor | Nova função em `regras.py` + incluir na lista `REGRAS` |
| Vídeo digital (DJI, Walksnail, HDZero) | Novos sistemas na tabela e peças novas |
| Questionário de recomendação e trilha de aprendizado | Novas páginas e conteúdo |
| Marketplace de peças usadas | O maior bloco do escopo original; exige moderação e segurança |

## Para retomar em outra IA

Cole este arquivo no início da conversa e diga em que passo está.
Peça sempre: código com convenções do Python (PEP 8), indentação correta
e comentários explicativos, porque o objetivo é aprender lendo.
