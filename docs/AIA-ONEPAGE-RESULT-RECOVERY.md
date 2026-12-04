# OnePage: consultar tentativa e recuperar resultado salvo

04/12/2026. Continuação da Agents #492, base `b0e821fbe49d259a507908d3371c2ce8b426a15e`.

## Capacidade entregue

O worker de execução registra a tentativa antes de enviar ao provedor. Até esta alteração, sua única interface pública também podia iniciar uma tentativa quando o registro estava ausente. Consultar o resultado exigia SQL manual ou reutilizar esse caminho com a credencial configurada.

`OnepageResponsesAttemptReader` e `tools/onepage_responses_read_result.php` acrescentam uma consulta separada. O leitor abre o ledger existente em modo somente leitura, confere a tarefa original, modelo, hashes e referência de rastreamento e reutiliza a mesma validação de recibo do worker. Não cria banco, schema, claim ou transporte e não consulta a chave do provedor.

Há duas operações:

- **Status:** devolve metadados da tentativa, sem copy, prompt ou resposta bruta.
- **Receipt:** devolve os bytes exatos de um recibo concluído e novamente validado. O Sites pode consumi-lo pelo contrato já existente.

Essa recuperação não resolve automaticamente uma tentativa incerta nem busca uma resposta que deixou de ser gravada. Ela permite distinguir o estado observado e recuperar apenas o resultado concluído presente no ledger.

## Interface do host privado

O host injeta somente estas configurações para a consulta:

| Variável | Uso |
| --- | --- |
| `IMAGINE_ONEPAGE_PROVIDER_MODEL` | Modelo exato da tarefa original. |
| `IMAGINE_ONEPAGE_PROVIDER_DB` | Caminho absoluto canônico do ledger persistente original, já existente. |

A tarefa original entra pelo stdin. O leitor conserva os limites e a validação do contrato atual, inclusive seu caráter fictício. Não aceita referência de tarefa isolada para pesquisar outros resultados.

```sh
php tools/onepage_responses_read_result.php status < tarefa-original.json
php tools/onepage_responses_read_result.php receipt < tarefa-original.json
```

O modo padrão, quando omitido, é `status`. Não há argumento para reset, remoção, nova chamada ou alteração de estado. `IMAGINE_ONEPAGE_PROVIDER_ENABLED` e `IMAGINE_ONEPAGE_PROVIDER_API_KEY` não são necessárias nem consultadas pelo leitor. O serviço deve continuar autorizando quem pode acessar os arquivos e receber o conteúdo recuperado.

O stdout contém exclusivamente o JSON no sucesso. Quando o recibo for salvo pelo host, o destino deve ser um arquivo privado novo, com criação exclusiva; o leitor não escolhe nem sobrescreve arquivos de saída.

## Estados e códigos de saída

| Estado observado | Status | Operação `receipt` |
| --- | --- | --- |
| `uninitialized` | Arquivo existente sem a tabela esperada; nada é inicializado. | Saída 3: `ONEPAGE_PROVIDER_RESULT_NOT_FOUND`. |
| `absent` | Não existe tentativa dessa tarefa neste ledger. | Saída 3: `ONEPAGE_PROVIDER_RESULT_NOT_FOUND`. |
| `started` | Tentativa reservada sem recibo concluído observado. | Saída 2: `ONEPAGE_PROVIDER_RECONCILIATION_REQUIRED`. |
| `indeterminate` | Tentativa cujo resultado permanece incerto. | Saída 2: `ONEPAGE_PROVIDER_RECONCILIATION_REQUIRED`. |
| `completed` | Recibo presente e validado novamente. | Saída 0: recibo original. |

Banco ausente, caminho inseguro, configuração inválida, binding divergente ou recibo corrompido produzem saída 1 e `ONEPAGE_PROVIDER_READ_DENIED`, sem exceção anterior ou diagnóstico bruto. A operação `status` usa saída zero quando consegue observar um dos estados válidos.

Ausência significa apenas ausência neste arquivo e nesta leitura. Um ledger trocado ou restaurado não demonstra que nunca houve chamada ao provedor. Nenhum status autoriza uma execução: `automaticRetryAllowed` é sempre `false`. O leitor nunca faz fallback para o worker de execução.

## Integridade e persistência

A seleção exige a mesma tarefa original, modelo e hash da requisição preparados pelo contrato atual. Recibos concluídos passam pela validação compartilhada com o replay do worker, incluindo chaves, tipos, identificadores, revisão, copy e digests. O retorno preserva os bytes armazenados; não remonta ou altera o recibo.

O arquivo precisa ser privado, sem symlinks ou diretórios ancestrais graváveis por grupo/outros. A consulta permite arquivo somente leitura do proprietário e não exige permissão de escrita. A conexão usa a opção SQLite de abertura somente leitura e `query_only`, sem inicialização de schema ou alteração de linhas.

O leitor usa o SQLite normalmente, preservando a visão das transações confirmadas em WAL. Não usa `immutable=1`, não muda o journal e não força checkpoint. Arquivos auxiliares WAL/SHM seguem as regras do SQLite e precisam permanecer junto ao ledger; o modo somente leitura não equivale a uma cópia isolada do arquivo principal. Veja a [documentação de leitura de bancos WAL](https://www.sqlite.org/wal.html#read_only_databases) e as [opções do driver PDO SQLite](https://www.php.net/manual/en/class.pdo-sqlite.php).

## Verificação

```sh
php tests/onepage-responses-process-worker-offline.php
php tests/onepage-responses-attempt-reader-offline.php
```

O primeiro comando verifica a regressão necessária após compartilhar a validação de recibos. O segundo verifica a nova capacidade usando o worker e o SQLite reais, com transporte fictício apenas para preparar estados. Em PHP 8.4.27 local passaram **54 verificações do worker e 69 do leitor**: estados, binding, corrupção, arquivos privados, ausência de mutação, resultado confirmado em WAL e cinco subprocessos do CLI real sem credencial. A CI dedicada usa PHP 8.3/8.4 sem segredos e sem chamada à API. O resultado no commit entregue é registrado na PR.

## Continuidade operacional

O host pode consultar um incidente sem habilitar o provedor e pode recuperar uma resposta concluída sem fornecer sua chave à operação de leitura. Continua responsável por identidade, autorização do pedido, custódia do ledger e acesso ao resultado. Fonte oficial do briefing, contrato editorial para conteúdo de clientes, modelo/orçamento e implantação permanecem etapas próprias; nenhuma dessas aprovações é criada por um recibo recuperado.
