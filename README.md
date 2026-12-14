# Tutor de Operações Unitárias com RAG

Tutor de estudo para Engenharia Química que responde **só com base nas
notas**, citando a seção de onde tirou cada trecho. Se a resposta não está
nas notas, ele diz que não sabe — tutor que inventa fórmula ensina errado.

## Como funciona

- As notas (`notas.md`, resumos próprios) são divididas por seção.
- A busca usa TF-IDF implementado do zero, sem dependências, para o
  mecanismo de recuperação ficar visível e testável.
- Numa evolução, embeddings + LLM podem redigir a resposta a partir dos
  trechos citados; a regra "só responde com fonte" permanece.

Projeto de estudo que junta Engenharia Química e IA aplicada, mostrando
RAG funcionando de ponta a ponta em escala pequena, sobre notas próprias
de Operações Unitárias.

## Como rodar

```bash
python tutor.py   # perguntas de exemplo
pytest            # testes, incluindo o de não inventar resposta
```

Somente biblioteca padrão do Python.
