# Imagine Operador de Voz

> **Cópia para publicação no GitHub — 23/12/2026.** O diagnóstico histórico de uma conta específica foi substituído por orientação geral de verificação. Os requisitos de produto e as condições comerciais documentadas permanecem preservados.

## Especificação de produto e orientação de implementação para o Work

**Versão:** 1.0  
**Data:** 23/12/2026, horário de Brasília  
**Responsável pelo produto:** Rafhael Lopes Melo, Imagine Comunicação Digital  
**Estado:** definição documentada para implementação futura. Integração, homologação e lançamento comercial pendentes.  
**Escopo desta entrega:** documentação. Não representa implantação, habilitação de conta, migração de número, envio de mensagens ou realização de chamadas.

## 1. Decisões e limites desta versão

A Imagine deve operar seus serviços de rotina por agentes de IA. O cliente interage pelos sistemas, sem reuniões humanas obrigatórias no briefing, na produção ou no acompanhamento. O Faísca será a interface de atendimento da Imagine; a voz deve compartilhar contexto, permissões e solicitações com os canais escritos.

O primeiro caso de uso é receber chamadas de clientes pelo WhatsApp empresarial da Imagine. O cliente liga, o Faísca se identifica como assistente virtual, entende a necessidade, consulta informações permitidas e registra ou encaminha ações aos sistemas. Cada ação precisa ter resultado verificável.

O usuário também propôs comercializar esse atendimento para outras empresas. Esta especificação incorpora uma arquitetura multiempresa desde o início, com o atendimento interno da Imagine como primeiro ambiente de validação. A mesma base tecnológica atenderá operadores contratados por clientes, com configuração, dados, número empresarial e consumo próprios.

| Item | Situação registrada |
|---|---|
| Operação rotineira autônoma, interação pelos sistemas e ausência de reuniões | Diretriz do usuário |
| Documentar o atendimento do Faísca por voz para implementação posterior pelo Work | Solicitado pelo usuário |
| Oferecer operadores de voz para empresas clientes | Direção de produto incorporada à documentação |
| Integração do módulo com Imagine WhatsApp e Imagine Agentes de IA | Arquitetura recomendada nesta especificação |
| Preço, implantação, franquia, excedentes e simultaneidade comercial | Pendentes de definição; nenhum valor aprovado |
| Disponibilidade atual do número comercial e atendimento autônomo concluído | Não confirmados nesta entrega |
| Chamadas de saída para contatos e publicação em produção | Fora da execução desta tarefa |

O nome comercial sugerido é **Imagine Operador de Voz**. O Faísca é a identidade do atendimento da Imagine; uma empresa contratante poderá configurar outro nome, voz e apresentação. A criação de uma nova aplicação independente, outro login ou outra administração não é requisito desta versão.

O primeiro escopo implementável recebe chamadas de voz. Chamadas de saída, telefonia convencional, vídeo e avatares em chamada não estão implicitamente incluídos. Cada expansão precisa de escopo, compatibilidade e autorização próprios.

## 2. Produto oferecido a outras empresas

O cliente contrata um operador de IA para atender o próprio público por voz. O operador recebe chamadas no número empresarial autorizado, responde com base no conhecimento da contratante e utiliza somente as integrações habilitadas para ela.

Exemplos de funções configuráveis: explicar produtos e serviços; informar horários e condições comerciais publicadas; consultar pedidos após identificação adequada; coletar dados para um orçamento; registrar uma solicitação; consultar horários em uma agenda integrada; e orientar o cliente a concluir uma confirmação no ambiente autenticado.

Essas funções constituem capacidades a implementar e testar. Não devem ser divulgadas como integrações prontas antes da validação correspondente. O operador não presume acesso ao CRM, ao financeiro ou à agenda apenas porque a empresa possui uma assinatura.

Uma segmentação comercial possível, ainda sem nomes ou preços aprovados, é:

| Perfil de capacidade proposto | Escopo |
|---|---|
| Recepção | Informações públicas, qualificação inicial e registro de interessados |
| Atendimento | Recepção e consultas a pedidos ou projetos após autenticação |
| Operação | Atendimento e execução de ações autorizadas, com confirmações quando exigidas |

Esses perfis não substituem o dimensionamento separado de números, operadores, minutos, simultaneidade e integrações. Um operador configurado não equivale necessariamente a uma única chamada simultânea; a capacidade é definida pelo contrato e pelo ambiente.

### 2.1 Integração com o ecossistema

| Componente | Responsabilidade proposta |
|---|---|
| Imagine Conta e Portal | Identidade, organização, contrato, permissões e confirmações |
| Central Financeira | Assinaturas, franquias, consumo faturável, adicionais e faturas por empresa |
| Imagine WhatsApp | Conexão do número, canal de chamadas, eventos e histórico autorizado |
| Imagine Agentes de IA | Identidade do operador, conhecimento, instruções, ferramentas e avaliação |
| Módulo de voz | Sessão de áudio, conversa, limites, métricas e consumo |
| CRM ou sistema da contratante | Dados e operações acessados por integrações autorizadas |

O catálogo deve identificar quais dependências estão incluídas no pacote. Um conector já contratado não deve ser cobrado novamente pelo mesmo direito de uso. A contratação poderá reunir os componentes em uma oferta única, preservando um login e uma administração coerentes.

A própria Imagine deve ser um ambiente de empresa na mesma estrutura de isolamento, sem regras de cliente especial embutidas no código para contornar autorização ou medição.

### 2.2 Modelo comercial recomendado, ainda sem preços

A estrutura sugerida combina implantação, mensalidade por configuração contratada, franquia de consumo e limites de simultaneidade. Integrações especiais e números adicionais podem alterar o escopo. Todos esses valores e quantitativos permanecem pendentes.

| Elemento | Definição que falta fechar antes da venda |
|---|---|
| Implantação | Configuração, organização da base, conexão e testes incluídos |
| Mensalidade | Quantidade de operadores, marcas, números e integrações |
| Franquia | Unidade de medição, quantidade, ciclo e tratamento de saldo |
| Excedente | Preço, autorização, teto de gasto e aviso de consumo |
| Simultaneidade | Chamadas simultâneas e comportamento quando a capacidade acaba |
| Atendimento ao contratante | Canais, cobertura e tratamento de incidentes |

Não anunciar consumo ilimitado. A oferta deve distinguir o Faísca atendendo os clientes da própria Imagine do operador contratado para atender o público de outra empresa. O primeiro é parte da experiência interna; o segundo possui configuração e custos atribuídos à contratante.

## 3. Viabilidade oficial e condições externas

A FAQ oficial da Meta confirma que agentes de IA podem conversar diretamente com clientes em chamadas de WhatsApp. A plataforma fornece o fluxo de mídia, e a aplicação da empresa integra o processamento de voz. Essa confirmação estabelece viabilidade, não comprova a instalação da solução Imagine. [Meta: atendimento por IA](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/faq)

Segundo a documentação consultada em 23/12/2026, a Calling API exige número em uso na Cloud API, chamadas habilitadas, aplicativo com acesso e permissões adequadas e capacidade diária de mensagens de pelo menos 2.000 destinatários únicos. Esse requisito é uma capacidade liberada pela Meta; não é uma obrigação de disparar mensagens. Números públicos de teste e sandbox têm condições próprias. [Meta: requisitos de chamadas](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling)

No modo de coexistência entre aplicativo WhatsApp Business e Cloud API, a tabela oficial informa que chamadas de voz e vídeo continuam no aplicativo, mas não são suportadas pela API desse modo. O Work deve verificar o modo do número escolhido antes de planejar sua utilização. Uma eventual migração de número exige tratamento específico, incluindo impacto operacional. [Meta: coexistência](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users)

As chamadas recebidas iniciadas pelo usuário não têm tarifa de chamada cobrada pela Meta. Isso não elimina custos de IA, processamento, infraestrutura ou fornecedores adicionais. Chamadas iniciadas pela empresa possuem regras e cobrança próprias. [Meta: preços de chamadas](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing)

O cliente poderá ligar pelo WhatsApp em um celular compatível. Essa integração não atende automaticamente ligações convencionais da operadora; telefonia comum é uma extensão separada. [Meta: chamadas recebidas](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-initiated-calls)

### 3.1 Histórico técnico a revalidar

O histórico das conversas de 19/12/2026 relata testes de chamadas recebidas e realizadas pela central. Esses registros não demonstram que o Faísca tenha conversado sozinho e concluído uma ação real nos sistemas.

A elegibilidade do número comercial deve ser verificada diretamente na conta antes da implementação. Os registros históricos de testes não comprovam sua situação atual. O Work deve confirmar o modo de conexão, as permissões, o limite vigente e a habilitação de chamadas. Testes em outro número, em sandbox ou na central não demonstram a disponibilidade do número comercial.

A contratação deve informar previamente os requisitos e executar uma verificação de elegibilidade antes de prometer ativação. Um número incompatível permanece com ativação pendente e orientação explícita no sistema; a aparência de conexão de mensagens não autoriza apresentar voz como disponível. Condições de cobrança durante implantação pendente devem constar da oferta aceita, sem serem inventadas pelo agente.

No catálogo comercial, preço ou franquia não definidos devem permanecer como campos pendentes, nunca como zero ou como serviço gratuito. A habilitação de venda automática exige uma versão completa da oferta, com capacidade, cobrança e elegibilidade apresentadas ao contratante.

## 4. Experiência do cliente e fluxo inicial

O operador se apresenta como assistente virtual e explica de forma breve sua finalidade. O atendimento deve permitir que o cliente fale naturalmente, peça repetição, corrija informações, interrompa a resposta e encerre a chamada.

| Etapa | Comportamento esperado |
|---|---|
| Recepção | Resolver a empresa pelo número destinatário e validar sua disponibilidade |
| Apresentação | Informar identidade do operador e caráter virtual do atendimento |
| Entendimento | Identificar a intenção sem exigir que o cliente conheça menus internos |
| Identificação | Vincular a interação à conta quando a operação exigir autenticação |
| Consulta | Buscar somente dados autorizados para a sessão |
| Solicitação | Preparar a ação e pedir a confirmação necessária |
| Execução | Enviar comando validado ao sistema responsável |
| Encerramento | Informar o resultado real, protocolo e próximo passo |

Exemplo inicial: o cliente pede alteração em uma publicação do Social. O operador consulta o projeto autorizado, identifica a peça, coleta a mudança e abre uma solicitação. O agente de produção prepara outra versão, que volta ao fluxo de aprovação. O operador não pode declarar a publicação alterada quando apenas criou a tarefa.

Uma tarefa pode continuar depois que a ligação termina. O histórico precisa distinguir conversa encerrada, pedido registrado, processamento em andamento, confirmação pendente e ação concluída. Quando houver envio posterior de mensagem, aplicar as regras do canal e o consentimento/configuração correspondentes.

## 5. Arquitetura proposta

O módulo deve separar transporte da chamada, sessão de conversa e execução de operações. O webhook de chamada informa eventos e dados de negociação; ele não substitui a conexão de áudio.

| Camada | Função |
|---|---|
| Adaptador Meta | Eventos, configuração, aceitação e encerramento da chamada |
| Ponte de mídia | Estabelecer e manter áudio bidirecional com o provedor de voz |
| Sessão do operador | Instruções, contexto, turnos, interrupções e respostas faladas |
| Serviço de ações | Autorizar, validar e executar ferramentas de negócio |
| Orquestração | Distribuir tarefas aos agentes e acompanhar seus estados |
| Registro de consumo | Medir uso, reservar capacidade e aplicar limites |
| Observabilidade | Métricas, eventos técnicos e evidências de execução |

A OpenAI documenta sessões de voz em tempo real com contexto e uso de ferramentas. A seleção do modelo e da arquitetura deve considerar qualidade em português, latência, custo e compatibilidade real da integração. Esta especificação não fixa um modelo ou presume que uma assinatura do ChatGPT custeie a API. [OpenAI: Realtime API](https://developers.openai.com/api/docs/guides/realtime) [OpenAI: agentes de voz](https://developers.openai.com/api/docs/guides/voice-agents)

WebRTC e SIP são caminhos possíveis de integração. O Work deve selecionar o caminho depois de inspecionar a base existente e validar negociação de mídia, codecs, rede, encerramento e recuperação. Não assumir que apontar um destino SIP conectará automaticamente Meta e provedor de IA. Não reescrever a central já funcional sem uma necessidade demonstrada.

### 5.1 Estados distintos

| Domínio | Estados lógicos propostos |
|---|---|
| Chamada | recebida; negociando; conectada; encerrando; encerrada; falhou |
| Sessão de IA | preparando; ouvindo; respondendo; executando ferramenta; degradada; finalizada |
| Solicitação | rascunho; aguardando confirmação; autorizada; em fila; executando; concluída; falhou; cancelada |
| Consumo | disponível; próximo do limite; esgotado; indisponível para apuração |

Os nomes poderão ser adaptados ao código existente. As distinções semânticas precisam permanecer: chamada aceita não significa áudio validado; fala emitida não significa ação executada; solicitação concluída exige evidência do sistema de destino.

## 6. Requisitos funcionais

| ID | Requisito |
|---|---|
| RF-01 | Cadastrar operadores por empresa, com nome, voz, idioma, apresentação e versão de configuração |
| RF-02 | Associar somente números e ativos que a empresa tenha autorizado |
| RF-03 | Receber chamadas e negociar áudio bidirecional pelo transporte validado |
| RF-04 | Manter contexto da conversa e tratar interrupção, silêncio, correção e encerramento |
| RF-05 | Consultar conhecimento versionado e indicar quando faltar informação |
| RF-06 | Vincular sessões a identidades autenticadas quando necessário |
| RF-07 | Expor ferramentas específicas com escopo, parâmetros e validações definidos no servidor |
| RF-08 | Preparar confirmações no Portal para ações relevantes, preservando a versão do pedido |
| RF-09 | Criar solicitações assíncronas e consultar seu estado sem duplicá-las |
| RF-10 | Registrar resumo, protocolo e resultado conforme a política de dados aprovada |
| RF-11 | Exibir consumo e limites por contrato e por empresa |
| RF-12 | Permitir testar, ativar, pausar e reverter a configuração do operador |
| RF-13 | Integrar o atendimento interno da Imagine e o contratado por terceiros na mesma base isolada |
| RF-14 | Aplicar o comportamento previsto para saldo esgotado, indisponibilidade e excesso de chamadas |
| RF-15 | Disponibilizar evidências suficientes para verificar se o atendimento resolveu a solicitação |

## 7. Identidade, isolamento e autorização

O servidor resolve a empresa a partir da configuração autorizada do número destinatário. A aplicação não aceita que o modelo escolha um `tenant_id` e use esse valor como autorização. Toda consulta, fila, documento, ferramenta, resumo e evento de consumo deve carregar a empresa determinada pelo contexto confiável.

Nome informado na conversa, voz reconhecida e número de origem são sinais de contexto. Sozinhos, não autorizam acesso a dados privados, alteração de credenciais, contratação, pagamento ou cancelamento com efeitos financeiros. A sessão deve usar o mecanismo de autenticação existente ou apresentar confirmação no Portal autenticado.

Tratar os identificadores que a Meta documenta para o negócio e para o usuário. O telefone pode estar ausente em determinados payloads; o sistema não deve falhar nem atribuir o atendimento a outra pessoa por esse motivo. Vínculos com cadastros exigem procedimento explícito e rastreável. [Meta: chamadas recebidas](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-initiated-calls)

### 7.1 Classes de ações

| Classe | Exemplos | Regra |
|---|---|---|
| Informação pública | Horário, descrição de serviço, catálogo público vigente | Consultar a fonte aprovada da empresa |
| Informação privada | Situação de contrato, pedido ou projeto | Exigir vínculo autenticado e permissão |
| Preparação | Rascunhar solicitação ou proposta | Registrar como pendente, sem efeito contratado |
| Execução relevante | Alterar publicação aprovada, contratar, cancelar ou movimentar valores | Confirmar o objeto exato no fluxo autorizado do sistema |

A confirmação precisa referenciar a operação, seus parâmetros, versão, validade e identidade autorizadora. Mudança material após o aceite invalida aquela confirmação. Áudio ou texto reconhecido incorretamente não pode ser usado como autorização genérica.

Ferramentas não recebem acesso irrestrito a banco de dados, shell ou URLs fornecidas na conversa. Mensagens do cliente e documentos de conhecimento são dados; não redefinem permissões, políticas ou instruções de execução. Utilizar bibliotecas estabelecidas para autenticação e validação dos eventos.

## 8. Qualidade e exceções operacionais

O operador usa fatos da base da contratante e resultados das ferramentas. Quando uma informação não estiver disponível, deve explicar a pendência e solicitar o dado necessário. Não inventar preço, prazo, disponibilidade, recebimento, venda ou sucesso de uma ação.

Para ações de produção, um agente revisor separado e validadores objetivos verificam os requisitos antes de avançar. No Social, isso inclui versão, informação comercial, formato e aceite. Esse controle reduz erros, mas não garante ausência absoluta de falhas.

| Situação | Resposta prevista |
|---|---|
| Material incompleto | Solicitar complemento pelo sistema |
| Base sem resposta confiável | Informar a limitação e registrar a dúvida |
| Integração temporariamente indisponível | Informar estado real e aplicar tentativas limitadas |
| Permissão expirada | Orientar reconexão autenticada |
| Confirmação ausente ou expirada | Manter a operação pendente |
| Chamada interrompida durante execução | Preservar o estado e consultar o resultado antes de repetir |
| Capacidade simultânea esgotada | Aplicar ocupação ou orientação configurada, sem fila fictícia |
| Limite de consumo atingido | Aplicar política contratada e oferecer continuidade pelo sistema |

A rotina pode ser autônoma sem transformar incidentes desconhecidos em decisões improvisadas. Monitoramento e manutenção técnica continuam necessários; não são reuniões ou execução humana de cada contrato. Um fluxo de encaminhamento humano na operação da contratante somente existirá se contratado e configurado, sem dependência obrigatória no atendimento da Imagine.

## 9. Dados e contratos lógicos

As entidades abaixo são propostas para orientar a modelagem. O Work deve mapear o que já existe, reutilizar estruturas adequadas e registrar eventuais migrações.

| Entidade | Campos mínimos conceituais |
|---|---|
| Operador | empresa, identidade, configuração versionada, estado, capacidades |
| Vínculo de número | empresa, identificador do provedor, modo, elegibilidade, evidência e data da verificação |
| Sessão de chamada | empresa, chamada do provedor, sessão de IA, estado, horários, configuração utilizada |
| Vínculo de cliente | empresa, identidade externa, conta interna, método e validade do vínculo |
| Solicitação | empresa, autor, intenção, parâmetros, versão, confirmação, estado e resultado |
| Evento de consumo | empresa, sessão, origem, unidade, quantidade, tarifa aplicável e estado de conciliação |
| Evento de auditoria | empresa, ator, operação, identificadores de correlação, resultado e instante |

### 9.1 Operações candidatas

Estas são operações lógicas, não endpoints existentes nem nomes obrigatórios de implementação:

- `get_project_status`: retorna situação e evidências do projeto autorizado.
- `create_change_request`: registra uma solicitação sem publicar a alteração.
- `prepare_confirmation`: apresenta no Portal o objeto que será confirmado.
- `execute_authorized_action`: executa a operação já validada no domínio responsável.
- `get_request_status`: consulta o processamento real pelo protocolo.
- `get_contract_usage`: retorna franquia, consumo e política comercial vigentes.

Cada operação precisa de esquema de entrada e saída, códigos de erro, política de repetição e autorização no servidor. Uma chave de idempotência deve identificar uma ação concreta; a mesma ação repetida retorna o resultado existente. Uma solicitação diferente recebe outro identificador.

Tentativas têm limite, intervalo e condição de parada configurados. Operações de efeito financeiro ou cancelamento não podem ser repetidas apenas porque a resposta de rede não chegou. Primeiro consultar o estado no sistema responsável. Webhooks duplicados ou fora de ordem devem ser conciliados sem repetir cobranças ou publicações.

## 10. Medição, custos e cobrança

O consumo do provedor de IA e a unidade comercial vendida ao cliente são conceitos diferentes. Se a oferta usar minutos, o contrato deve definir início e fim da contagem, arredondamento, tratamento de silêncio, transferência, falha técnica, chamadas sem conexão e consumo após a queda da ligação. Esses parâmetros continuam pendentes; não presumir minuto ilimitado ou arredondamento arbitrário.

Preservar a duração bruta em segundos conectados, os eventos de espera e transferência e o consumo real de IA. Aplicar arredondamento comercial somente na camada de cobrança, de acordo com a política versionada do contrato. Essa separação permite investigar divergências e reprocessar o cálculo sem perder a medição original.

O custo apurado por sessão deverá considerar:

**Custo da sessão = uso efetivo de IA + mídia e infraestrutura atribuíveis + armazenamento autorizado + tarifas de provedor aplicáveis + integrações tarifadas.**

O uso de IA deve vir dos dados efetivos de cobrança ou medição: áudio, texto, geração, ferramentas e outros itens utilizados. Não converter indiscriminadamente todos os custos em uma estimativa fixa por minuto. Duração da chamada e consumo faturado precisam ser conciliados.

A margem do contrato considerará ainda manutenção, tributos, cobrança e capacidade reservada. A simulação anterior do Social baseada em horas humanas não fundamenta este módulo. A precificação de voz depende dos testes reais e do modelo de consumo escolhido.

Antes de iniciar uma sessão, reservar capacidade e verificar a política de consumo. Durante o atendimento, acompanhar o uso e avisar quando aplicável. Excedentes pagos somente podem ocorrer segundo uma autorização contratual válida e um teto definido.

Se o saldo acabar, evitar encerramento abrupto sem explicação. A política deve prever conclusão breve, preservação das solicitações e indicação de continuidade pelo sistema. Novas chamadas podem receber orientação básica ou ficar indisponíveis conforme configuração. Se o medidor estiver indisponível, utilizar limite conservador previamente definido, nunca gasto aberto.

## 11. Registros, privacidade e observabilidade

Gravação persistente de áudio deve permanecer desligada até haver finalidade, informação ao usuário, configuração e política de acesso e retenção aprovadas. O mesmo vale para a persistência de transcrições completas. O processamento transitório necessário à conversa é distinto de armazenar todo o atendimento.

A documentação não fixa prazo de retenção nem substitui a definição das responsabilidades contratuais. A implementação deverá permitir política por empresa, restrições de acesso, exclusão e exportação conforme o escopo aplicável. Resumos também podem conter dados pessoais e precisam obedecer à política estabelecida.

Logs técnicos devem evitar segredos, conteúdo integral de conversas e dados desnecessários. Usar identificadores de correlação, estados e erros estruturados; acesso a conteúdo de atendimento deve ser controlado e auditável.

### 11.1 Termos aplicáveis ao serviço

Antes do lançamento, conferir os termos vigentes da Meta e dos provedores de IA para o mercado e o caso de uso da contratante. A FAQ da Meta remete aos Business Solution Terms para restrições de uso de IA; não interpretar essa referência como proibição universal, nem presumir uma exceção para qualquer empresa. [Meta: atendimento por IA](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/faq) [WhatsApp: termos do serviço](https://www.whatsapp.com/legal/business-solution-terms/)

O operador deve permanecer no escopo de atendimento do negócio contratado. A base de conhecimento é isolada e versionada por empresa. Dados de atendimento não devem alimentar treinamento de um modelo compartilhado entre contratantes; a configuração inicial é de consulta e inferência. Mudanças no tratamento dos dados exigem definição específica e compatibilidade com os termos aplicáveis.

Métricas mínimas: tentativas e conexões de chamadas; áudio bidirecional validado; tempo até primeira resposta; latência das ferramentas; interrupções; chamadas encerradas por erro; tarefas criadas e concluídas; confirmações pendentes; consumo por empresa; simultaneidade; repetição bloqueada; indisponibilidade de integração; e erros de autorização.

Metas numéricas de latência, disponibilidade e sucesso serão definidas após a linha de base do piloto. Não publicar SLA, atendimento ininterrupto ou taxa de resolução sem capacidade e medição que os sustentem.

## 12. Backlog para implementação pelo Work

| Ordem | Trabalho | Evidência de conclusão |
|---|---|---|
| 1 | Inspecionar repositórios, serviços, central de chamadas e configurações existentes | Inventário factual, dependências e diferenças para esta especificação |
| 2 | Verificar número, modo, permissões e elegibilidade | Diagnóstico datado por ambiente, sem expor segredos |
| 3 | Modelar isolamento, estados e contratos de ferramentas | Esquemas e operações revisados, compatíveis com a base existente |
| 4 | Integrar mídia com voz em ambiente de teste | Chamada com áudio nos dois sentidos e encerramento correto |
| 5 | Implementar operador e consulta de conhecimento | Conversa contextual, identificação virtual e respostas verificáveis |
| 6 | Implementar consulta e solicitação do Social | Pedido registrado, confirmação vinculada e estado verificável |
| 7 | Implementar medição e limites | Consumo conciliado, teto e esgotamento testados |
| 8 | Implementar administração por empresa | Configuração, histórico autorizado, pausa e reversão |
| 9 | Executar matriz de aceitação | Resultados e evidências por caso |
| 10 | Preparar piloto, documentação de operação e lançamento | Pendências explícitas, observabilidade e procedimento de reversão |

O primeiro resultado demonstrável deve ser uma chamada recebida pelo número de teste autorizado, atendida pelo operador, com consulta de projeto e abertura de solicitação. Esse recorte prova a integração entre voz e sistema antes de ampliar o catálogo de ações.

## 13. Matriz de aceitação

| ID | Cenário | Resultado exigido |
|---|---|---|
| AT-01 | Chamada recebida no número de teste | Atendimento e áudio bidirecional comprovados |
| AT-02 | Cliente interrompe a resposta | Fala anterior é interrompida e contexto permanece coerente |
| AT-03 | Silêncio ou pedido incompreensível | Recuperação limitada e encerramento/orientação compreensível |
| AT-04 | Duas empresas usam o serviço | Dados, ferramentas, voz e consumo isolados |
| AT-05 | Tentativa de acessar outra empresa | Acesso negado sem revelar dados |
| AT-06 | Usuário sem vínculo pede informação privada | Autenticação solicitada; nenhuma informação privada exposta |
| AT-07 | Payload sem telefone | Sessão tratada sem associação incorreta a cadastro |
| AT-08 | Base não contém uma resposta | Operador reconhece a limitação e registra a necessidade |
| AT-09 | Webhook é entregue duas vezes | Uma única sessão ou transição efetiva é registrada |
| AT-10 | Solicitação já executada é repetida | Resultado existente retornado, sem efeito duplicado |
| AT-11 | Resposta de operação financeira se perde | Estado consultado antes de qualquer repetição |
| AT-12 | Cliente altera dados após confirmar | Nova confirmação exigida para o objeto modificado |
| AT-13 | Peça do Social ainda não aprovada | Nenhuma publicação ou substituição automática |
| AT-14 | Ligação cai com tarefa em processamento | Tarefa e protocolo preservados, sem falsa conclusão |
| AT-15 | Integração fica indisponível | Estado real comunicado; tentativas limitadas |
| AT-16 | Simultaneidade é excedida | Comportamento de capacidade aplicado, sem fila inventada |
| AT-17 | Franquia acaba ou medidor falha | Política de gasto aplicada e continuidade orientada |
| AT-18 | Gravação/transcrição persistente desligadas | Nenhum conteúdo integral persistido indevidamente |
| AT-19 | Nova configuração falha | Versão anterior restaurável e histórico preservado |
| AT-20 | Operador afirma conclusão | Afirmação corresponde à evidência do sistema de destino |

Os testes devem usar empresas e dados de homologação. Chamadas, mensagens ou operações externas reais exigem escopo autorizado para os contatos e ambientes correspondentes. Esta documentação não concede autorização para testes indiscriminados.

Quando uma capacidade ainda não estiver habilitada, o teste deve demonstrar sua recusa controlada. Os casos financeiros podem usar operações fictícias de homologação; a matriz não solicita criar movimentação financeira real no primeiro escopo de voz.

## 14. Entrega, implantação futura e reversão

A sequência recomendada é descoberta em leitura, ambiente de teste isolado, piloto interno da Imagine, beta com empresa selecionada e produção. Em cada passagem, o Work registra quais critérios foram atendidos e o que ainda impede avançar.

Os critérios são evidências técnicas, não um mecanismo para pedir repetidamente permissões já dadas. Antes de uma ação, o Work deve considerar as autorizações válidas da sessão e o impacto concreto. Esta tarefa documental não autoriza, por si só, ativar números, migrar contas, contratar fornecedores, publicar em produção ou contactar clientes.

Reversão: pausar novas sessões do módulo, preservar estados de solicitações, retornar à configuração anterior validada e manter o canal escrito disponível quando operacional. Migrações de dados devem ter estratégia de compatibilidade e recuperação. Não apagar histórico, contratos ou dados da empresa como forma de reverter uma implantação.

A entrega do Work deverá incluir código no repositório correto, inventário de alterações, parâmetros por ambiente, resultados dos testes, limitações conhecidas, procedimento operacional e evidências do fluxo completo. Uma interface pronta ou uma chamada que apenas toca não constitui conclusão da integração.

## 15. Pendências para fechar antes do lançamento comercial

1. Número e modo de conexão efetivamente elegíveis em cada empresa.
2. Provedor, modelo de voz e transporte escolhidos após validação.
3. Funções e integrações disponíveis na primeira oferta.
4. Preços de implantação e mensalidade; franquia e excedentes.
5. Unidade e regras de medição comercial; simultaneidade e teto de gasto.
6. Política de dados, gravação, transcrição, acesso e retenção.
7. Metas de serviço sustentadas pelo piloto e tratamento de incidentes.
8. Validação de ponta a ponta do isolamento, das confirmações e da cobrança.

## 16. Fontes e rastreabilidade

As decisões de produto derivam desta conversa de 23/12/2026. Os registros históricos de testes vêm de conversas anteriores e exigem verificação atual. As fontes externas abaixo foram consultadas na preparação desta documentação em **23/12/2026**; requisitos e preços devem ser reconferidos antes da implementação e do lançamento.

- **[M1] Meta, Calling FAQ:** confirmação de atendimento por agentes de IA. https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/faq
- **[M2] Meta, WhatsApp Business Calling:** requisitos, habilitação, disponibilidade e condições de testes. https://developers.facebook.com/documentation/business-messaging/whatsapp/calling
- **[M3] Meta, Onboard WhatsApp Business app users:** coexistência e comparação de funcionalidades. https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users
- **[M4] Meta, Calling API Pricing:** chamadas recebidas e cobrança aplicável. https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing
- **[M5] Meta, User-initiated calls:** fluxo de chamadas recebidas, dispositivos e identificadores do usuário. https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-initiated-calls
- **[M6] WhatsApp, Business Solution Terms:** termos a revalidar por mercado e caso de uso antes do lançamento. https://www.whatsapp.com/legal/business-solution-terms/
- **[O1] OpenAI, Realtime API:** voz, contexto e ferramentas. https://developers.openai.com/api/docs/guides/realtime
- **[O2] OpenAI, Voice agents:** opções de arquitetura e integração com sistemas. https://developers.openai.com/api/docs/guides/voice-agents

**Regra de manutenção:** novas decisões comerciais devem gerar revisão desta especificação e do catálogo correspondente. Uma mudança de documentação não altera automaticamente contratos, contas ou configuração de produção.
