# Imagine Agentes de IA — Modelo comercial: plataforma + consumo direto do cliente

**Versão:** 0.3 · **Data:** 23/12/2026 (America/Sao_Paulo)  
**Status:** decisões comerciais do titular incorporadas como proposta central; ajuste de proporcionalidade do último pacote ainda deve ser confirmado antes da publicação contratual. **Documento de especificação; não registra alterações em produção, contratos ou pagamento real.**  
**Destino:** Imagine Comercial, Imagine Agentes de IA, Imagine Conta, Portal/Financeiro e equipe Work.

## 1. Regra comercial fundamental — aprovada como direção

A Imagine vende a **plataforma de criação, treinamento, gestão e operação supervisionada de agentes**, não um pacote de créditos de modelos de IA. O **cliente é titular de sua conta de API** e paga diretamente à OpenAI (ou outro provedor homologado futuramente) pelo consumo efetivo. A mensalidade Imagine **não inclui tokens, respostas ou chamadas pagas à OpenAI**. Assinaturas do ChatGPT não equivalem a faturamento da API. Nenhuma estimativa de consumo deve ser adicionada à fatura Imagine como cobrança de IA.

A contratação/precificação dos agentes é centralizada no Imagine Agentes de IA. Conexões nativas com Imagine WhatsApp e CRM não têm taxa extra de integração, mas respeitam a licença, direitos, custos Meta e limites de cada produto. O atendimento por voz já coberto pelo adicional de voz do WhatsApp não exige licença redundante para o mesmo diálogo.

## 2. Preços e progressão propostos

| Plano | Agentes incluídos | Mensalidade Imagine | Valor médio por agente | Estado |
|---|---:|---:|---:|---|
| Individual | 1 | **R$ 390** | R$ 390,00 | Informado pelo titular |
| Equipe | 3 | **R$ 970** | R$ 323,33 | Informado pelo titular |
| Operação maior | 5 | **R$ 1.490** | R$ 298,00 | Informado pelo titular |
| Escalando a Operação | 7 | **R$ 1.950** | R$ 278,57 | **Ajuste proporcional sugerido**, em substituição aos R$ 1.890 informados |

**Agente ativo adicional: R$ 290/mês por unidade**, conforme decisão do titular. Não acrescenta créditos de IA nem cria franquia automática de processamento. Sujeito aos limites operacionais de capacidade e de risco de cada empresa.

**Justificativa do ajuste no último pacote:** os saltos de 1→3, 3→5 e 5→7 agentes custariam respectivamente R$ 290, R$ 260 e R$ 230 por agente incremental. A redução uniforme de R$ 30 por faixa é mais proporcional que a alternativa original de R$ 1.890, cujo último salto cairia abruptamente para R$ 200 por agente. **Se a prioridade for uma oferta promocional mais agressiva, R$ 1.890 continua comercialmente viável**, com preço médio de R$ 270/agente; o ajuste para R$ 1.950 não deve ser publicado como aceito em contrato sem revisão da tabela pelo titular.

Exemplos de upgrade a oferecer no painel: Equipe + 2 extras = R$ 1.550/mês, enquanto Operação maior custa R$ 1.490 (economia de R$ 60). Operação maior + 2 extras = R$ 2.070, enquanto Escalando a Operação ajustado custa R$ 1.950 (economia de R$ 120). O simulador deve recomendar a alternativa mais econômica com direitos suficientes, sem cobrar mais por não perceber uma faixa superior. Individual + 2 extras = R$ 970, mesmo valor da Equipe.

## 3. O que a mensalidade Imagine cobre

- Agentes configurados e gerenciáveis com nome, identidade visual/rosto ilustrado e personalidade dentro das permissões autorizadas.
- Painel para bases de conhecimento, configuração e treinamento, versões, testes, conexões e supervisão.
- Hospedagem e manutenção da **plataforma Imagine** dentro do escopo e capacidade definidos; não equivale a hospedagem ilimitada, chamadas de API ilimitadas, armazenamento ilimitado ou disponibilidade de recursos ainda não homologados.
- Integração nativa autorizada com produtos Imagine compatíveis, sem tarifa de conector duplicada; a assinatura do produto consumidor e custos de terceiros permanecem separados.
- Medição visível de consumo e controles de orçamento, a implementar e homologar.
- Ferramentas e integrações externas não homologadas, custos de provedores, mídia/voz e serviços de implantação personalizada não estão automaticamente incluídos.

**Implantação:** configuração pelo próprio cliente, guiada, **sem taxa de serviço adicional**. Serviço assistido proposto **R$ 490 por agente simples, pagamento único**; integrações complexas a partir de R$ 990 mediante escopo e aceite. Esses serviços ainda não foram novamente aprovados nesta rodada; não misturar sua contratação com a assinatura principal.

## 4. Conectar a conta do cliente ao provedor de IA (BYOK)

Jornada a implementar e homologar:

1. Cliente seleciona o pacote pelo Imagine Comercial, contrata via Portal/Financeiro e acessa pelo Imagine Conta.
2. Em **Provedor de IA**, visualiza passos para possuir conta da **plataforma da API OpenAI**, com faturamento no próprio nome. Uma assinatura ChatGPT não substitui o faturamento dessa API.
3. Cliente cria projeto próprio e, se necessário, credencial limitada ou conta de serviço; insere a credencial somente em formulário HTTPS autenticado, com mínimo privilégio, restrições de modelo e chave vinculada exclusivamente ao tenant. Não coletar senha da OpenAI, nem usar mensagens/e-mail para receber chaves; não expor ou registrar chave nos logs.
4. A Imagine valida acesso restrito e capacidade da credencial sem enviar mensagens reais para terceiros. O teste técnico com custo variável precisa ser claramente informado e autorizado.
5. Configura orçamento mensal, comportamento ao atingir o limite, modelos permitidos, agentes, conhecimento e canais autorizados.
6. Executa testes e aprova a publicação quando os canais estiverem homologados. O cliente pode revogar/rotacionar a chave sem perder a configuração dos agentes; perda da credencial suspende novas operações pagas.

A equipe Work deve verificar no momento da implementação os mecanismos atuais permitidos pela API da OpenAI, limites por projeto/credencial, termos e compatibilidade. **Não inventar OAuth direto com OpenAI** onde não houver suporte oficial. Criptografia em repouso e trânsito, RBAC, isolamento por empresa, rotação, trilha de auditoria e controle de abuso são obrigatórios. Não criar um proxy aberto ou replicar livremente chaves do cliente entre produtos.

## 5. Configuração de limite de gasto com IA

**Recurso solicitado/aprovado como direção:** o cliente poderá informar no painel Imagine um **orçamento de IA por mês**, exibido inicialmente em **US$**, que corresponde à moeda de referência do faturamento da API OpenAI. É um orçamento **separado da assinatura Imagine**. Se a interface apresentar reais, explicitar a cotação, a data e que é conversão estimada.

A configuração deve permitir:

- **Valor mensal:** exemplo US$ 25, alterável apenas por usuário com permissão financeira.
- **Alertas configuráveis:** sugestão inicial de 80%, 90% e 100%, sem compromisso de envio de alertas por canais não homologados.
- **Comportamento:** padrão recomendado **pausar novas gerações pagas** quando o teto estimado for alcançado; opção alternativa somente alertar, se o cliente aceitar conscientemente o risco.
- **Limites por agente, ferramenta e modelo**, sob teto consolidado da empresa quando suportados.
- **Sem expansão automática:** qualquer aumento requer autorização do titular/financeiro da empresa; o modelo de IA não pode modificar orçamento.
- **Prévia de consumo:** total acumulado, reservas em processamento, estimativa do próximo pedido, custo confirmado/conciliado e discriminação por agente/modelo.
- **Pausa segura:** suspender novas inferências e operações pagas, mas preservar acesso ao painel, histórico de eventos, atendimento manual ou mensagens fixas já autorizadas; sinalizar motivo e alternativa.

**Controle técnico:** validar orçamento **antes** de cada execução e reservar provisoriamente o custo máximo autorizado; reconciliar pelos tokens e ferramentas efetivamente medidos, com idempotência e prevenção de concorrência. Se o provedor, medidor ou credencial estiver indisponível, aplicar falha segura e evitar gasto irrestrito. Não permitir que chamadas vindas do WhatsApp, CRM, outros produtos ou subagentes contornem o teto da mesma empresa.

**Limite duplo recomendado:** orientar o cliente a configurar também o limite nativo de gasto **na própria conta/projeto/chave da OpenAI**, com aplicação rígida quando disponível, além do controle da Imagine. Alertas isolados na OpenAI não interrompem as solicitações. A aplicação de limites rígidos pode apresentar atraso e **o consumo/faturamento pode ultrapassar ligeiramente** o teto configurado. A Imagine não controla pedidos que o cliente executar fora de seus serviços.

**Referência oficial verificada em 23/12/2026:** https://help.openai.com/en/articles/9186755-managing-projects-in-the-api-platform e https://help.openai.com/en/articles/6614457-troubleshooting-api-usage-and-spend-limits. Reconfirmar controles na homologação.

**Calendário e moeda:** declarar explicitamente se o orçamento cobre o mês-calendário do provedor, ou o ciclo mensal do contrato Imagine, e reconciliar ambos na experiência. Não prometer que o limite de gastos da API em dólares se renova no mesmo dia que o contrato da Imagine sem validação.

## 6. Apresentação comercial e simulador

- Quatro cartões, identidade visual Imagine (**laranja #F9941D, preto #171B19, branco, DM Sans/Manrope**), com preço, agentes incluídos, recursos e frase **“Consumo de IA cobrado diretamente pelo provedor”**.
- Não mostrar créditos, franquias de respostas nem blocos de IA na vitrine. A versão anterior v0.2 com créditos incluídos deixa de representar a direção comercial.
- CTA de compra de agente e configuração de orçamento separados. Valores de agente extra por R$ 290/mês.
- Simulador mostra **mensalidade Imagine**, **configuração assistida opcional**, e **orçamento estimado da OpenAI** em linha informativa separada; **não somar limite de IA à fatura Imagine**.
- Exemplos calculáveis: Escalando 7 agentes R$ 1.950 + 1 extra R$ 290 = R$ 2.240/mês Imagine. Com implantação assistida de R$ 490, primeira cobrança Imagine R$ 2.730, sem incluir gastos externos. O orçamento US$ 40 significa teto-alvo do cliente na OpenAI, **não taxa fixa cobrada**.
- A página permanece em modo prévia. Nenhum limite, chave, agente real ou faturamento é alterado pelo simulador.

## 7. Critérios de aceite para Work

1. Inventariar a versão atual e o repositório real, preservando o projeto e a identidade Imagine. Evitar substituir a página Dev por outro HTML independente.
2. Corrigir planos: 1/3/5/7 agentes e valores aprovados/propostos, agente extra R$ 290; quatro planos responsivos em desktop e celular.
3. Retirar qualquer alegação de respostas/créditos incluídos na mensalidade e remover bloco de 1.000 respostas vendido pela Imagine.
4. Fazer BYOK por empresa, chaves segregadas com armazenamento seguro, rotação, revogação e auditoria; não transferir chaves entre empresas.
5. Implementar painel de orçamento mensal, alertas e pausa; garantir verificação pré-execução e conciliação entre canais, com falha segura.
6. Integrar ao Imagine Conta, Comercial, Portal/Financeiro, WhatsApp, CRM e Agentes sem duplicar cobrança ou agentes; revisar contratos já existentes antes de migração.
7. Testar: teto atingido, retentativas, chamadas simultâneas, modelo caro, ferramenta externa, custo tardio, chave revogada, dois tenants, botão de “somente alertar”, orçamento em USD, conversão opcional em reais, tráfego fora da plataforma, mudança de ciclo e falha de medição.
8. Não alterar contratos existentes nem publicar em produção sem autorização específica; entregar evidências, versão, commit, URL do ambiente de Dev, pendências e rollback.

**Status desta especificação:** documento para decisão e execução futura. A prévia v0.3 foi construída localmente e os cálculos foram testados; a função de controle de gastos está apenas representada na UI, **não integrada à API real**. O último pacote a R$ 1.950 é ajuste recomendado para proporcionalidade, não substituição irreversível do preço originalmente indicado de R$ 1.890.