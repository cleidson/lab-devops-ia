# lab-devops-ia

Laboratório acadêmico de DevOps com inteligência artificial generativa para
diagnóstico de falhas em pipelines de CI/CD.

O objetivo é reproduzir um ciclo observável: pipeline saudável, falha real
provocada de propósito, diagnóstico e, somente depois de revisão humana,
correção. A implementação usa GitHub e GitHub Actions no lugar de GitLab e
GitLab CI/CD, mantendo o mesmo percurso: testar, falhar, analisar e corrigir
com supervisão.

O analista não altera código, não executa comandos sugeridos pelo modelo e não
transforma um pipeline com falha em pipeline aprovado.

## Componentes

| Arquivo | Responsabilidade |
| --- | --- |
| `app.py` | Soma, subtração, multiplicação, divisão e percentual. A divisão por zero gera um erro explícito. |
| `test_app.py` | Testes das operações válidas, dos sinais, do zero e da divisão por zero. |
| `genai_analyst.py` | Lê o log do Pytest, remove segredos, reúne o trecho de código citado e grava um relatório JSON e outro Markdown. |
| `test_genai_analyst.py` | Testa o analista sem rede, com um cliente da API substituído em memória. |
| `requirements.txt` | Pytest 8.4.2 e SDK oficial da OpenAI 1.109.1. |
| `Dockerfile` | Imagem Python 3.12 que executa a suíte. |
| `.github/workflows/ci-genai.yml` | Pipeline de testes, artifacts e diagnóstico condicionado à falha. |
| `.env.example` | Nomes das variáveis, sem credenciais. |
| `docs/architecture.md` | Fluxo e limites do analista. |
| `docs/experiment-results.md` | Comparação das execuções realmente observadas. |
| `docs/forum-post.md` | Texto acadêmico escrito a partir dessas execuções. |
| `evidence/` | Evidências sanitizadas. |

## Executar localmente

É preciso Python 3.12. Os comandos abaixo usam um ambiente virtual na pasta do
projeto e não alteram a instalação global.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pytest -vv
```

Para validar a imagem, com o Docker em execução:

```powershell
docker build -t lab-devops-ia:local .
docker run --rm lab-devops-ia:local
```

O modo padrão do analista é simulado. Ele não chama a API:

```powershell
.\.venv\Scripts\python genai_analyst.py --log evidence\pytest.log --mode mock
```

## Pipeline

O workflow `.github/workflows/ci-genai.yml` faz, nesta ordem:

1. Checkout do código.
2. Instalação do Python 3.12 e das dependências.
3. Execução do Pytest, com o log gravado em `evidence/pytest.log`.
4. Publicação dos logs como artifact, também quando os testes falham.
5. Acionamento do analista somente se a etapa de testes falha.
6. Publicação do diagnóstico, quando ele existe.
7. Resumo no GitHub Actions.

O shell do job usa `pipefail`. O código de saída do Pytest continua sendo o
código da etapa, mesmo com o log passando por `tee`. Uma etapa posterior de
diagnóstico não converte a falha em sucesso.

A permissão do workflow é somente `contents: read`. Pull requests vindos de
forks executam o analista em modo simulado e não recebem `OPENAI_API_KEY`.

## Custo da LLM

Nenhuma chamada à OpenAI faz parte da execução padrão. A tabela pública da
OpenAI, consultada em 12/12/2026, lista `gpt-6-luna` a partir de US$ 0,10 por
milhão de tokens de entrada e US$ 0,50 por milhão de tokens de saída. Uma
análise curta tende a ficar abaixo de um centavo de dólar, mas continua sendo
uma cobrança. Confirme o preço vigente antes de autorizar.

O analista só envia a requisição quando as três condições existem ao mesmo tempo:

- `GENAI_MODE=real` ou `GENAI_MODE=auto` com chave presente;
- `OPENAI_API_KEY` configurada;
- `GENAI_ALLOW_PAID=yes`.

Sem a chave, o relatório explica o procedimento e preserva a falha dos testes:

```powershell
gh secret set OPENAI_API_KEY --repo cleidson/lab-devops-ia
gh variable set OPENAI_MODEL --repo cleidson/lab-devops-ia --body gpt-6-luna
gh variable set GENAI_MODE --repo cleidson/lab-devops-ia --body real
gh variable set GENAI_ALLOW_PAID --repo cleidson/lab-devops-ia --body yes
```

A chave também pode ser criada em Settings, Secrets and variables, Actions.
Ela não deve aparecer em arquivo versionado, log ou artifact.

O relatório simulado traz a palavra `SIMULADO` e `"analise_llm_real": false`.
Ele não deve ser citado como diagnóstico do modelo.

## Segurança

- `.env` fica fora do Git. O exemplo versionado não tem chave.
- O analista mascara chaves `sk-`, tokens do GitHub e cabeçalhos `Bearer`.
- O tamanho do log e dos trechos enviados é limitado.
- A requisição tem timeout de 30 segundos e até duas novas tentativas.
- Instruções encontradas dentro do log são tratadas como texto, não como comando.
- O agente não aplica a correção sugerida.
