# OnePage: transporte Responses e execução persistente

03/12/2026. Continuação da PR #490 (`8d9e78b2d359ba4e1f8cc74bf4328734dda507df`).

Atualização posterior à PR #491: o contrato foi alinhado ao consumidor Sites R44. Botão de até 80 caracteres; `http://`, `https://`, `javascript:` e `data:` recusados na copy; orçamento de 4.096 bytes também conferido com o escaping do Sites. O replay verifica novamente esse contrato. Um resultado histórico incompatível é recusado sem novo envio ao provedor.

## Resultado e limite desta entrega

O código agora contém transporte HTTP de produção para a Responses API e um executável separado que registra uma tentativa antes de enviá-la. Esta entrega foi verificada somente com entradas fictícias, banco SQLite real e respostas simuladas. O transporte não foi acionado contra a OpenAI, nenhuma credencial real foi consultada e não houve implantação.

A entrada permanece o contrato fechado `sites.onepage-agent-task.v1`, com os mesmos três hints fictícios e `agentVersion=imagine.onepage-agent.mock.v1`. Não aceita briefings arbitrários de clientes. O novo retorno é `sites.onepage-provider-response.v1`, identificado por `workerVersion=imagine.onepage-responses-worker.v1`; ele não se faz passar pelo retorno mock antigo. O consumidor Sites foi entregue nas PRs [#649](https://github.com/rafhael100/imagine-sites/pull/649) e [#650](https://github.com/rafhael100/imagine-sites/pull/650). A fonte editorial operacional do Portal e um contrato apropriado para conteúdo de clientes continuam pendentes.

## Componentes

| Arquivo | Responsabilidade |
| --- | --- |
| `OnepageJson.php` | Decodificar JSON limitado e recusar chaves duplicadas, inclusive após escapes. |
| `OnepageResponsesStructuredBoundary.php` | Montar o pedido estruturado e validar/normalizar a resposta. Não acessa a rede. |
| `OnepageResponsesHttpTransport.php` | Fazer uma tentativa ao endpoint fixo, com TLS e limites. |
| `OnepageResponsesProcessWorker.php` | Registrar a tentativa, impedir reenvio e salvar o recibo validado. |
| `tools/onepage_responses_process_worker.php` | Ler uma tarefa de stdin e devolver um recibo em stdout, quando o serviço estiver habilitado. |

O transporte usa `https://api.openai.com/v1/responses`, conexão de até 5 segundos, duração total de até 30 segundos, até 4.096 bytes de pedido e até 16.384 bytes de resposta/cabeçalhos. Não segue redirects e não faz retry. O pedido mantém `store=false`, `stream=false`, saída estruturada `sites.ai-copy.v1` e teto de 700 tokens de saída, incluindo raciocínio. Não seleciona modelo nem usa ferramentas.

O validador aceita variações legítimas de serialização JSON e normaliza a copy somente depois de verificar os campos. Aceita `logprobs: []` e itens auxiliares de raciocínio, que são descartados. Recusa chaves duplicadas, ferramentas, recusa do modelo, resposta incompleta, múltiplas mensagens, HTML, campos extras de autoridade e uso de tokens inconsistente. O modelo devolvido deve ser exatamente o configurado; usar um alias que devolva outro identificador exige revisão antes do ensaio.

## Estado persistente e concorrência

| Estado | Significado | Nova tentativa com a mesma tarefa |
| --- | --- | --- |
| `started` | Claim confirmada antes da rede; a resposta ainda não foi gravada. | Bloqueada; é necessário conferir a tentativa existente. |
| `completed` | Resposta validada e recibo persistido. | Devolve o mesmo recibo, sem chamar o provedor. |
| `indeterminate` | Houve erro, timeout, saída inválida ou falha depois da claim. | Bloqueada; requer reconciliação. |

O `BEGIN IMMEDIATE` serializa a claim no SQLite. A transação é confirmada antes da rede e não segura o lock durante a chamada. Uma interrupção entre envio e gravação deixa `started`; isso também bloqueia o reenvio. Não existe expiração automática que autorize uma segunda chamada.

A identidade é a combinação de `taskRef`, digest dos bytes da tarefa, modelo e digest do pedido. Reutilizar a tarefa com outro briefing, revisão, correlação ou modelo é recusado. O replay revalida os vínculos do recibo e o digest da copy. O banco guarda hashes, identificadores, estado, timestamps e o resultado aceito; não guarda a chave, prompt bruto, envelope bruto ou exceção do provedor.

**Escopo da deduplicação:** mesma `taskRef`, mesmo banco persistente, no mesmo serviço. O consumidor deve conservar a referência em reenvios. Outro banco, restauração que apague claims ou nova referência pode representar outra execução. SQLite deve ficar em disco local persistente, fora de diretórios temporários compartilhados; este incremento não implementa coordenação entre vários bancos/hosts nem orçamento agregado.

`X-Client-Request-Id` e `x-request-id` servem para rastrear a tentativa. Não são uma garantia de idempotência da API. Após timeout, preserve o banco e consulte a tentativa antes de decidir qualquer novo pedido. O [leitor separado](AIA-ONEPAGE-RESULT-RECOVERY.md) permite consultar o estado e recuperar um recibo concluído sem chave ou nova chamada. Não há comando para apagar claims, resetar estados ou reconciliar automaticamente resultados incertos.

## Configuração do serviço

Requer PHP 8.3/8.4 com `mbstring`, `curl` e `pdo_sqlite`. O executável fica desabilitado por padrão e não usa a variável genérica `OPENAI_API_KEY`.

| Variável | Origem e finalidade |
| --- | --- |
| `IMAGINE_ONEPAGE_PROVIDER_ENABLED` | `1` apenas na configuração do serviço autorizado. Qualquer outro valor mantém o executável desligado. |
| `IMAGINE_ONEPAGE_PROVIDER_MODEL` | Identificador exato do modelo aprovado pelo responsável do serviço. Sem padrão implícito. |
| `IMAGINE_ONEPAGE_PROVIDER_API_KEY` | Injeção privada de credencial exclusiva pelo ambiente do serviço. Nunca argumento de CLI, arquivo versionado ou dado da tarefa. |
| `IMAGINE_ONEPAGE_PROVIDER_DB` | Caminho absoluto de arquivo persistente existente e dedicado ao serviço. |

O arquivo deve ser provisionado pelo responsável técnico com modo `0600` em diretório de serviço. O CLI rejeita links e escrita por grupo/outros nos diretórios ancestrais. Não use `/tmp`, `:memory:`, banco compartilhado entre ambientes nem uma cópia descartável por processo. O schema é criado no arquivo previamente provisionado ao iniciar o worker. Credencial malformada é recusada antes de abrir o banco.

Com a configuração injetada pelo serviço, a interface é:

```sh
php tools/onepage_responses_process_worker.php < tarefa.json > recibo.json
```

O stdout contém somente um recibo no sucesso. Erros imprimem um código sanitizado no stderr:

- `ONEPAGE_PROVIDER_DISABLED`, saída 1: execução desligada.
- `ONEPAGE_PROVIDER_DENIED`, saída 1: configuração, tarefa, conflito ou integridade inválida.
- `ONEPAGE_PROVIDER_RECONCILIATION_REQUIRED`, saída 2: tentativa registrada; não reenviar automaticamente.

As variáveis são configuração de um host confiável, não substituem autenticação ou autorização. O host deverá autenticar o consumidor, autorizar a empresa/pedido, reservar orçamento e garantir a origem do briefing antes de admitir uma tarefa futura de cliente. O recibo não aprova compra, publicação, entrega ou campanha.

## Verificação executável

```sh
php tests/onepage-copy-process-worker-offline.php
php tests/onepage-responses-structured-boundary-offline.php
php tests/onepage-responses-http-transport-offline.php
php tests/onepage-responses-process-worker-offline.php
```

Verificação local PHP 8.4.27: **20 + 78 + 35 + 54 = 187 verificações**. Cobrem compatibilidade do mock, respostas da API, limites do transporte, gravação anterior à chamada, duas conexões sobrepostas, replay após reabrir o banco, conflitos de revisão/modelo, interrupção, timeout, recibo corrompido e preflight de configuração. Os testes de transporte substituem funções cURL no processo; não provam comunicação TLS com a OpenAI. Os testes do executável nunca entregam tarefa válida ao transporte real. O workflow da PR verifica PHP 8.3 e 8.4 sem segredos.

## Referências técnicas

- [Responses: criação e campos de resposta](https://developers.openai.com/api/reference/resources/responses/methods/create).
- [Autenticação e identificadores de requisição](https://developers.openai.com/api/reference/overview).

## Próxima integração

1. Provisionar/confirmar o serviço privado e seu modelo/orçamento/credencial específicos, mediante a autorização operacional correspondente.
2. Executar um ensaio único com a tarefa fictícia e guardar a evidência sanitizada da tentativa e do resultado.
3. Ligar a fonte aprovada do briefing no Portal ao consumidor Sites e a um contrato de tarefa apropriado, preservando identidade, revisão e referência em reenvios.
4. Validar a prévia privada do mesmo pedido e o fluxo de aprovação existente antes de qualquer publicação.

Essas etapas operacionais não estão marcadas como concluídas por esta alteração.
