# Xadrez Simplificado em Python

Projeto Integrador de Lógica de Programação. Simulação de xadrez no terminal, com
tabuleiro 8x8 (matriz), todas as peças, validação de movimentos, obstrução, capturas,
controle de turnos e uma partida simulada.

## Como executar

Requer Python 3 (somente a biblioteca padrão).

```bash
python main.py      # executa a partida simulada
python testes.py    # executa os testes automatizados
```

## Estrutura

```
xadrez/
├── main.py          # integração e partida simulada
├── tabuleiro.py     # Integrante 1 - tabuleiro
├── pecas_linha.py   # Integrante 2 - torre, bispo e dama
├── capturas.py      # Integrante 3 - rei, cavalo e capturas
├── peao.py          # Integrante 4 - peão e turnos
├── testes.py        # Integrante 4 - testes
├── README.md
└── relatorio.pdf
```

## Integrantes

Integrante 1 – Felipe Cassu Monteiro: tabuleiro.py
Integrante 2 – Guilherme da Silva: pecas_linha.py
Integrante 3 – Antonio Augusto: capturas.py
Integrante 4 – Eduardo Ferreira: peao.py, testes.py

## Representação

- O tabuleiro é uma **matriz 8x8** (lista de listas).
- Uma posição é uma tupla `(linha, coluna)`, com valores de 0 a 7.
  A linha 0 é a 8ª fileira do xadrez (lado das pretas) e a linha 7 é a 1ª (lado das brancas).
- Peças **brancas em MAIÚSCULAS** e **pretas em minúsculas**. Casa vazia: `.`

| Letra | Peça   |
|-------|--------|
| T / t | Torre  |
| C / c | Cavalo |
| B / b | Bispo  |
| D / d | Dama   |
| R / r | Rei    |
| P / p | Peão   |

Na tela, as peças aparecem como ícones (♖ ♘ ♗ ♕ ♔ ♙ para as brancas e ♜ ♞ ♝ ♛ ♚ ♟ para as pretas).

## Módulos e funções

**tabuleiro.py**
- `criar_tabuleiro()`: cria o tabuleiro com as peças nas posições iniciais.
- `mostrar_tabuleiro(tabuleiro)`: exibe o tabuleiro no terminal.
- `posicao_valida(posicao)`: verifica se a posição está dentro dos limites.
- `mover_peca(tabuleiro, origem, destino)`: move a peça e atualiza o tabuleiro.

**pecas_linha.py**
- `caminho_livre(tabuleiro, origem, destino)`: verifica se não há peças no caminho.
- `movimento_torre()`, `movimento_bispo()`, `movimento_dama()`: validam o movimento,
  inclusive a obstrução.

**capturas.py**
- `movimento_rei()`, `movimento_cavalo()`: validam o movimento.
- `mesma_cor()`: verifica se duas peças são da mesma cor.
- `captura_permitida()`: só permite capturar peça adversária (nunca o rei).
- `capturar_peca()`: realiza a captura e atualiza o tabuleiro.

**peao.py**
- `movimento_peao()`: avança 1 ou 2 casas (na primeira jogada), captura na diagonal
  e não anda para trás.
- `controlar_turno()`, `trocar_turno()`, `resetar_turno()`: controle de quem joga.

**main.py**
- `validar_jogada()`: confere as regras de uma jogada, uma por vez.
- `executar_jogada()`: valida, move ou captura, troca o turno e mostra o tabuleiro.
- `simular_partida()`: executa a demonstração final.
- `jogar_partida()`: partida interativa com o usuário.

## Demonstração

A partida simulada tem **13 jogadas válidas** com torre, bispo, cavalo, rei, dama e peão,
**2 capturas** e **4 tentativas inválidas** (turno errado, obstrução em dois casos e captura
de peça da mesma cor). O tabuleiro é exibido após cada jogada válida e o turno
alterna entre brancas e pretas. Uma jogada inválida não troca o turno.

## Fora do escopo

Xeque, xeque-mate, roque, *en passant* e promoção do peão não foram implementados.

