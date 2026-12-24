# Imagine Agentes de IA — catálogo profissional pronto e ativação do cliente

**Versão:** 0.1 — plano de implementação para Work  
**Data:** 23/12/2026 (America/Sao_Paulo)  
**Status:** diretriz proposta para execução futura; não confirma implementação, testes ou disponibilidade comercial na versão Dev/produção. Não autoriza migrações, API paga, envio real, publicação ou ativação de clientes por esta documentação.

## 1. Objetivo

Entregar agentes digitais especializados que vêm **com habilidades profissionais padronizadas pela Imagine** e são personalizados pelo cliente com sua identidade, conhecimento, processos e integrações. O cliente não começa com um prompt em branco e não precisa ensinar o que faz um SDR, vendedor ou atendente. A Imagine não inventa informações do negócio nem concede ferramentas sem contrato/autorizações.

**Três camadas distintas:**

1. **Modelo profissional oficial (Imagine):** função, roteiro de conversação, tipos de intenção, critérios de qualificação, resultado estruturado, regras de segurança, ferramentas elegíveis, exemplos, testes, versão e changelog.
2. **Instância personalizada (empresa):** nome, avatar/rosto, tom, idioma, segmento, público, produtos, política comercial, FAQ, base documental, metas, horários, responsáveis e regras de escalonamento.
3. **Ferramentas/canais autorizados:** CRM, WhatsApp, site/chat e produtos Imagine via integrações oficiais; permissões no backend da empresa e produto proprietário, com consentimento e logs.

As capacidades gerais de conversar, raciocinar e gerar texto são fornecidas pelo modelo de IA selecionado, **não** por treinamento de um modelo proprietário do zero. O ajuste típico é configuração versionada de instruções + consulta à base de conhecimento e ferramentas, não fine-tuning obrigatório. Um modelo de linguagem não substitui uma API transacional nem acesso autorizado aos dados.

## 2. Catálogo inicial proposto

### Agente SDR / Pré-vendas
**Habilidades de fábrica:** saudação, identificação de intenção e necessidades, qualificação por critérios configuráveis, perguntas progressivas sem interrogatório, resumo e classificação de oportunidade, próxima ação, encaminhamento. 
**Configuração empresarial:** perfil ideal de cliente, perguntas obrigatórias, critérios de lead quente/morno/frio, regiões atendidas, horários, destinos e fluxos autorizados. 
**Ferramentas condicionadas:** consultar/atualizar lead e tarefa no Imagine CRM, agendar retorno e transferir para Vendas. Sem o CRM autorizado, produz resumo estruturado e orienta uma ação manual — não afirma ter criado oportunidade.

### Agente Comercial / Vendas
**Habilidades de fábrica:** descoberta, explicação de benefícios, apresentação de produtos/serviços, esclarecimento de objeções, comparação de soluções, preparação de proposta a partir de preços vigentes, acompanhamento e transferência de negociação.
**Configuração empresarial:** catálogo, preços, estoque/condições, descontos máximos, regras de aprovação, etapas do funil, política de devolução e meios de pagamento.
**Ferramentas condicionadas:** consultar catálogo autorizado e status de oportunidade, registrar proposta em rascunho, pedir aprovação de desconto e acionar etapas permitidas do CRM. Não inventar preço, prometer prazo ou conceder desconto; transação financeira/cancelamento necessita serviço responsável e confirmação válida.

### Agente de Atendimento
**Habilidades de fábrica:** reconhecer assunto, responder perguntas frequentes, buscar respostas na base autorizada, classificar solicitações, coletar dados mínimos, registrar protocolo e escalonar exceções.
**Configuração empresarial:** FAQ, políticas, departamentos, horário, SLA de encaminhamento e condições de abertura de chamado.
**Ferramentas condicionadas:** consultar status autorizado e criar tarefa/ticket quando disponível. Nunca expor dados do cliente sem autenticação adequada.

### Agente de Pós-vendas
**Habilidades de fábrica:** orientar onboarding, acompanhar solicitações, oferecer explicações sobre entrega e uso, organizar pendências, registrar satisfação e transferir problemas.
**Configuração empresarial:** produtos adquiridos, condições de suporte, documentos, prazos e políticas de pós-venda.
**Ferramentas condicionadas:** consultar pedido/contrato autorizado, registrar tarefa e notificar responsável, sem prometer estornos ou entregas não confirmadas.

### Agente de Satisfação
**Habilidades de fábrica:** conduzir coleta de feedback, classificar motivos, identificar reclamação, resumir dados e propor encaminhamento.
**Configuração empresarial:** escala, pesquisa, gatilhos, frequência, equipes e regras de contato.
**Ferramentas condicionadas:** registrar resultados permitidos; envio de mensagens depende do canal, consentimento, capacidade e autorização.

**Expansão:** Financeiro, Recursos Humanos, Marketing, Agendamento e outros agentes só devem entrar após escopo, controles de acesso, integrações e testes específicos. Nome comercial de profissão não outorga poderes de execução.

## 3. Experiência de contratação e ativação

**Etapa 1 — Contratação:** Cliente escolhe Individual (1), Equipe (3), Operação maior (5), Escalando a Operação (7), ou agente adicional conforme o catálogo publicado. Catálogo, plano e direitos centralizados no Imagine Agentes de IA; Imagine Conta identifica empresa; Portal/Financeiro trata cobrança Imagine. Os preços sugeridos continuam sujeitos à confirmação final da tabela.

**Etapa 2 — Provedor de IA do cliente:** Cliente conecta projeto próprio de API OpenAI com faturamento no próprio nome (BYOK) usando entrada protegida, chave de escopo mínimo e armazenagem criptografada. Não pedir senha nem chave em chat/e-mail. Validar provedor/modelo e revogação/rotação; nunca compartilhar chave entre empresas. Configurar orçamento mensal e pausa de novas gerações conforme política contratada, com reservas e conciliação de consumo. Avisar que a plataforma não controla gastos externos à Imagine e que tarifas podem ter atraso de contabilização.

**Etapa 3 — Escolha profissional:** Mostrar catálogo com identidade/ilustração, função, o que já sabe fazer, pré-requisitos, ferramentas opcionais e exemplo de conversa. Ao selecionar, criar instância empresarial baseada em uma **versão oficial imutável**. Ocupa uma vaga de agente ativo somente conforme contrato e regras de ativação.

**Etapa 4 — Personalização:** Assistente de configuração Faísca orienta cliente a escolher nome, rosto/identidade visual, personalidade, idioma, tom, horário, mensagens de boas-vindas, público e objetivo, dentro dos campos permitidos. Configuração não altera regras de segurança e permissões do template.

**Etapa 5 — Conhecimento da empresa:** Formulário estruturado para dados comerciais, serviços, preços e FAQ, upload e seleção de documentos, URLs aprovadas e fontes autorizadas; revisão, data de vigência, isolamento multiempresa, direitos e expiração. Informações ausentes ficam pendentes — agente não inventa. "Treinar" significa estruturar conhecimento e testar respostas, não alterar pesos de modelo obrigatoriamente.

**Etapa 6 — Ferramentas e canais:** Cliente conecta CRM, WhatsApp ou outro canal homologado e escolhe ações permitidas. Integração nativa Imagine sem taxa de conexão; assinatura/consumo dos outros produtos continuam próprios. Site widget e link público, se oferecidos, dependem de implementação, proteção de uso/abuso e homologação. Sem conexão, agente pode funcionar só em laboratório/chat autorizado, sem alegar que registrou dados externos.

**Etapa 7 — Teste e aprovação:** Laboratório de teste com casos do negócio, testes negativos, dados sintéticos e verificação do consumo. Exibir respostas, fontes, ações sugeridas e ações realmente realizadas. Bloquear ativação se houver falha crítica ou falta de consentimento/permissão. Aprovação do titular da empresa antes da publicação da instância.

**Etapa 8 — Operação e supervisão:** Painel com agentes ativos/pausados, canais, versão, volume/execuções, custo do provedor estimado/conciliado, orçamento, falhas, oportunidades, tarefas, histórico e fila de revisões. Feedback gera proposta de atualização, com teste e aprovação; sem autoedição irrestrita.

**Implantação comercial:** Configuração autônoma guiada sem serviço adicional. Implantação assistida opcional de R$ 490 por agente simples permanece proposta; integrações/fluxos complexos sob orçamento, sem taxa duplicada pelo acesso nativo. Nenhum valor é implementado em billing antes de validação comercial.

## 4. Exemplo de equipe de três agentes

Empresa contrata **Equipe (3 agentes)** e seleciona SDR, Vendas e Atendimento:

- Recepção recebe intenção no canal autorizado e encaminha para SDR ou Atendimento conforme regras.
- SDR pergunta necessidades relevantes, registra lead qualificado se o CRM estiver conectado e transfere informações estruturadas para Vendas.
- Vendas consulta catálogo autorizado, prepara proposta em rascunho, solicita aprovação quando necessário e registra próximos passos.
- Todos possuem identidades distintas, mas compartilham a base autorizada da empresa, com permissões de leitura/escrita específicas para cada perfil. Não repetir perguntas já informadas quando a transferência de contexto for autorizada.
- O cliente continua pagando consumo de IA diretamente ao provedor. A franquia do WhatsApp e tarifas Meta são separadas. A mesma ação/geração não pode gerar débitos Imagine duplicados.

Arquitetura de orquestração: triagem com roteamento condicionado, handoff controlado entre especialistas ou supervisor com agentes como ferramentas. Não criar obrigatoriamente múltiplos agentes para uma tarefa que um só resolva bem.

## 5. Controle e segurança indispensáveis

- Origem segura do tenant, isolamento por empresa, permissões no backend e separação entre intenção do modelo e execução efetiva.
- Templates imutáveis por versão; instâncias podem atualizar com compatibilidade, testes, rollback e aceite quando houver ampliação de privilégios.
- Credenciais BYOK isoladas e criptografadas; orçamento antes de executar, reserva de custo, limite por empresa/agente e conciliação de uso, sem garantia indevida de bloquear consumo externo ao nosso backend.
- Preço/estoque/pedido/lead sempre consultados no sistema oficial, não memorizados como fato permanente.
- Não criar compromissos, enviar campanhas, publicar conteúdos, dar descontos ou efetuar cobranças sem política, contrato, direito, idempotência e aprovações aplicáveis.
- Registro de fonte de conhecimento, versão, ferramentas e decisões, minimizando dados sensíveis em logs.
- Suporte ao modo de teste, pausa, revogação, recuperação de falhas e revisão das habilidades após cada alteração material.
- Catálogo controlado somente pela Imagine; personalização do cliente restrita a campos permitidos.
- O recurso de voz em chamadas do Imagine WhatsApp permanece separado, com direito de uso próprio, sem exigir segunda licença para a mesma cobertura.

## 6. Dados conceituais (não é migração)

- agent_templates / agent_template_versions: identidade, profissão, habilidades, ferramentas permitidas, versão, aprovação.
- tenant_agent_instances: empresa, contrato, template_version_id, nome, avatar, tom, estado, canais.
- tenant_agent_knowledge_sources: fontes, validade, permissões e histórico.
- tenant_agent_integrations: conector, consentimento, escopos, versão e estado.
- agent_run_history: request_id, agent_instance_id, tenant_id, resultado, ferramentas, custos e falhas.
- agent_activation_reviews / template_evaluations: bateria de testes, aprovação, motivo e rollback.
- tenant_ai_budget: moeda, teto, ciclo, política, alertas, reserva de custo e conciliação.

**Não inventar schema operacional nem executar migrações** antes de inspecionar a versão atual do projeto Dev e os componentes já implantados. Reutilizar os mecanismos existentes.

## 7. Critérios de aceite para Work

1. Criar dois agentes SDR de empresas diferentes não compartilha conhecimento, memória, chaves nem dados CRM.
2. Cliente ativa SDR com perguntas e método padrão antes de configurar informações específicas, mas não inventa dados faltantes.
3. SDR com CRM autorizado consegue criar/atualizar lead dentro das permissões; sem CRM, não afirma sucesso.
4. Comercial consulta catálogo atualizado, respeita desconto máximo e exige aprovação efetiva para ações sensíveis.
5. Equipe SDR→Comercial transmite somente contexto permitido e registra transferência.
6. Nome, rosto e personalidade personalizados não alteram ferramentas ou autorização efetiva.
7. Versão de template alterada não muda instâncias sem política, compatibilidade e trilha; rollback testado.
8. Conta BYOK do cliente fica isolada, limites de gasto respeitados dentro da plataforma e revogação interrompe novas execuções.
9. Conhecimento desatualizado/ausente gera pergunta/encaminhamento, sem inventar resposta.
10. Entrada maliciosa na base de conhecimento não concede ações.
11. O cliente consegue visualizar saldo financeiro da assinatura Imagine separadamente de estimativas de consumo da OpenAI.
12. Canal WhatsApp só funciona com contrato do canal e permissões, sem cobrança duplicada de conexão Imagine.
13. Ativação requer testes, responsáveis e aprovação. Documentar percentual de casos aprovados, erros, custo e limitações reais.

## 8. Fontes e estado de engenharia

Alinhado aos documentos existentes: [AIA-01 — Catálogo](../AIA-01-CATALOGO-AGENTES.md), [AIA-02 — Instruções/Personalidade](../AIA-02-INSTRUCOES-PERSONALIDADE-REGRAS.md), [AIA-04 — Ferramentas/Integrações](../AIA-04-FERRAMENTAS-INTEGRACOES.md), [AIA-05 — Conhecimento](../AIA-05-BASE-CONHECIMENTO-RAG.md), [AIA-08 — Autorizações](../AIA-08-AUTONOMIA-PERMISSOES-APROVACOES.md), [AIA-09 — Testes](../AIA-09-LABORATORIO-TESTES-AVALIACOES.md) e [Modelo comercial BYOK](../comercial/Imagine-Agentes-IA-Modelo-BYOK-v0.3.md).

Documentação OpenAI: https://developers.openai.com/api/docs/guides/agents/sdk e https://developers.openai.com/api/docs/guides/agents/orchestration. O SDK é uma opção técnica a avaliar; **nenhuma stack é selecionada automaticamente por este documento**.

**Estado da entrega:** apenas especificação do comportamento esperado. O repositório histórico pode estar desatualizado em relação aos releases Dev; Work deve diagnosticar a versão ativa e testar antes de anunciar que as habilidades estão prontas.
