# Resultados dos experimentos

Os dados abaixo foram lidos das execuções do GitHub Actions e dos artifacts
baixados. A correção ainda não foi aplicada. A API da OpenAI não foi chamada.

## Comparação

| | Pipeline saudável | Falha intencional | Correção |
| --- | --- | --- | --- |
| Cenário | Suíte completa no commit inicial | `multiplicar` passou a somar, sem mudança nos testes | Não executado |
| Branch | `main` | `experiment/intentional-failure` | — |
| URL | https://github.com/cleidson/lab-devops-ia/actions/runs/49041681089 | https://github.com/cleidson/lab-devops-ia/actions/runs/49041864245 | — |
| SHA | `dc1a3552873ca751b54f0fa14420dee1497cdc1d` | `00007a84d46ff3e15750cfa6294b96209fa0f508` | — |
| Testes executados | 34 | 34 | — |
| Aprovados | 34 | 31 | — |
| Reprovados | 0 | 3 | — |
| Resumo do Pytest | `34 passed in 0.62s` | `3 failed, 31 passed in 0.77s` | — |
| Status do pipeline | `success` | `failure` | — |
| Início e fim do job | 2026-12-12T23:43:10Z a 2026-12-12T23:43:28Z | 2026-12-12T23:45:14Z a 2026-12-12T23:45:31Z | — |
| Duração do job | 18 s | 17 s | — |
| Acionamento da IA | Não. As duas etapas de diagnóstico ficaram `skipped` | Sim. A etapa "Diagnosticar falha com GenAI" terminou `success` | — |
| Diagnóstico | Nenhum arquivo `diagnostico.md` foi gerado | Relatório em modo `simulado` | — |
| Tempo de diagnóstico da LLM | Não se aplica | Não medido: nenhuma chamada foi feita. O JSON traz `duracao_segundos: null` | — |
| Modelo | Não usado | `null` | — |
| Tokens | Não usados | `null` | — |

## O que a falha mostrou

Os três testes reprovados no runner, copiados de `evidence/wave-2/pytest.log`:

- `test_multiplicar_positivos`: esperava `12`, obteve `7` em `multiplicar(3, 4)`.
- `test_multiplicar_negativos`: esperava `-12`, obteve `1` em `multiplicar(-3, 4)`.
- `test_multiplicar_por_zero`: esperava `0`, obteve `8` em `multiplicar(8, 0)`.

`test_multiplicar_zero_por_zero` continuou aprovado. `0 + 0` e `0 * 0` produzem o mesmo resultado, então esse caso não revela a troca do operador.

O job permaneceu com conclusão `failure` depois do diagnóstico. A etapa de análise não transformou o pipeline em aprovado.

## O que o analista devolveu

O artifact `genai-diagnosis` está em `evidence/wave-2/`. O JSON registra:

- `modo`: `simulado`
- `analise_llm_real`: `false`
- `chamada_llm_realizada`: `false`
- `alterou_codigo`: `false`
- `modelo`: `null`
- `tokens`: `null`

O relatório lista os três testes, a função `multiplicar` e as linhas `assert` do log. No campo de causa raiz, o texto é explícito: o modo simulado não atribui causa raiz. Também não propõe correção.

O mesmo relatório leu `app.py` porque `test_app.py` importa esse módulo. O trecho lido contém `return a + b` dentro de `multiplicar`. Essa leitura é um artefato observado. A inferência de que a soma substituiu o produto não foi feita pelo analista; fica para a avaliação humana.

## Limitações observadas nesta execução

- O zip do artifact da execução saudável não pôde ser baixado: a transferência para o storage do Actions falhou duas vezes com `TLS handshake timeout`. O resumo `34 passed in 0.62s` e a ausência do diagnóstico vêm do log do job, salvo em `evidence/wave-1/job.log`. Nesse log, a publicação do diagnóstico registra que `diagnostico.md` e `diagnostico.json` não existiam.
- O log com `--tb=short` não contém a palavra `AssertionError`. Por isso a classificação ficou como informação não disponível, embora as linhas `assert` estejam no log.
- O acompanhamento de imports tratou `import pytest` como módulo local e registrou `pytest.py` em `arquivos_citados_ausentes`. Esse arquivo não faz parte do repositório.
- As actions oficiais usadas emitiram um aviso de que Node.js 20 está obsoleto e foi forçado para Node.js 24. O aviso não reprovou o job.
- Na criação do repositório, a API GraphQL do GitHub excedeu o tempo de handshake. A criação foi concluída pela API REST.

## Resultado simulado e resultado obtido

O relatório da wave 2 é simulado: a heurística local reorganizou o log e não consultou um modelo. Os números de testes, os SHAs, as URLs e os horários são os retornados pelo GitHub para estas duas execuções.

## Avaliação humana, ainda sem correção

A alteração sugerida por esta revisão, e ainda não aplicada, é devolver a multiplicação:

```python
def multiplicar(a: float, b: float) -> float:
    return a * b
```

O código atual, no SHA `00007a84d46ff3e15750cfa6294b96209fa0f508`, está assim:

```python
def multiplicar(a: float, b: float) -> float:
    return a + b
```

Os valores obtidos coincidem com a soma: `3 + 4 = 7`, `-3 + 4 = 1` e `8 + 0 = 8`. Os testes pedem o produto. A correção fica restrita a essa linha. Os testes originais permanecem. A validação prevista é executar a suíte de novo e obter 34 aprovações, sem apagar o histórico da execução que falhou.
