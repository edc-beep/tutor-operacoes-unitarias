from pathlib import Path

from tutor import Tutor, carregar_notas

TUTOR = Tutor(carregar_notas(Path(__file__).with_name("notas.md")))


def test_encontra_operacao_unitaria():
    resposta = TUTOR.responder("O que é uma operação unitária?")
    assert "etapa física" in resposta


def test_capacidade_e_carga():
    resposta = TUTOR.responder("Diferença entre capacidade e carga?")
    assert "[Capacidade e carga]" in resposta


def test_sem_fonte_nao_inventa():
    resposta = TUTOR.responder("Como funciona um reator nuclear?")
    assert "não sei" in resposta
