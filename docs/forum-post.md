# Uso de IA generativa para diagnosticar uma falha de CI

Este registro descreve o que executei até o gate de revisão humana. A correção
ainda não foi aplicada, e a API da OpenAI não foi chamada. Onde o resultado é
simulado, isso está dito com esse nome.

O repositório está em https://github.com/cleidson/lab-devops-ia, privado, na
minha conta pessoal. O nome pedido para esta entrega foi `lab-devops-ia`.

## Execução

Implementei uma aplicação pequena em Python 3.12, com soma, subtração,
multiplicação, divisão e percentual, mais a suíte Pytest e um analista que lê
o log quando os testes falham. O ambiente local usou um virtualenv. A imagem
Docker foi construída depois de iniciar o Docker Desktop, que estava parado:
dentro da imagem passaram 33 testes e 1 foi ignorado, porque o workflow não
entra na imagem.

No GitHub Actions, a primeira execução ficou verde:

https://github.com/cleidson/lab-devops-ia/actions/runs/49041681089

O commit foi `dc1a3552873ca751b54f0fa14420dee1497cdc1d`. O Pytest registrou
`34 passed in 0.62s`. O job durou 18 segundos, das 23:43:10 às 23:43:28 UTC.
As etapas de diagnóstico foram ignoradas e nenhum `diagnostico.md` foi gerado.

## A falha

Na branch `experiment/intentional-failure` troquei, só em `multiplicar`, o
produto pela soma. Não alterei os testes. O pipeline falhou de propósito:

https://github.com/cleidson/lab-devops-ia/actions/runs/49041864245

O commit foi `00007a84d46ff3e15750cfa6294b96209fa0f508`. O resumo foi
`3 failed, 31 passed in 0.77s`. O job durou 17 segundos e terminou com
`failure`. Os casos reprovados foram:

- `multiplicar(3, 4)` devolveu `7`, e o teste esperava `12`;
- `multiplicar(-3, 4)` devolveu `1`, e o teste esperava `-12`;
- `multiplicar(8, 0)` devolveu `8`, e o teste esperava `0`.

O caso `multiplicar(0, 0)` continuou verde. Soma e produto coincidem nesse
ponto, então um único teste com zeros não teria exposto o defeito.

## Análise com IA generativa

O analista foi acionado só nessa segunda execução. O relatório publicado como
artifact está em `evidence/wave-2/` e se identifica como `SIMULADO`. Os campos
`analise_llm_real` e `chamada_llm_realizada` são `false`. Modelo, duração e
tokens vieram nulos porque não houve requisição.

Ele acertou o que está escrito no log: os três testes, a função `multiplicar`
e as asserções. Também leu `app.py`, e o trecho contém `return a + b`. Mesmo
assim, o texto do relatório não atribui causa raiz e não propõe correção.
Essa recusa é do modo simulado, não uma conclusão de modelo.

Uma pessoa, com o mesmo log e o mesmo trecho, vê que os números obtidos são as
somas e que o teste pede os produtos. A correção que eu sustentaria é restaurar
`return a * b`, sem mexer nos testes. Ainda não fiz essa alteração: o gate
humano está aberto.

## O que a IA acrescenta, e onde ela não basta

Um relatório estruturado encurta a leitura do log e separa evidência de
hipótese. Isso ajuda quando a falha é grande e o log é longo. Nesta execução,
porém, a parte que eu precisava para decidir — a causa e a correção — não veio
do modelo, porque a chamada paga estava bloqueada. Tratar o relatório simulado
como se fosse a LLM teria sido um falso resultado.

Mesmo numa análise real, o modelo pode citar um arquivo que não está no log ou
sugerir uma mudança que quebra outro caso. Por isso o pipeline continua
vermelho depois do diagnóstico, e nenhuma sugestão é aplicada sozinha. A
validação continua sendo a suíte de testes e a revisão de quem vai publicar a
correção.

## GitHub Actions no lugar do GitLab CI

O laboratório de referência do curso usa GitLab CI/CD. Usei GitHub Actions
porque a conta autenticada é do GitHub e o objetivo pedagógico é o mesmo:
executar os testes a cada push, guardar o log, disparar a análise só na falha
e preservar o status vermelho. O workflow faz o papel do pipeline, o secret
faz o papel da variável mascarada e o artifact faz o papel do artefato do job.

## Pendência

Falta a correção, uma nova execução verde na branch de experimento e, se a
chamada paga for autorizada, um diagnóstico real da LLM sobre este mesmo log.
Até lá, não descrevo a integração com a OpenAI como validada.
