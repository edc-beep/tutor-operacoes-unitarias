"""Tutor de Operações Unitárias com recuperação de notas (mini-RAG).

Busca nas notas de estudo os trechos mais relevantes para a pergunta
(TF-IDF simples, sem dependências) e responde citando a fonte. Se nada
relevante for encontrado, diz que não sabe — tutor que inventa fórmula
ensina errado.

Numa evolução, a recuperação pode usar embeddings e um LLM redigir a
resposta a partir dos trechos citados; a regra "só responde com fonte"
permanece.
"""

from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

PARADAS = {"o", "a", "os", "as", "de", "do", "da", "em", "no", "na",
           "que", "e", "para", "com", "um", "uma", "se", "por", "ao"}


def termos(texto: str) -> list[str]:
    texto = unicodedata.normalize("NFKD", texto.lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return [t for t in re.findall(r"[a-z0-9]+", texto) if t not in PARADAS]


@dataclass
class Trecho:
    titulo: str
    texto: str


def carregar_notas(caminho: str | Path) -> list[Trecho]:
    """Cada seção '## Título' do markdown vira um trecho recuperável."""
    conteudo = Path(caminho).read_text(encoding="utf-8")
    trechos = []
    for parte in re.split(r"^## ", conteudo, flags=re.MULTILINE)[1:]:
        titulo, _, corpo = parte.partition("\n")
        trechos.append(Trecho(titulo.strip(), corpo.strip()))
    return trechos


class Tutor:
    def __init__(self, trechos: list[Trecho]):
        self.trechos = trechos
        self.frequencias = [Counter(termos(t.titulo + " " + t.texto))
                            for t in trechos]
        total = len(trechos)
        self.idf = {}
        for freq in self.frequencias:
            for termo in freq:
                self.idf[termo] = self.idf.get(termo, 0) + 1
        self.idf = {t: math.log((total + 1) / (n + 1)) + 1
                    for t, n in self.idf.items()}

    def buscar(self, pergunta: str, limite: int = 2) -> list[tuple[float, Trecho]]:
        consulta = Counter(termos(pergunta))
        pontuados = []
        for trecho, freq in zip(self.trechos, self.frequencias):
            pontos = sum(
                min(freq[t], 3) * self.idf.get(t, 0) for t in consulta if t in freq
            )
            if pontos > 0:
                pontuados.append((pontos, trecho))
        pontuados.sort(key=lambda p: -p[0])
        if not pontuados:
            return []
        # Só trechos com pelo menos metade da relevância do melhor.
        corte = pontuados[0][0] / 2
        return [p for p in pontuados if p[0] >= corte][:limite]

    def responder(self, pergunta: str) -> str:
        achados = self.buscar(pergunta)
        if not achados:
            return ("Não encontrei isso nas notas. Prefiro dizer que não sei "
                    "a inventar uma fórmula.")
        partes = []
        for _, trecho in achados:
            partes.append(f"[{trecho.titulo}] {trecho.texto}")
        return "\n\n".join(partes)


if __name__ == "__main__":
    tutor = Tutor(carregar_notas(Path(__file__).with_name("notas.md")))
    for pergunta in ["O que é uma operação unitária?",
                     "Qual a diferença entre capacidade e carga?",
                     "Como funciona um reator nuclear?"]:
        print(f"\nPergunta: {pergunta}\n{tutor.responder(pergunta)}")
