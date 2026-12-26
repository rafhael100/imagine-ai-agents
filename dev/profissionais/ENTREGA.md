# Profissionais digitais · laboratório Dev

## Versão 3 · Ajuda de implantação · 26/12/2026

Esta entrega continua a PR #496 a partir de `8409434140cd96798ca2638f30636c070c0961ff`. A referência inicial do laboratório foi `fb75dbaadd83ffb5a1a137273dc8b4cd77da53fa`. A publicação do código e a instalação na VPS são etapas distintas.

### Resultado na VPS Dev

A revisão `c823574da351328cdcd13c67fb2ce246a78ea7ad` foi instalada em 26/12/2026. Na primeira execução, o roteiro do Chromium não localizou o campo de assunto pela correspondência exata do rótulo. A revisão corrigiu o seletor e repetiu com sucesso os cinco percursos e os 26 testes de domínio. As ações de edição usaram perfis sintéticos em banco descartável.

O arquivo ativo correspondeu ao candidato verificado. A cópia de segurança coincidiu com a versão anterior. O serviço retornou ativo, com as entradas integradas e o HTTPS verificados. Pelo Imagine Admin com segundo fator, o histórico anterior e a prévia de Respostas locais abriram em Controles. O pedido do laboratório permaneceu em análise. Na fila separada, o acompanhamento da empresa fictícia continuou aguardando responsável. Nenhuma orientação foi enviada e nenhuma solicitação existente foi editada.

### Como avaliar a ajuda

1. No ambiente descartável, simule um plano e abra **Profissionais · Dev → Configurações**. Escolha identidade e permissões, respostas locais, CRM fictício ou limite de consumo. Solicite ajuda e confira o protocolo.
2. Na administração do mesmo laboratório, abra **Controles** e clique em **Atualizar**. Analise o pedido. Se o assunto estiver em dúvida, peça ao titular que o confirme. Revise o texto antes de enviá-lo ao painel.
3. Como titular, atualize a tela, abra a área indicada na orientação e retorne por **Acompanhar ajuda**. Se precisar de ajuste, indique se faltou encontrar uma opção, se o teste teve outro resultado ou se o assunto mudou. Confira o retorno da equipe no mesmo protocolo.
4. Só o titular pode confirmar a conclusão ou cancelar. Confira o histórico após uma recarga. Ao iniciar outro pedido, o painel guarda os cinco anteriores, com até 24 etapas por protocolo. Os pedidos da versão 2 continuam legíveis. A data de uma análise antiga sem registro é apresentada como anterior, sem estimativa.

As orientações são opções fixas revisadas pela equipe no laboratório. A aprovação não ativa agentes. Não há mensagem externa, cobrança, uso de provedor ou escrita na fila de implantações dos clientes. Para conferir o painel autenticado existente, use apenas leitura e preserve os protocolos em aberto.

### Testes e instalação controlada

Em `dev/profissionais`, execute `python3 -B -m unittest`, `node --check painel.js`, `node consumo.test.cjs` e `node implantacoes.test.cjs`. Os testes adicionais de acesso e da Conta usam a referência privada de homologação em `AIA_REFERENCE`. Na rodada local completa passaram 41 testes Python, os quatro cenários de consumo e as verificações dos dois perfis em sete situações de ajuda. A atualização dos três componentes gerou o mesmo conteúdo que uma montagem limpa sobre a referência de teste. A montagem administrativa conservou a fila e os scripts passaram na análise de sintaxe.

Em uma pasta de testes privada do Dev, confira o SHA-256 de `preparar.py` contra a revisão publicada. Sem privilégios, execute `python3 -IB preparar.py COMMIT` com o identificador completo. É preciso ter Node, Playwright Core, Chromium da Sparticuz, bibliotecas e fontes locais já preparados. O script baixa os arquivos do commit, verifica os resumos e executa testes com dados fictícios. Em `navegador.cjs`, dois perfis usam o mesmo SQLite em memória e páginas interceptadas em 1440, 1024, 768, 390 e 320 px. Esse ensaio não comprova login ou segundo fator.

Para instalar, use uma pasta de operação exclusiva de root. Copie `instalar.py` e os sete arquivos de seu manifesto, com acesso restrito. Verifique o SHA-256 do instalador antes de executar `python3 -IB instalar.py` com cada ação. Interrompa se houver divergência.

- `plan` confere a base já atualizada do Admin e da vitrine, testa as entradas HTTPS e simula o ciclo completo no adaptador da Conta com banco temporário.
- `apply` repete as verificações, preserva a cópia `profissionais-v3.before`, atualiza o código e reinicia somente a Conta Dev. As sessões podem expirar. Em falha, tenta restaurar a cópia e validar o retorno.
- `verify` confere a versão ativa e as entradas. Confira também os controles na sessão administrativa da Imagine Conta.
- `back` restaura apenas o código anterior se a base corresponder. O banco do laboratório fica preservado. A interface anterior não reconhece todas as novas etapas. Evite movimentar protocolos da versão 3 até restabelecê-la.

## Histórico das versões anteriores

### Atualização incremental de 26/12/2026 · versão 2

A revisão `18c4d205e562bd1383ecbb0a86bd9562b8007508` fixa o código e os testes baixados pelo instalador desta atualização. A referência acima identifica a primeira instalação. O instalador atual exige essa versão do piloto com as correções de entrada e dos painéis já aplicadas. Ele confere os dois componentes incorporados e o estado da Conta contra o backup da etapa anterior, sem reescrever outras partes do serviço. O backup desta etapa é `profissionais-v2.before`. O instalador interrompe a atualização se a base divergir.

Em `dev/profissionais`, rode `python3 -B -m unittest`, `node --check painel.js`, `node consumo.test.cjs` e `node implantacoes.test.cjs`. No ensaio sem a referência privada, 29 testes Python passaram e seis foram ignorados. Passaram quatro cenários de consumo e três de renderização da implantação. Os testes usam dados sintéticos e verificam também a separação entre titulares, a repetição da análise e o retorno da situação ao cliente.

Após a atualização, recarregue Consumo com teto zero e confira o resumo e o campo editável. Em Memória, confira a fila antes e depois de aprovar uma resposta de teste. A aprovação deve retirar as sugestões das perguntas cobertas só para os agentes selecionados. Consulte uma variante, suspenda a resposta e repita a consulta. A nova sugestão deve ter uma ocorrência. A atualização não varre registros anteriores.

Em Configurações, a ajuda fictícia passa de solicitada para em análise quando o responsável usa **Analisar implantação** nos controles de Profissionais. O ensaio do instalador executa essas etapas no adaptador de serviço com banco descartável. A abertura da fila administrativa em `/implantacoes` exige autenticação própria e verificação separada no navegador. Não alterar pedidos de clientes.

## Como avaliar

Abra [Agentes Dev](https://agents-dev.imaginecomunica.com.br/cliente) com a Imagine Conta do titular de teste. Entre em **Profissionais · Dev**. Use somente dados fictícios. Simule seu pedido, confirme o aceite e a baixa em etapas separadas. Escolha SDR no catálogo. Ajuste identidade, objetivo e permissões, teste a versão e aprove. Alterar o perfil invalida o teste da versão anterior.

Em **Integrações**, use o CRM imobiliário fictício e uma referência de teste. Confira o consentimento, responda à qualificação e veja a síntese. Teste o retorno perdido e a consulta do recibo. Uma falha deixa o resultado pendente. A tela não comprova que um corretor ou cliente real foi contatado.

Em **Memória**, registre uma pergunta estável e a fonte, selecione os agentes e aprove a resposta. Faça a mesma pergunta. Confira o resultado local e o contador de chamadas. Pause o texto, repita a consulta e confira a sugestão para revisão. O provedor fictício serve para testar limites. Use o painel administrativo da Conta para ver as versões e os controles de pausa.

## Etapas verificadas na primeira instalação

| Referência | Resultado em homologação isolada | Limite |
|---|---|---|
| 0308c84 | [Auditoria](AUDITORIA.md) da Conta e dos adaptadores em Dev | A amostragem não homologa integrações externas. |
| fa0e87d | Cinco profissões v1, pedidos por vagas, personalização, teste, aceite e pausa. Validação de limites e reenvio. | Baixa fictícia. R$ 1.890 para sete vagas na simulação. R$ 1.950 pendentes. Preços e contratos existentes intactos. |
| 29df4c5 | Imagine Conecta. Entrada de lead, autorização por ferramenta, consulta, qualificação, encaminhamento, retorno e conciliação em CRM fictício. | Somente adaptador local. Sem campanhas, webhook público ou envio. |
| 492aa0e | Fontes revisadas por versão, variantes exatas, escopo, contexto temporário, sugestões, reversão, respostas locais e orçamento. | Filtro de temas dinâmicos heurístico. O uso simulado cobra cinco centavos de dólar fictícios por operação. Não é uma tarifa do provedor. |
| fb75dba | Extensão do painel R41, com a mesma sessão e origem, controle de CSRF e validação de função. Área administrativa sem acesso ao conteúdo das conversas. | Somente empresa e titular de teste. Conta e domínio testados com identidades descartáveis. |

## Evidências da primeira instalação

- `python3 -B -m unittest -v` em dev/profissionais. Treze testes do motor, cinco do instalador e três de percurso cobrem as cinco profissões, o isolamento por titular e a invalidação de propostas. Os seis testes de acesso e integração requerem Playwright e AIA_REFERENCE apontando para a referência privada de homologação com identidades fictícias em diretório de confiança. Sem essa referência, seis testes são ignorados. Resultado local completo de 27 testes aprovados.
- [Testes de integração da Conta](test_fluxo_conta.py) com banco temporário e conexão de rede bloqueada. Cliente e administração consultam o estado persistido pelo adaptador da Conta. Uma resposta perdida exige conciliação por protocolo e produz uma única confirmação no CRM fictício. A pausa do conector invalida a aprovação, mesmo após retomada. A memória aprovada continua disponível depois de esgotar o orçamento e revogar o provedor simulado. Os três cenários passaram nas referências de teste R41 e R74.
- `node --check painel.js` e `python3 -B test_painel.py` com a mesma referência privada, Chromium e Playwright. A variável AIA_EVIDENCE aponta para um diretório vazio de evidências locais. Oito percursos aprovados em 1440, 768, 390 e 320 px. O teste do cliente realiza o ciclo até a pausa e a recarga. A verificação administrativa abre os controles. A largura e a posição do menu são verificadas após as ações.
- O servidor de teste é interceptado pelo navegador local e despachado para a cópia privada da Conta. Isso não valida o 2FA individual, o túnel da VPS ou um pagamento.

## Operação e reversão das versões anteriores

Em 26/12/2026, a verificação na VPS Dev confirmou a versão calculada sobre a base anterior, os 13 testes de domínio e o retorno das entradas HTTPS após a instalação. O navegador externo chegou ao formulário da Conta para Agentes. A [evidência na PR #496](https://github.com/rafhael100/imagine-ai-agents/pull/496#issuecomment-8094443155) identifica as revisões instaladas. Os testes adicionais do adaptador são locais e não alteram o código em execução.

Somente na Conta Dev com autorização, conferir o instalador no commit da PR e usar uma pasta privativa de operação. Usar Python isolado sem cache. Ação `plan` confere o ambiente, revisão, seis hashes SHA-256, compatibilidade dos componentes, entradas HTTPS e execução com o usuário de serviço em pasta temporária. Ação `apply` repete as proteções, guarda a base sem sobrescrever o backup e substitui somente o código da Conta. As sessões podem expirar. Ação `verify` comprova identidade do arquivo e entradas HTTPS. Em falha após a troca, tenta restaurar a versão anterior e validar novamente. Ação `back` recompõe a base verificada sem baixar código. Não reverter se outra revisão já tomou o lugar desta. O arquivo do laboratório é separado, com permissão 0600, e permanece isolado na reversão.

## Pendências antes de oferecer o produto

1. Validar com o titular o fluxo autenticado. Rever consentimento, minimização, descarte periódico fora do acesso ao painel, auditoria durável, testes de carga, acessibilidade e autorização multiempresa. A limpeza temporal atual ocorre ao acessar o escopo.
2. Homologar o vínculo de assinatura e vagas no Comercial e Portal, inclusive cancelamento e vigência. Evitar contratação em paralelo. Integrar a fila de implantação assistida após homologação.
3. Definir com o provedor uma delegação permitida. Não pedir ou transferir chaves pessoais. Validar revogação real, telemetria oficial, reserva e conciliação de custos antes de liberar qualquer consumo. [Referência técnica](https://developers.openai.com/api/reference/overview) e [acordo aplicável](https://openai.com/policies/services-agreement/).
4. Homologar um CRM parceiro em sandbox. Validar APIs, autenticação e assinatura de eventos, devolutiva, limites, finalidade e sincronização. Manter falhas pendentes de conciliação. Sem autorização para executar ações em terceiros.
5. Validar qualidade das outras profissões e da colaboração, voz, gestão de versões em escala e análises com amostra real autorizada. Não há inferência real de modelo, treino autônomo ou promessa de economia.
