# Imagine Agentes de IA — Roadmap priorizado de evolução do produto

**Versão:** 0.1 · **Referência:** 23/12/2026 (horário de Brasília)  
**Natureza:** consolidação de planejamento para decisão e execução posterior pelo Work. **Não equivale a desenvolvimento, integração habilitada, testes ou homologação.**

## Objetivo e princípio comercial

O Imagine Agentes de IA é o **catálogo e a central de contratação, personalização, execução supervisionada, conhecimento, memória, direitos de uso e governança** de agentes profissionais digitais do ecossistema Imagine. Produtos consumidores preservam seu canal, seus contratos, dados e autorização final. Não construir chatbots isolados por produto.

Decisões da direção já registradas:
- Agentes individuais ou equipes; personalização de **nome, rosto/identidade visual, voz, personalidade, objetivo e instruções autorizadas**.
- Biblioteca profissional de agentes prontos (SDR/Pré-vendas, Comercial, Atendimento, Pós-vendas, Satisfação), com versões oficiais, ferramentas elegíveis e testes.
- O cliente **paga diretamente a OpenAI** pelo processamento via sua conta de API (BYOK); mensalidade Imagine remunera plataforma e vagas de agentes. Controle de orçamento mensal com aviso e opção de pausa de novas gerações, com limitações transparentes.
- Proposta comercial em revisão: Individual 1 agente R$ 390/mês; Equipe 3 R$ 970; Operação maior 5 R$ 1.490; Escalando a Operação 7 R$ 1.890 informado originalmente, com ajuste recomendado R$ 1.950 **ainda sem aceitação definitiva**; agente adicional R$ 290/mês.
- Contratação central no Imagine Agentes; integrações nativas com Imagine WhatsApp e CRM sem taxa de conexão, respeitando assinaturas e consumos próprios.
- Respostas aprovadas por mecanismo **totalmente local** podem evitar chamadas OpenAI no atendimento; RAG + geração e embeddings da API não são gratuitos.
- Possibilidade de ativação guiada autônoma, com implantação assistida opcional sujeita à aprovação comercial e técnica.

## Fase 0 — Diagnóstico de realidade e contratos

**Antes de implementar:** inspecionar a versão atualmente publicada na VPS Dev, serviços de conta/SSO, rotas cliente/admin, catálogo existente, filas, bases, conectores e integrações, medidores, logs e políticas já homologadas. O GitHub público contém documentos históricos, que **não comprovam** estado operacional atual. Identificar o repositório ativo e os releases; não duplicar funcionalidades existentes nem alterar contratos.
**Entregável:** inventário com pronto/parcial/ausente, riscos, ambientes, integração atual, testes faltantes, prioridades e plano de reversão.

## Fase 1 — Produto mínimo comercializável: agente autônomo para uma empresa

**Objetivo:** que um cliente consiga contratar, configurar e utilizar um agente real sem desenvolvimento sob medida.

Funcionalidades:
1. Contratação via Imagine Comercial, pagamento e contratos pelo Portal/Financeiro, acesso pelo Imagine Conta, titularidade e segregação multiempresa.
2. Catálogo oficial versionado de profissões: começar por SDR, Comercial e Atendimento. Cada template traz função, processo, instruções, campos personalizáveis, exemplos, ferramentas elegíveis, pré-requisitos e critérios de qualidade.
3. Assistente Faísca de implantação: escolher o agente, nome e identidade, definir objetivo e tom, informar dados de empresa, disponibilizar fontes e respostas aprovadas, conectar API do provedor com segurança, definir orçamento, testar e ativar no canal homologado.
4. Laboratório seguro, revisão e aprovação antes de ativação; exceções e falhas transparentes.
5. Histórico, estado ativo/pausado, consumo de API previsto/conciliado, direitos, suporte e versão.
6. Para um cliente sem canal externo, disponibilizar inicialmente apenas laboratório/chat autorizado; widget de site e link compartilhável dependem de desenvolvimento e proteção contra abuso, não presumir existência.

**Aceite:** um cliente de homologação ativa SDR, qualifica lead fictício, visualiza evidências, pausa o agente, gira credencial e não lê dados de outra empresa.

## Fase 2 — Conexões que dão trabalho real aos agentes

**Objetivo:** conectar o agente aos processos do cliente sem obrigar troca de software.

- **Integrações nativas Imagine**: WhatsApp (canal e política Meta próprios), CRM (leads, tarefas e status, com autorização do CRM), outros produtos compatíveis por contrato específico.
- **Imagine Conecta (nome de trabalho)**: catálogo de conectores externos homologados, contratos API-first/versionados, identidade forte, escopos mínimos e mapeamento de campos; eventos webhooks, consulta controlada quando não houver webhooks, idempotência, auditoria e reconciliação.
- Primeiro caso concreto **imobiliária**: lead criado no CRM/ERP existente → evento autenticado ao serviço Imagine → agente SDR qualifica por canal permitido → registro estruturado → retorno ao CRM do cliente com resumo, classe, dados e próxima ação → confirmação do sistema proprietário → encaminhamento para corretor.
- Agente não deve receber acesso irrestrito ao banco do CRM nem alegar que criou tarefa sem confirmação.
- Não cobrar automaticamente a **API Imagine WhatsApp de R$ 490/mês por sistema** para uma integração externa apenas com o Agentes: são produtos/escopos diferentes. Preços de conectores externos AIA permanecem em avaliação.
- Somente enviar mensagens com consentimento, templates e permissões válidas no canal.

**Aceite:** criar um lead em um sistema fictício externo, qualificar, reconciliar atualização única, testar erro do webhook, repetição e tenant errado.

## Fase 3 — Aprendizado empresarial progressivo e economia comprovável de API

**Objetivo:** ampliar conhecimento empresarial, reduzir chamadas pagas para dúvidas repetidas, evitar respostas incorretas.

- Base oficial da empresa com fontes, vigência, contexto, autorização, indexação e exclusão.
- Reutilizar **respostas aprovadas** por busca/regra local, sem chamar OpenAI inclusive para classificar/gerar embedding naquela operação.
- RAG/generação para dúvidas novas ou complexas quando permitido, com contabilização de custo externo.
- Memória de atendimento e contexto por pessoa/finalidade, distinta de fatos oficiais e sujeita à privacidade e retenção.
- “Aprendizado sugerido” gerado de dúvidas e feedback → revisão humana autorizada → publicação versionada → testes → rollback.
- Nunca promover um pedido de cliente a política empresarial oficial sem validação.
- Painel de eficiência: respostas locais, uso externo, tendências de custo e qualidade; **não prometer economia de API garantida ou crescente**.

**Aceite:** FAQ aprovada responde localmente sem chamada OpenAI; pergunta nova exige mecanismo apropriado; preço obsoleto, acesso entre empresas e dado excluído são bloqueados.

## Fase 4 — Equipes de agentes, autonomia e supervisão

- Triagem e roteamento por intenção; colaboração SDR → Comercial → Pós-vendas com contexto mínimo permitido.
- Habilidades por função e por canal; teste de ferramentas e políticas de aprovação antes de promover versões.
- Aprovação e alçadas para compromissos, descontos, pagamentos, publicações, campanhas, exclusões e tarefas sensíveis.
- Supervisão multiagente (estado da execução, quem fez o quê, motivo, falhas, custos, pendências e transferência humana).
- Governança por empresa, autonomia graduada, trilha auditável, segurança, suspensão de emergência e atualização controlada de templates.
- Agentes de Financeiro, RH, Marketing e outros segmentos somente após autorização, definições técnicas e testes específicos.

**Aceite:** transferência de contexto corretamente autorizada; duplicação de eventos não duplica ações; aprovação ausente impede ação crítica; a IA não amplia seu próprio orçamento.

## Fase 5 — Catálogo e operação de escala

- Galeria de agentes setoriais (imobiliárias, comércio, serviços, ensino etc.) com pré-requisitos claros, sem alegar homologação inexistente.
- Onboarding repetível, métricas de ativação/valor, suporte/solicitações assistidas, billing versionado, documentação para parceiros integradores.
- Monitoramento: qualidade, custo real por tipo de tarefa, pausas, limites BYOK, índices, infraestrutura, alertas e recuperação.
- Comparação de pacotes e recomendação de upgrade sem cobrar duas vezes a mesma licença.
- Disponibilidade multicanal e múltiplos provedores só com contratos, segurança e compatibilidade validados.

## Princípios de UX

- Seguir identidade Imagine: laranja **#F9941D**, quase preto **#171B19**, branco/neutros, tipografia e linguagem consistentes.
- Painel separado em **Catálogo, Meus agentes, Conhecimento e Memória, Integrações, Atividades/Aprovações, Consumo de IA, Configurações**.
- UI do cliente clara e curta, com detalhes sob demanda; não duplicar as ferramentas de CRM/WhatsApp dentro do painel Agentes.
- Mostrar sempre **incluído**, **opcional**, **pendente de homologação** ou **consumo externo**; não chamar demos de funcionalidades reais.

## Fontes existentes

- [Catálogo profissional e ativação](Imagine-Agentes-IA-Templates-Profissionais-e-Ativacao-Work-v0.1.md)
- [Modelo BYOK e orçamento](Imagine-Agentes-IA-Modelo-BYOK-v0.3.md)
- [Aprendizado/memória/API local](../AIA-Aprendizado-Progressivo-Memoria-Local-Economia-API-Work-v0.1.md)
- [AIA-01 Catálogo](../AIA-01-CATALOGO-AGENTES.md)
- [AIA-04 Ferramentas](../AIA-04-FERRAMENTAS-INTEGRACOES.md)
- [AIA-05 Conhecimento](../AIA-05-BASE-CONHECIMENTO-RAG.md)
- [AIA-06 Memória](../AIA-06-CONTEXTO-MEMORIA.md)
- [AIA-08 Autonomia](../AIA-08-AUTONOMIA-PERMISSOES-APROVACOES.md)
- [AIA-09 Testes](../AIA-09-LABORATORIO-TESTES-AVALIACOES.md)
- [AIA-10 Custos](../AIA-10-MONITORAMENTO-CUSTOS-OBSERVABILIDADE.md)
- [AIA-12 Integrações](../AIA-12-SDK-APIS-CONTRATOS-PRODUTOS.md)

**Nota final:** roadmap proposto para priorização; publicação documental não autoriza código, gastos, migrações ou deploy. Cada entrega exige diagnóstico da versão operacional ativa, testes de Dev, registro de evidências e autorização aplicável.
