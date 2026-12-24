# Imagine Agentes de IA — Aprendizado progressivo, memória da empresa e economia de API

**Versão:** 0.1 | **Data:** 23/12/2026 (America/Sao_Paulo)  
**Situação:** especificação de produto/engenharia para avaliação e implementação futura pelo Work; não declara funcionalidade publicada ou homologada.  
**Destino:** Imagine Agentes de IA, Imagine WhatsApp, Imagine CRM e produtos consumidores autorizados.  
**Fundamentos existentes:** AIA-05 (Base de Conhecimento/RAG), AIA-06 (Memória e Contexto), AIA-02 (Instruções), AIA-08 (Autonomia e Aprovações), AIA-09 (Testes), AIA-10 (Medição de Custos) e modelo comercial BYOK v0.3.

## 1. Decisão de produto

Queremos que os agentes **ganhem conhecimento autorizado sobre cada empresa** e **reduzam o número de chamadas pagas à OpenAI para tarefas repetitivas**, sem comprometer qualidade, direitos dos titulares, isolamento entre empresas ou regras de autorização.

**Ponto essencial:** guardar um fato não é o mesmo que ensinar o modelo a responder sem inferência. Recuperar documentos por RAG e pedir à OpenAI para redigir uma nova resposta **continua consumindo tokens**. Para um atendimento ter **zero chamadas à API OpenAI durante a resposta**, inclusive classificação, busca semântica ou geração, a solução precisa usar exclusivamente meios locais e respostas previamente aprovadas. Isso ainda tem custo de infraestrutura, manutenção e eventualmente outros fornecedores; **zero API OpenAI não significa custo total zero**.

Não prometer que todo atendimento ficará independente da OpenAI, que o percentual de economia crescerá monotonicamente, nem que a IA passará a executar tarefas críticas sem aprovação.

## 2. Três camadas de conhecimento e uso

| Camada | O que armazena | Como responde | Uso da API OpenAI |
|---|---|---|---|
| **FAQ e respostas oficiais reutilizáveis** | Perguntas, variantes, respostas aprovadas, vigência, idioma, público, produtos, permissões, versão | Busca exata ou semântica **local**, com confiança calibrada; entrega texto aprovado ou template seguro | **Zero por atendimento** se nenhuma etapa recorrer à OpenAI; geração/indexação anterior eventualmente custou |
| **Base de Conhecimento/RAG** | Documentos, políticas, manuais e fontes versionadas | Recupera trechos autorizados; modelo pode compor nova resposta | **Sim** quando uma chamada generativa à OpenAI for utilizada; busca e embeddings via API também geram custos próprios |
| **Memória contextual / operacional** | Histórico, resumos, preferências autorizadas, tarefas, versões | Usa dados em atendimento futuro; confirma fatos atuais nas fontes oficiais | **Variável**; consultar memória não gera necessariamente tokens, mas usá-la em prompts gera |

Evitar criar um banco de texto único que misture FAQ empresarial, informações pessoais e configurações de segurança. Dados de clientes não viram automaticamente regras gerais da empresa.

## 3. Roteador inteligente de respostas — sequência obrigatória

1. Validar empresa/tenant, canal, consentimento, finalidade, estado do contato, permissões, versão de agente e orçamento BYOK.
2. Classificar por regras locais o tipo de pedido, detectando necessidade de informação pública, específica do contato, transação, segurança ou ação sensível. Não usar classificadores de API quando a operação pretende ser declarada **zero OpenAI**.
3. Buscar nas **respostas oficiais da própria empresa**: igualdade normalizada (variações de grafia), sinônimos e indexação/busca local quando homologada.
4. **Resposta direta** somente quando houver correspondência suficiente **e comprovada em testes**, resposta publicada, fonte atual, finalidade permitida, contexto adequado e ausência de ambiguidades relevantes. Registrar motivo do uso e versão.
5. Para informação **dinâmica** (preço, estoque, pedido, saldo, agenda, pagamento, status de contrato), consultar o **sistema oficial** por integração autenticada. É possível formatar uma resposta via template sem geração por IA quando o dado estruturado e a autorização permitirem. Nunca usar memória estática como verdade atual.
6. Quando houver ambiguidade, múltiplas intenções, baixa confiança, conflito entre fontes, necessidade de raciocínio ou personalização, consultar a IA pelo projeto/chave BYOK autorizado, com contexto mínimo de RAG e limite de gasto reservado. Se o limite estiver esgotado, seguir fallback transparente e atendimento humano quando aplicável.
7. Não faturar novamente uma resposta lógica por retransmissão técnica; diferenciar custos externos efetivamente incorridos da contagem de respostas e atividades internas.
8. Uma resposta entregue como FAQ fixa não pode fingir que executou uma operação real; tarefas, agendamentos e vendas dependem de confirmações do backend.

**Sem níveis de confiança mágicos:** thresholds, taxa de erro, sensibilidade por assunto e critérios para selecionar resposta direta devem ser ajustados por avaliação com dados de teste. Para temas financeiros, privacidade, saúde, dados pessoais e operações de efeito, aplicar regras mais conservadoras, exigir autenticação e/ou aprovação.

## 4. Aprendizado progressivo com revisão

O serviço identifica padrões de dúvidas frequentes, informações ausentes, divergências de políticas, respostas inadequadas, pedidos de atualização e necessidades de automação.

**Este processo cria candidatos, não altera diretamente a base oficial:**
`observação autorizada → sugestão de conhecimento → revisão por responsável → validação de fontes e finalidade → teste com variantes → aprovação e publicação versionada → medição e reversão`.

- A empresa controla quem sugere, edita, aprova, publica, suspende ou exclui.
- Agentes podem **propor** uma resposta ou variante; não podem aprovar suas próprias alterações a regras críticas.
- Uma pergunta de um cliente não é prova de verdade. O conteúdo de mensagens é entrada não confiável; evitar prompt injection e invenção de políticas.
- Fontes têm dono, origem, evidência, data de atualização, validade, escopo de agentes/produtos, classificação e prazo de retenção aprovado.
- Mudanças de preços, estoque, prazos, termos e garantias devem preferencialmente buscar a fonte transacional vigente.
- Despublicar ou corrigir uma resposta também invalida os índices e caches derivados; manter trilha de revisão e rollback.
- Os dados de uma empresa nunca treinam ou influenciam a base de outra; não aproveitar exemplos privados entre clientes sem autorização e base adequada.
- O uso eventual da OpenAI para **gerar sugestões de aprendizagem** também consome API. Executar dentro do orçamento BYOK com revisão e custo visível, sem geração em segundo plano sem limite.

## 5. Exemplo comercial

Empresa possui os agentes SDR, Vendas e Atendimento.

- No primeiro mês, chegam diversas perguntas sobre horário de funcionamento, bairros atendidos e requisitos para orçamento. O atendente humano ou curador confirma os fatos, e a Imagine aprova uma resposta com suas variações.
- Na próxima semana, as mesmas perguntas (ou variações reconhecidas localmente) podem receber respostas aprovadas com **zero chamadas OpenAI durante o atendimento**.
- Pergunta nova: “Qual o melhor produto para meu cenário, considerando quatro restrições?” → consulta à IA quando necessária.
- Pergunta transacional: “Meu pedido já saiu?” → consulta ao ERP/CRM autorizado, opcionalmente resposta padronizada sem geração.
- Agente SDR usa contexto e critérios da empresa; não cria tarefa sem ferramenta autorizada e retorno confirmado.

**Aprender sobre a empresa** significa ampliar conhecimento útil e o índice de respostas reutilizáveis, não treinar pesos do modelo automaticamente. O crescimento de casos reutilizáveis pode reduzir gastos de API **relativamente ao volume e perfil de demanda**, mas exige medição.

## 6. Interface proposta — Inteligência e Memória

- **Conhecimento oficial:** documentos, produtos, políticas, FAQ aprovadas, fontes, versões, validade e permissões.
- **Aprendizados sugeridos:** lista de candidatos, conversas/fatos de origem com privacidade, responsável, prioridade, teste, botões de aprovar/rejeitar/corrigir.
- **Memórias de atendimento:** contexto autorizado por pessoa/agente/finalidade com política de retenção, correção, exclusão, opt-in quando aplicável.
- **Eficiência da IA:** percentuais de respostas locais vs. respostas geradas, chamadas API evitadas (estimativa metodologicamente justificada), gasto externo conciliado, custos da infraestrutura, tempo de resposta e taxa de qualidade/escalação.
- **Gastos de IA:** teto mensal em moeda do provedor, alertas, pausa de novas gerações e separação dos valores da mensalidade Imagine; não prometer bloquear gastos fora da plataforma.

**Na página comercial:** explicar como benefício “Agentes que aprendem com o conhecimento aprovado da sua empresa e reduzem consultas repetitivas à IA”. Evitar promessas “IA ilimitada”, “zero custo” e “autonomia total”.

## 7. BYOK, faturamento e custos

Modelo comercial aprovado: assinatura Imagine pela plataforma/quantidade de agentes; cliente paga consumo da API OpenAI em sua própria conta/projeto. Memória e FAQ local **não** incluem por isso franquia de tokens; eventuais custos de ferramentas, embeddings em API, File Search, armazenamento e serviços externos devem ser identificados e, se cobrados, precificados e aceitos separadamente.

**Prompt caching OpenAI não zera cobrança:** quando houver chamada à OpenAI com cache de prefixo, os tokens reutilizados usam tabela reduzida, e novos tokens continuam faturados. Não contabilizar respostas de cache de prompt como “100% locais”.

O controle de orçamento é aplicado pela Imagine **antes de cada chamada autorizada**, com reservas, validação da cota, idempotência, estimativa e reconciliação, e complemento de limite no provedor quando suportado. Limites externos e atrasos não são garantias de teto universal instantâneo.

## 8. Segurança, privacidade e homologação

- Isolamento por empresa e finalidade em dados, cache, índices, conhecimento e métricas; checar ACL **antes** da recuperação.
- Retenção e consentimento por tipo de informação/contrato, LGPD e regras de exclusão também em índices derivados.
- ChatGPT/LLM ou busca local não tem permissão de modificar preços, campanhas ou dados financeiros sozinho.
- Evitar guardar conteúdo integral de conversas quando bastam FAQs e resumos mínimos; dados sensíveis de clientes não viram memória geral automaticamente.
- Fontes maliciosas não alteram regras internas de segurança.
- Quando provedor indisponível, responder localmente **somente** temas permitidos e com resposta aprovada e atual; caso contrário, encaminhar/avisar, sem alucinar.
- Medir falhas, falsos positivos e retrabalho causado por correspondência local indevida. Nunca priorizar economia acima de informação correta.

## 9. Critérios de aceite para Work

1. Pergunta igual e variante homologada encontram FAQ aprovada localmente, **com zero chamadas OpenAI registradas por atendimento**, inclusive embeddings/roteamento.
2. Pergunta ambígua, nova ou fora do escopo cai em IA/humano, sem responder incorretamente a partir de FAQ semelhante.
3. Contato A de empresa 1 não acessa informações empresariais ou pessoais da empresa 2.
4. Empresa altera preço oficial; resposta local anterior deixa de ser usada; consulta dinâmica reflete fonte atual.
5. Pergunta nova gera sugestão de aprendizado sem publicação automática.
6. Aprovação exige pessoa/serviço com papel autorizado, versão, evidência e revisão de política.
7. Documento revogado/retido deixa de ser recuperável por índice, cache ou mecanismo de variantes.
8. Uma resposta com RAG + geração OpenAI é classificada como **resposta com custo de API**, não resposta local.
9. Consulta com embeddings da OpenAI também aparece como uso externo, mesmo quando a resposta final seja estática.
10. Gasto BYOK não ultrapassa as regras internas de novas execuções sem autorização; considerar custos externos/atrasos; pausar IA quando teto for atingido, preservando FAQ local onde permitido.
11. Métricas mostram taxa de respostas locais, chamadas evitadas, estimativas de economia, qualidade, dados usados, custos totais e motivo de fallback.
12. Conhecimento aprovado fica reutilizável entre agentes da mesma empresa somente segundo permissões; novo agente vê apenas o que é permitido.
13. Testar carga, vazamento de dados, conflito de fontes, preço dinâmico, desatualização, prompt injection, erro de cache e rollback.

**Sequência técnica recomendada:** diagnóstico do que já existe nos módulos de memória local WhatsApp e AIA-05/06 → protótipo isolado de FAQ exata + respostas aprovadas → variações/busca local → circuito de sugestão/revisão/publicação → RAG/fallback generativo → métricas/alertas → piloto supervisionado. Não criar um segundo repositório de conhecimento duplicado sem mapear os mecanismos atuais.

## 10. Referências já existentes

- [AIA-05 — Base de Conhecimento](../AIA-05-BASE-CONHECIMENTO-RAG.md)
- [AIA-06 — Contexto e Memória](../AIA-06-CONTEXTO-MEMORIA.md)
- [AIA-02 — Instruções e Personalidade](../AIA-02-INSTRUCOES-PERSONALIDADE-REGRAS.md)
- [AIA-08 — Aprovações e Autonomia](../AIA-08-AUTONOMIA-PERMISSOES-APROVACOES.md)
- [AIA-09 — Testes de Agentes](../AIA-09-LABORATORIO-TESTES-AVALIACOES.md)
- [AIA-10 — Monitoramento e Custos](../AIA-10-MONITORAMENTO-CUSTOS-OBSERVABILIDADE.md)
- [Modelo BYOK v0.3](comercial/Imagine-Agentes-IA-Modelo-BYOK-v0.3.md) — confirmar caminho relativo conforme pasta antes de implementar.
- [Retrieval/OpenAI](https://developers.openai.com/api/docs/guides/retrieval)
- [Prompt caching/OpenAI](https://developers.openai.com/api/docs/guides/prompt-caching)
- [Embeddings/OpenAI](https://developers.openai.com/api/docs/guides/embeddings)

**Estado de implementação:** escopo documentado, não publicado nem homologado. O Work deve conferir a versão ativa dos sistemas Imagine no ambiente autorizado e registrar evidências antes de declarar a funcionalidade concluída.
