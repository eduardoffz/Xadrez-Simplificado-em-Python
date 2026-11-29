"""
testes.py — Testes automatizados do sistema de xadrez.

Cobre: tabuleiro, todas as peças, obstruções, capturas, turnos,
movimentos inválidos e a integração com o main.

Como executar:  python testes.py
Cada teste usa "assert": se a condição for falsa, o teste falha e mostra a mensagem.
"""

import io
from contextlib import redirect_stdout

from tabuleiro import criar_tabuleiro, posicao_valida, mover_peca, vazio
from pecas_linha import caminho_livre, movimento_torre, movimento_bispo, movimento_dama
from capturas import (movimento_rei, movimento_cavalo, mesma_cor,
                      captura_permitida, capturar_peca)
from peao import movimento_peao, controlar_turno, trocar_turno, resetar_turno
from main import validar_jogada, executar_jogada, notacao_para_posicao


def tabuleiro_vazio():
    """Cria um tabuleiro 8x8 sem peças, para montar situações de teste."""
    return [[vazio for _ in range(8)] for _ in range(8)]


# ---------------------------------------------------------------------------
# TABULEIRO
# ---------------------------------------------------------------------------

def testar_criar_tabuleiro():
    t = criar_tabuleiro()

    assert len(t) == 8, "o tabuleiro deve ter 8 linhas"
    for linha in t:
        assert len(linha) == 8, "cada linha deve ter 8 colunas"

    assert t[0] == ["t", "c", "b", "d", "r", "b", "c", "t"], "peças pretas erradas"
    assert t[1] == ["p"] * 8, "peões pretos errados"
    assert t[6] == ["P"] * 8, "peões brancos errados"
    assert t[7] == ["T", "C", "B", "D", "R", "B", "C", "T"], "peças brancas erradas"
    for i in range(2, 6):
        assert t[i] == [vazio] * 8, "as linhas do meio devem estar vazias"

    pecas = [casa for linha in t for casa in linha if casa != vazio]
    assert len(pecas) == 32, "devem existir 32 peças"


def testar_linhas_independentes():
    t = criar_tabuleiro()
    t[3][3] = "X"
    assert t[2][3] == vazio and t[4][3] == vazio, "as linhas não podem ser a mesma lista"
    outro = criar_tabuleiro()
    assert outro[3][3] == vazio, "cada chamada deve criar um tabuleiro novo"


def testar_posicao_valida():
    for pos in [(0, 0), (7, 7), (0, 7), (7, 0), (3, 4)]:
        assert posicao_valida(pos) is True, str(pos) + " deveria ser válida"

    for pos in [(8, 0), (0, 8), (-1, 3), (3, -1), (-1, -1), (8, 8), (9, 2)]:
        assert posicao_valida(pos) is False, str(pos) + " deveria ser inválida"

    for entrada in [(1, 2, 3), (1,), "a1", None, 5, (1.5, 2), ("1", 2)]:
        assert posicao_valida(entrada) is False, repr(entrada) + " deveria ser inválida"


def testar_mover_peca():
    t = criar_tabuleiro()

    removida = mover_peca(t, (6, 4), (4, 4))
    assert t[4][4] == "P", "o peão deveria estar no destino"
    assert t[6][4] == vazio, "a origem deveria ficar vazia"
    assert removida == vazio, "destino vazio: deveria devolver o ponto"

    t[5][5] = "p"
    removida = mover_peca(t, (7, 6), (5, 5))
    assert t[5][5] == "C", "o cavalo deveria estar no destino"
    assert removida == "p", "deveria devolver a peça que estava no destino"
    assert t[7][6] == vazio, "a origem deveria ficar vazia"


# ---------------------------------------------------------------------------
# TORRE, BISPO E DAMA (movimento e obstrução)
# ---------------------------------------------------------------------------

def testar_torre():
    t = tabuleiro_vazio()
    t[4][4] = "T"
    for destino in [(4, 0), (4, 7), (0, 4), (7, 4)]:
        assert movimento_torre(t, (4, 4), destino) is True, "torre: reta livre " + str(destino)
    assert movimento_torre(t, (4, 4), (2, 2)) is False, "torre não anda na diagonal"
    assert movimento_torre(t, (4, 4), (2, 3)) is False, "torre não anda em L"
    assert movimento_torre(t, (4, 4), (4, 4)) is False, "torre não pode ficar parada"


def testar_bispo():
    t = tabuleiro_vazio()
    t[4][4] = "B"
    for destino in [(1, 1), (7, 7), (1, 7), (7, 1)]:
        assert movimento_bispo(t, (4, 4), destino) is True, "bispo: diagonal livre " + str(destino)
    assert movimento_bispo(t, (4, 4), (4, 0)) is False, "bispo não anda reto"
    assert movimento_bispo(t, (4, 4), (6, 5)) is False, "bispo não anda em L"
    assert movimento_bispo(t, (4, 4), (4, 4)) is False, "bispo não pode ficar parado"


def testar_dama():
    t = tabuleiro_vazio()
    t[4][4] = "D"
    for destino in [(4, 0), (0, 4), (1, 1), (7, 1)]:
        assert movimento_dama(t, (4, 4), destino) is True, "dama: movimento livre " + str(destino)
    assert movimento_dama(t, (4, 4), (2, 3)) is False, "dama não anda em L"
    assert movimento_dama(t, (4, 4), (4, 4)) is False, "dama não pode ficar parada"


def testar_caminho_livre():
    t = tabuleiro_vazio()
    assert caminho_livre(t, (0, 0), (0, 7)) is True, "linha vazia"
    assert caminho_livre(t, (0, 0), (7, 0)) is True, "coluna vazia"
    assert caminho_livre(t, (0, 0), (7, 7)) is True, "diagonal vazia"
    assert caminho_livre(t, (7, 7), (0, 0)) is True, "diagonal vazia no sentido contrário"
    assert caminho_livre(t, (0, 0), (0, 1)) is True, "casas vizinhas: não há nada no meio"

    t[0][4] = "p"
    assert caminho_livre(t, (0, 0), (0, 7)) is False, "peça no meio da linha"
    t[3][0] = "p"
    assert caminho_livre(t, (0, 0), (7, 0)) is False, "peça no meio da coluna"
    t[3][3] = "p"
    assert caminho_livre(t, (0, 0), (7, 7)) is False, "peça no meio da diagonal"

    t = tabuleiro_vazio()
    t[0][7] = "p"
    assert caminho_livre(t, (0, 0), (0, 7)) is True, "peça só no destino não bloqueia o caminho"


def testar_obstrucao_torre_bispo_dama():
    t = tabuleiro_vazio()
    t[4][4] = "T"
    t[4][2] = "p"
    assert movimento_torre(t, (4, 4), (4, 0)) is False, "torre não atravessa peça (horizontal)"
    assert movimento_torre(t, (4, 4), (4, 2)) is True, "torre chega até a peça (para capturar)"
    t[2][4] = "P"
    assert movimento_torre(t, (4, 4), (0, 4)) is False, "torre não atravessa peça (vertical)"

    t = tabuleiro_vazio()
    t[4][4] = "B"
    t[3][3] = "p"
    assert movimento_bispo(t, (4, 4), (1, 1)) is False, "bispo não atravessa peça"
    assert movimento_bispo(t, (4, 4), (3, 3)) is True, "bispo chega até a peça (para capturar)"

    t = tabuleiro_vazio()
    t[4][4] = "D"
    t[4][2] = "p"
    t[3][3] = "p"
    assert movimento_dama(t, (4, 4), (4, 0)) is False, "dama não atravessa peça (reta)"
    assert movimento_dama(t, (4, 4), (1, 1)) is False, "dama não atravessa peça (diagonal)"

    # tabuleiro inicial: as peças de trás estão bloqueadas pelos peões
    t = criar_tabuleiro()
    assert movimento_torre(t, (7, 0), (5, 0)) is False, "torre inicial bloqueada"
    assert movimento_bispo(t, (7, 2), (5, 4)) is False, "bispo inicial bloqueado"
    assert movimento_dama(t, (7, 3), (4, 3)) is False, "dama inicial bloqueada"


# ---------------------------------------------------------------------------
# REI E CAVALO
# ---------------------------------------------------------------------------

def testar_rei():
    t = tabuleiro_vazio()
    t[4][4] = "R"
    for destino in [(3, 3), (3, 4), (3, 5), (4, 3), (4, 5), (5, 3), (5, 4), (5, 5)]:
        assert movimento_rei(t, (4, 4), destino) is True, "rei: uma casa " + str(destino)
    assert movimento_rei(t, (4, 4), (4, 6)) is False, "rei não anda duas casas"
    assert movimento_rei(t, (4, 4), (2, 4)) is False, "rei não anda duas casas"
    assert movimento_rei(t, (4, 4), (6, 6)) is False, "rei não anda duas casas na diagonal"
    assert movimento_rei(t, (4, 4), (4, 4)) is False, "rei não pode ficar parado"


def testar_cavalo():
    t = tabuleiro_vazio()
    t[4][4] = "C"
    for destino in [(2, 3), (2, 5), (3, 2), (3, 6), (5, 2), (5, 6), (6, 3), (6, 5)]:
        assert movimento_cavalo(t, (4, 4), destino) is True, "cavalo: L " + str(destino)
    for destino in [(4, 6), (6, 6), (2, 4), (5, 5), (4, 4)]:
        assert movimento_cavalo(t, (4, 4), destino) is False, "cavalo: não é L " + str(destino)

    # o cavalo pula peças: no tabuleiro inicial ele sai mesmo cercado
    t = criar_tabuleiro()
    assert movimento_cavalo(t, (7, 6), (5, 5)) is True, "cavalo deve pular as peças"


# ---------------------------------------------------------------------------
# PEÃO
# ---------------------------------------------------------------------------

def testar_peao_primeira_jogada():
    t = criar_tabuleiro()
    assert movimento_peao(t, (6, 4), (5, 4)) is True, "peão branco: uma casa"
    assert movimento_peao(t, (6, 4), (4, 4)) is True, "peão branco: duas casas na primeira jogada"
    assert movimento_peao(t, (1, 4), (2, 4)) is True, "peão preto: uma casa"
    assert movimento_peao(t, (1, 4), (3, 4)) is True, "peão preto: duas casas na primeira jogada"
    assert movimento_peao(t, (6, 4), (3, 4)) is False, "peão não anda três casas"


def testar_peao_depois_da_primeira_jogada():
    t = tabuleiro_vazio()
    t[5][4] = "P"
    assert movimento_peao(t, (5, 4), (4, 4)) is True, "peão branco: uma casa"
    assert movimento_peao(t, (5, 4), (3, 4)) is False, "duas casas só na primeira jogada"

    t = tabuleiro_vazio()
    t[2][3] = "p"
    assert movimento_peao(t, (2, 3), (3, 3)) is True, "peão preto: uma casa"
    assert movimento_peao(t, (2, 3), (4, 3)) is False, "duas casas só na primeira jogada"


def testar_peao_nao_anda_para_tras_nem_de_lado():
    t = tabuleiro_vazio()
    t[4][4] = "P"
    assert movimento_peao(t, (4, 4), (5, 4)) is False, "peão branco não anda para trás"
    assert movimento_peao(t, (4, 4), (4, 5)) is False, "peão não anda de lado"

    t = tabuleiro_vazio()
    t[3][3] = "p"
    assert movimento_peao(t, (3, 3), (2, 3)) is False, "peão preto não anda para trás"


def testar_peao_bloqueios():
    t = tabuleiro_vazio()
    t[4][4] = "P"
    t[3][4] = "p"
    assert movimento_peao(t, (4, 4), (3, 4)) is False, "peão não captura de frente"

    t = criar_tabuleiro()
    t[5][4] = "c"
    assert movimento_peao(t, (6, 4), (4, 4)) is False, "peão não pula peça ao andar duas casas"

    t = criar_tabuleiro()
    t[4][4] = "p"
    assert movimento_peao(t, (6, 4), (4, 4)) is False, "duas casas com o destino ocupado"


def testar_peao_captura():
    t = tabuleiro_vazio()
    t[4][4] = "P"
    t[3][5] = "p"
    assert movimento_peao(t, (4, 4), (3, 5)) is True, "peão branco captura na diagonal"
    assert movimento_peao(t, (4, 4), (3, 3)) is False, "diagonal vazia não é movimento"

    t[3][3] = "T"
    assert movimento_peao(t, (4, 4), (3, 3)) is False, "peão não captura peça da própria cor"

    t = tabuleiro_vazio()
    t[3][3] = "p"
    t[4][4] = "P"
    assert movimento_peao(t, (3, 3), (4, 4)) is True, "peão preto captura na diagonal"


# ---------------------------------------------------------------------------
# CAPTURAS
# ---------------------------------------------------------------------------

def testar_mesma_cor():
    assert mesma_cor("P", "T") is True, "duas brancas"
    assert mesma_cor("p", "t") is True, "duas pretas"
    assert mesma_cor("P", "t") is False, "branca e preta"
    assert mesma_cor("t", "P") is False, "preta e branca"
    assert mesma_cor("P", vazio) is False, "casa vazia não tem cor"
    assert mesma_cor(vazio, vazio) is False, "duas casas vazias"


def testar_captura_permitida():
    t = tabuleiro_vazio()
    t[4][4] = "T"
    t[4][6] = "p"
    t[4][1] = "P"
    assert captura_permitida(t, (4, 4), (4, 6)) is True, "captura de peça adversária"
    assert captura_permitida(t, (4, 4), (4, 1)) is False, "não captura peça da mesma cor"
    assert captura_permitida(t, (4, 4), (5, 4)) is False, "destino vazio não é captura"
    assert captura_permitida(t, (0, 0), (4, 6)) is False, "origem vazia"
    assert captura_permitida(t, (4, 4), (9, 9)) is False, "destino fora do tabuleiro"

    t[3][4] = "r"
    assert captura_permitida(t, (4, 4), (3, 4)) is False, "o rei não pode ser capturado"

    t = tabuleiro_vazio()
    t[2][2] = "t"
    t[2][3] = "P"
    assert captura_permitida(t, (2, 2), (2, 3)) is True, "preta captura branca"


def testar_capturar_peca():
    t = tabuleiro_vazio()
    t[4][4] = "T"
    t[4][6] = "p"
    assert capturar_peca(t, (4, 4), (4, 6)) is True, "captura válida deve devolver True"
    assert t[4][6] == "T", "o atacante deve ocupar o destino"
    assert t[4][4] == vazio, "a origem deve ficar vazia"

    t = tabuleiro_vazio()
    t[4][4] = "T"
    t[4][1] = "P"
    assert capturar_peca(t, (4, 4), (4, 1)) is False, "captura da mesma cor deve falhar"
    assert t[4][1] == "P" and t[4][4] == "T", "o tabuleiro não pode mudar"

    t = tabuleiro_vazio()
    t[4][4] = "T"
    assert capturar_peca(t, (4, 4), (4, 6)) is False, "destino vazio não é captura"
    assert t[4][4] == "T" and t[4][6] == vazio, "o tabuleiro não pode mudar"


# ---------------------------------------------------------------------------
# TURNOS
# ---------------------------------------------------------------------------

def testar_turnos():
    resetar_turno()
    assert controlar_turno() == "brancas", "a partida começa com as brancas"

    sequencia = []
    for _ in range(6):
        sequencia.append(controlar_turno())
        trocar_turno()
    assert sequencia == ["brancas", "pretas", "brancas", "pretas", "brancas", "pretas"], \
        "os turnos devem alternar"

    # depois de 6 trocas o turno voltou para as brancas; a próxima troca dá "pretas"
    assert trocar_turno() == "pretas", "trocar_turno devolve o novo turno"
    resetar_turno()
    assert controlar_turno() == "brancas", "resetar_turno volta para as brancas"


# ---------------------------------------------------------------------------
# MOVIMENTOS INVÁLIDOS E INTEGRAÇÃO (main)
# ---------------------------------------------------------------------------

def testar_notacao():
    assert notacao_para_posicao("a8") == (0, 0), "a8"
    assert notacao_para_posicao("h1") == (7, 7), "h1"
    assert notacao_para_posicao("e2") == (6, 4), "e2"
    assert notacao_para_posicao("d4") == (4, 3), "d4"


def testar_jogadas_validas():
    t = criar_tabuleiro()
    assert validar_jogada(t, (6, 4), (4, 4), "brancas")[0] is True, "peão branco e2-e4"
    assert validar_jogada(t, (7, 6), (5, 5), "brancas")[0] is True, "cavalo g1-f3"
    assert validar_jogada(t, (1, 4), (3, 4), "pretas")[0] is True, "peão preto e7-e5"

    t = tabuleiro_vazio()
    t[4][4] = "C"
    t[2][3] = "p"
    assert validar_jogada(t, (4, 4), (2, 3), "brancas")[0] is True, "captura válida"


def testar_jogadas_invalidas():
    t = criar_tabuleiro()
    assert validar_jogada(t, (7, 0), (8, 0), "brancas")[0] is False, "destino fora do tabuleiro"
    assert validar_jogada(t, (7, 0), (-1, 0), "brancas")[0] is False, "índice negativo"
    assert validar_jogada(t, (4, 4), (3, 4), "brancas")[0] is False, "origem vazia"
    assert validar_jogada(t, (1, 4), (3, 4), "brancas")[0] is False, "brancas movendo peça preta"
    assert validar_jogada(t, (6, 4), (4, 4), "pretas")[0] is False, "pretas movendo peça branca"
    assert validar_jogada(t, (6, 4), (6, 4), "brancas")[0] is False, "origem igual ao destino"
    assert validar_jogada(t, (7, 0), (6, 0), "brancas")[0] is False, "destino com peça da mesma cor"
    assert validar_jogada(t, (6, 4), (3, 4), "brancas")[0] is False, "peão andando três casas"
    assert validar_jogada(t, (7, 6), (5, 6), "brancas")[0] is False, "cavalo fora do L"
    assert validar_jogada(t, (7, 0), (4, 0), "brancas")[0] is False, "torre atravessando peças"
    assert validar_jogada(t, (7, 2), (4, 5), "brancas")[0] is False, "bispo atravessando peças"

    t = tabuleiro_vazio()
    t[4][4] = "T"
    t[4][7] = "r"
    assert validar_jogada(t, (4, 4), (4, 7), "brancas")[0] is False, "o rei não pode ser capturado"


def testar_executar_jogada():
    resetar_turno()
    t = criar_tabuleiro()
    saida = io.StringIO()

    with redirect_stdout(saida):                    # esconde os prints da jogada
        feita = executar_jogada(t, "e2", "e4")
    assert feita is True, "jogada válida deve ser executada"
    assert t[4][4] == "P" and t[6][4] == vazio, "o tabuleiro deve ser atualizado"
    assert controlar_turno() == "pretas", "jogada válida troca o turno"

    with redirect_stdout(saida):
        feita = executar_jogada(t, "d2", "d4")      # peça branca na vez das pretas
    assert feita is False, "jogada inválida não deve ser executada"
    assert t[6][3] == "P" and t[4][3] == vazio, "o tabuleiro não pode mudar"
    assert controlar_turno() == "pretas", "jogada inválida não troca o turno"

    resetar_turno()


# ---------------------------------------------------------------------------
# EXECUÇÃO
# ---------------------------------------------------------------------------

TESTES = [
    ("Tabuleiro", [testar_criar_tabuleiro, testar_linhas_independentes,
                   testar_posicao_valida, testar_mover_peca]),
    ("Torre, bispo e dama", [testar_torre, testar_bispo, testar_dama]),
    ("Obstrução", [testar_caminho_livre, testar_obstrucao_torre_bispo_dama]),
    ("Rei e cavalo", [testar_rei, testar_cavalo]),
    ("Peão", [testar_peao_primeira_jogada, testar_peao_depois_da_primeira_jogada,
              testar_peao_nao_anda_para_tras_nem_de_lado, testar_peao_bloqueios,
              testar_peao_captura]),
    ("Capturas", [testar_mesma_cor, testar_captura_permitida, testar_capturar_peca]),
    ("Turnos", [testar_turnos]),
    ("Movimentos inválidos e integração", [testar_notacao, testar_jogadas_validas,
                                           testar_jogadas_invalidas,
                                           testar_executar_jogada]),
]


def executar_testes():
    """Roda todos os testes, mostra o resultado de cada um e um resumo no fim."""
    passaram = 0
    falharam = 0

    for grupo, funcoes in TESTES:
        print(grupo)
        for funcao in funcoes:
            try:
                funcao()
                print("  OK     " + funcao.__name__)
                passaram += 1
            except AssertionError as erro:
                print("  FALHOU " + funcao.__name__ + ": " + str(erro))
                falharam += 1

    print()
    print("Testes que passaram:", passaram)
    print("Testes que falharam:", falharam)
    return falharam == 0


if __name__ == "__main__":
    if not executar_testes():
        raise SystemExit(1)
