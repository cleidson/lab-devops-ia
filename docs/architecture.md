# Arquitetura

O laboratório demonstra um pipeline de integração contínua que executa testes
e, somente quando esses testes falham, pede um diagnóstico a um analista.
O analista lê artefatos já produzidos. Ele não corrige o código.

O curso de referência usa GitLab CI/CD. Aqui o mesmo percurso pedagógico é
feito com GitHub Actions: o workflow corresponde ao pipeline, os steps
correspondem aos estágios, os secrets correspondem às variáveis mascaradas e
os artifacts correspondem aos artefatos do job.

```mermaid
flowchart TD
    push[Push ou pull request] --> checkout[Checkout]
    checkout --> python[Python 3.12 e dependências]
    python --> testes[Pytest com log em arquivo]
    testes -->|aprovado| fim[Job aprovado e agente não acionado]
    testes -->|falhou| origem{Código confiável?}
    origem -->|push ou PR do mesmo repositório| analista[genai_analyst.py]
    origem -->|pull request de fork| simulado[Analista em modo simulado, sem secret]
    analista --> modo{Modo e autorização de custo}
    modo -->|mock, sem chave ou sem autorização| heuristica[Relatório simulado ou indisponível]
    modo -->|real, chave e GENAI_ALLOW_PAID| openai[API da OpenAI]
    heuristica --> artifacts[Artifacts e resumo do job]
    simulado --> artifacts
    openai --> artifacts
    artifacts --> status[Job permanece com falha]
```

## Componentes

| Arquivo | Responsabilidade |
| --- | --- |
| `app.py` | Operações matemáticas usadas como aplicação de exemplo. |
| `test_app.py` | Testes que descrevem o comportamento esperado. |
| `genai_analyst.py` | Lê o log, sanitiza os dados e escreve o diagnóstico. |
| `test_genai_analyst.py` | Testa o analista com a API substituída por um dublê. |
| `.github/workflows/ci-genai.yml` | Executa os testes e aciona o analista só depois de uma falha. |
| `Dockerfile` | Executa a suíte em uma imagem Python 3.12. |
| `docs/` | Arquitetura, resultados observados e postagem acadêmica. |
| `evidence/` | Evidências sanitizadas das execuções. |

## Limites do analista

- Log e código-fonte entram no prompt como dados não confiáveis.
- Arquivo, função, teste e evidência só permanecem no relatório quando aparecem nos artefatos.
- Causa raiz e sugestão de correção, quando vierem da LLM, são hipóteses.
- O modo simulado é rotulado como `SIMULADO` e não é apresentado como resposta da LLM.
- A chamada paga exige `GENAI_ALLOW_PAID=yes`. Sem essa autorização, nenhuma requisição é enviada.
- Timeout de 30 segundos e no máximo 2 novas tentativas do SDK.
- O log enviado é limitado a 12 mil caracteres, preservando o final, onde o Pytest resume a falha.
- O processo termina depois de gravar o relatório. Não há aplicação automática de correção.
