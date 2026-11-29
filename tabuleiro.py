"""

Representação combinada com o grupo:
    - Tabuleiro: matriz 8x8 (lista de listas).
    - Posição: tupla (linha, coluna), com índices de 0 a 7.
      Linha 0 = 8ª fileira do xadrez (lado das pretas);
      linha 7 = 1ª fileira (lado das brancas).
    - Peças BRANCAS em MAIÚSCULAS e PRETAS em minúsculas:
        T/t = torre, C/c = cavalo, B/b = bispo,
        D/d = dama,  R/r = rei,    P/p = peão
    - Casa vazia = "."
"""

# Letra da matriz -> ícone mostrado na tela.
# Brancas: símbolo vazado. Pretas: símbolo cheio.
icones = {
    "T": "♖", "C": "♘", "B": "♗", "D": "♕", "R": "♔", "P": "♙",
    "t": "♜", "c": "♞", "b": "♝", "d": "♛", "r": "♚", "p": "♟",
}

# Fonte única do símbolo de casa vazia: os outros módulos importam esta constante.
vazio = "."


def criar_tabuleiro():
    """
    O que faz:
        Cria o tabuleiro 8x8 com todas as peças nas posições iniciais.
        As pretas (minúsculas) ficam nas linhas 0 e 1 e as brancas
        (maiúsculas) nas linhas 6 e 7. As linhas 2 a 5 ficam vazias.

    Entrada:
        Nenhuma.

    Saída:
        list: matriz 8x8 (lista de 8 listas com 8 casas cada). Cada casa
        contém a letra de uma peça ou o símbolo de casa vazia (".").
        Cada chamada devolve um tabuleiro novo e independente.
    """

    tabuleiro = []

    # matriz 8x8 vazia: "linha" é criada de novo a cada volta,
    # para que as 8 linhas sejam listas diferentes
    for i in range(8):
        linha = []

        for j in range(8):
            linha.append(vazio)

        tabuleiro.append(linha)

    # ordem das peças da linha de trás (minúsculas = pretas)
    ordem = ["t", "c", "b", "d", "r", "b", "c", "t"]

    for coluna in range(8):

        tabuleiro[0][coluna] = ordem[coluna]            # pretas: peças
        tabuleiro[1][coluna] = "p"                      # pretas: peões
        tabuleiro[6][coluna] = "P"                      # brancas: peões
        tabuleiro[7][coluna] = ordem[coluna].upper()    # brancas: peças

    return tabuleiro


def mostrar_tabuleiro(tabuleiro):
    """
    O que faz:
        Exibe o tabuleiro no terminal, com o ícone de cada peça, "." nas
        casas vazias, letras de a a h nas colunas e números de 8 a 1 nas
        linhas. Não altera o tabuleiro.

    Entrada:
        tabuleiro (list): matriz 8x8 com as letras das peças e ".".

    Saída:
        None: a função só imprime na tela, não devolve valor.
    """

    print()
    print("    a b c d e f g h")
    print("   -----------------")
    for linha in range(8):
        casas = []
        for coluna in range(8):
            peca = tabuleiro[linha][coluna]
            if peca == vazio:
                casas.append(vazio)

            else:
                casas.append(icones[peca])

        # a linha 0 da matriz é a 8ª fileira do xadrez, por isso 8 - linha
        print(8 - linha, "|", " ".join(casas), "|", 8 - linha)
    print("   -----------------")
    print("    a b c d e f g h")
    print()


def posicao_valida(posicao):
    """
    O que faz:
        Verifica se uma posição está dentro dos limites do tabuleiro
        (linha e coluna entre 0 e 7). Também rejeita entradas que não
        são uma tupla de dois números inteiros. Não olha as peças.

    Entrada:
        posicao (tuple): par (linha, coluna), por exemplo (2, 3).

    Saída:
        bool: True se a casa existe no tabuleiro; False se está fora dos
        limites ou se a entrada não é uma tupla de dois inteiros.
    """

    if not isinstance(posicao, tuple) or len(posicao) != 2:
        return False

    linha, coluna = posicao

    if not isinstance(linha, int) or not isinstance(coluna, int):
        return False

    if 0 <= linha < 8 and 0 <= coluna < 8:
        return True

    else:
        return False


def mover_peca(tabuleiro, origem: tuple, destino: tuple):
    """
    O que faz:
        Move a peça da casa de origem para a casa de destino, alterando
        o próprio tabuleiro: o destino passa a ter a peça e a origem fica
        vazia. Se já havia uma peça no destino, ela é substituída (captura).
        NÃO valida as regras do xadrez nem os limites do tabuleiro: isso é
        feito por outros módulos (use posicao_valida antes de chamar).

    Entrada:
        tabuleiro (list): matriz 8x8.
        origem (tuple): (linha, coluna) da peça que será movida.
        destino (tuple): (linha, coluna) da casa para onde ela vai.

    Saída:
        str: o que estava na casa de destino antes do movimento, ou seja,
        a peça capturada (por exemplo "p") ou "." se o destino estava vazio.
    """

    linha_origem, coluna_origem = origem
    linha_destino, coluna_destino = destino

    # guarda a peça e o conteúdo do destino ANTES de mexer no tabuleiro
    peca = tabuleiro[linha_origem][coluna_origem]
    removida = tabuleiro[linha_destino][coluna_destino]

    tabuleiro[linha_destino][coluna_destino] = peca
    tabuleiro[linha_origem][coluna_origem] = vazio

    return removida


# ---------- testes ----------
# Só rodam quando este arquivo é executado diretamente (python tabuleiro.py).
# Quando outro módulo faz "import tabuleiro", este bloco é ignorado.
if __name__ == "__main__":
    t = criar_tabuleiro()
    mostrar_tabuleiro(t)

    print("posicao_valida")
    print((0, 0), posicao_valida((0, 0)))
    print((7, 7), posicao_valida((7, 7)))
    print((8, 0), posicao_valida((8, 0)))
    print((0, -1), posicao_valida((0, -1)))

    print("mover_peca")
    print("destino vazio:", mover_peca(t, (6, 4), (4, 4)))
    mostrar_tabuleiro(t)

    t[5][5] = "p"
    print("captura:", mover_peca(t, (7, 6), (5, 5)))
    mostrar_tabuleiro(t)
