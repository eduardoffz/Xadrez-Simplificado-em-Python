"""
main.py — Integração final do sistema de xadrez (versão simples).

Junta os módulos do grupo e executa uma partida simulada.
Como executar:  python main.py
"""

from tabuleiro import criar_tabuleiro, mostrar_tabuleiro, posicao_valida, mover_peca, vazio
from pecas_linha import movimento_torre, movimento_bispo, movimento_dama
from capturas import movimento_rei, movimento_cavalo, mesma_cor, captura_permitida, capturar_peca
from peao import movimento_peao, controlar_turno, trocar_turno, resetar_turno


def notacao_para_posicao(texto):
    """
    O que faz: converte uma casa como "e2" em (linha, coluna).
    Entrada: texto (str), por exemplo "e2".
    Saída: tuple (linha, coluna), por exemplo (6, 4).
    """
    coluna = ord(texto[0]) - ord("a")
    linha = 8 - int(texto[1])
    return (linha, coluna)


def movimento_valido(tabuleiro, peca, origem, destino):
    """
    O que faz: chama a função de movimento da peça certa.
    Entrada: tabuleiro, a peça (letra), origem e destino (tuplas).
    Saída: bool, True se o movimento respeita a regra da peça.
    """
    tipo = peca.lower()

    if tipo == "p":
        return movimento_peao(tabuleiro, origem, destino)
    if tipo == "t":
        return movimento_torre(tabuleiro, origem, destino)
    if tipo == "c":
        return movimento_cavalo(tabuleiro, origem, destino)
    if tipo == "b":
        return movimento_bispo(tabuleiro, origem, destino)
    if tipo == "d":
        return movimento_dama(tabuleiro, origem, destino)
    if tipo == "r":
        return movimento_rei(tabuleiro, origem, destino)

    return False


def validar_jogada(tabuleiro, origem, destino, turno):
    """
    O que faz: confere as regras da jogada, uma por vez.
    Entrada: tabuleiro, origem e destino (tuplas), turno ("brancas"/"pretas").
    Saída: tuple (bool, str): se a jogada é válida e o motivo.
    """
    # 1) as casas existem?
    if not posicao_valida(origem) or not posicao_valida(destino):
        return False, "posição fora do tabuleiro"

    # 2) tem peça na origem?
    peca = tabuleiro[origem[0]][origem[1]]
    if peca == vazio:
        return False, "não há peça na casa de origem"

    # 3) a peça é do jogador da vez? (maiúscula = brancas, minúscula = pretas)
    if turno == "brancas" and peca.islower():
        return False, "é a vez das brancas"
    if turno == "pretas" and peca.isupper():
        return False, "é a vez das pretas"

    # 4) o destino tem peça da mesma cor?
    destino_peca = tabuleiro[destino[0]][destino[1]]
    if mesma_cor(peca, destino_peca):
        return False, "o destino tem uma peça da mesma cor"

    # 5) o movimento respeita a regra da peça (e não tem peça no caminho)?
    if not movimento_valido(tabuleiro, peca, origem, destino):
        return False, "movimento inválido ou caminho bloqueado"

    # 6) se for captura, ela é permitida? (o rei não pode ser capturado)
    if destino_peca != vazio and not captura_permitida(tabuleiro, origem, destino):
        return False, "captura não permitida"

    return True, "ok"


def executar_jogada(tabuleiro, origem_txt, destino_txt):
    """
    O que faz: tenta fazer a jogada. Se for válida, move (ou captura),
    troca o turno e mostra o tabuleiro. Se for inválida, só avisa o motivo
    e o turno continua o mesmo.
    Entrada: tabuleiro, origem_txt e destino_txt (por exemplo "e2" e "e4").
    Saída: bool, True se a jogada foi feita.
    """
    turno = controlar_turno()
    origem = notacao_para_posicao(origem_txt)
    destino = notacao_para_posicao(destino_txt)

    valida, motivo = validar_jogada(tabuleiro, origem, destino, turno)

    if not valida:
        print("  INVÁLIDA (" + turno + "):", origem_txt, "->", destino_txt, "-", motivo)
        return False

    if tabuleiro[destino[0]][destino[1]] != vazio:
        capturar_peca(tabuleiro, origem, destino)
        print("  OK (" + turno + "):", origem_txt, "captura em", destino_txt)
    else:
        mover_peca(tabuleiro, origem, destino)
        print("  OK (" + turno + "):", origem_txt, "->", destino_txt)

    novo_turno = trocar_turno()
    print("  próximo turno:", novo_turno)
    mostrar_tabuleiro(tabuleiro)
    return True


def simular_partida():
    """
    O que faz: executa a partida da demonstração final.
    Entrada: nenhuma.
    Saída: nenhuma (só imprime).
    """
    resetar_turno()
    tabuleiro = criar_tabuleiro()

    print("=== TABULEIRO INICIAL ===")
    mostrar_tabuleiro(tabuleiro)

    # (origem, destino, o que a jogada mostra)
    jogadas = [
        ("e2", "e4", "Peão"),
        ("e7", "e5", "Peão"),
        ("g1", "f3", "Cavalo"),
        ("b8", "c6", "Cavalo"),
        ("f1", "c4", "Bispo"),
        ("d2", "d4", "INVÁLIDA: pretas tentando mover peça branca"),
        ("a8", "a5", "INVÁLIDA: torre bloqueada pelo peão em a7"),
        ("g8", "f6", "Cavalo"),
        ("f3", "e5", "CAPTURA: cavalo captura o peão"),
        ("c6", "e5", "CAPTURA: cavalo recaptura"),
        ("c1", "h6", "INVÁLIDA: bispo bloqueado pelo peão em d2"),
        ("h1", "h2", "INVÁLIDA: torre tentando capturar peça da mesma cor"),
        ("d1", "f3", "Dama"),
        ("h8", "g8", "Torre"),
        ("e1", "e2", "Rei"),
        ("f8", "e7", "Bispo"),
        ("h1", "g1", "Torre"),
    ]

    validas = 0
    invalidas = 0

    for origem, destino, descricao in jogadas:
        print()
        print("[" + descricao + "] vez das", controlar_turno())
        if executar_jogada(tabuleiro, origem, destino):
            validas += 1
        else:
            invalidas += 1

    print()
    print("Jogadas válidas:", validas)
    print("Tentativas inválidas:", invalidas)
    print("=== TABULEIRO FINAL ===")
    mostrar_tabuleiro(tabuleiro)


def casa_valida(texto: str) -> bool:
    """
    Função para conferir se o texto é uma casa de xadrez de a1 até h8.
    Recebe: texto (str);
    Retorna: bool, True se tiver uma letra de a a h seguida de um número de 1 a 8.
    """
    if len(texto) != 2:
        return False
    return texto[0] in "abcdefgh" and texto[1] in "12345678"


def ler_jogada(entrada: str) -> tuple:
    """
    Função para transformar o texto digitado em "origem" e "destino";
    Recebe: entrada (str), o texto digitado.
    Retorna: tuple (origem, destino) em texto, por exemplo ("e2", "e4"),
           ou None se o formato for inválido.
    """
    texto = entrada.strip().lower().replace(",", " ")
    partes = texto.split()

    # "e2e4" (sem espaço) vira duas partes de duas letras
    if len(partes) == 1 and len(partes[0]) == 4:
        partes = [partes[0][:2], partes[0][2:]]

    if len(partes) != 2:
        return None
    if not casa_valida(partes[0]) or not casa_valida(partes[1]):
        return None

    return partes[0], partes[1]


def jogar_partida():
    """
    Função para executa uma partida. Pede a jogada de quem tem a
    vez, confere o formato e entrega para executar_jogada aplicar as regras.
    Jogada inválida não troca o turno. Digitar "sair" volta ao menu.
    Entrada: nenhuma (lê do teclado).
    Saída: nenhuma (só imprime).
    """
    resetar_turno()
    tabuleiro = criar_tabuleiro()

    print()
    print("=== PARTIDA INTERATIVA ===")
    print("Digite a jogada como 'e2 e4' (origem e destino).")
    print("Digite 'sair' para voltar ao menu.")
    mostrar_tabuleiro(tabuleiro)

    while True:
        entrada = input("Vez das " + controlar_turno() + " > ")

        if entrada.strip().lower() == "sair":
            print("Partida encerrada.")
            return

        jogada = ler_jogada(entrada)
        if jogada is None:
            print("  Formato inválido. Exemplo: e2 e4 (colunas a-h, linhas 1-8).")
            continue

        origem, destino = jogada
        executar_jogada(tabuleiro, origem, destino)


def menu():
    """
    Procedimento para mostrar o menu principal que repete até o usuário escolher sair.
    """
    while True:
        print()
        print("----------------------------")
        print("|      XADREZ - MENU       |")
        print("----------------------------")
        print("1 - Ver a partida simulada")
        print("2 - Jogar uma partida")
        print("3 - Sair")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            simular_partida()
        elif opcao == "2":
            jogar_partida()
        elif opcao == "3":
            print("Até logo!")
            return
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    menu()
