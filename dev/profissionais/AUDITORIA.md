# Profissionais digitais · auditoria de 26/12/2026

Referência de código e planejamento em 2e5361e. A direção autorizou desenvolvimento, documentação e homologação isolada. O escopo desta entrega é o laboratório do produto. Não há autorização para consumo pago, migração de contratos, envio ou publicação em produção.

| Área | Constatação | Consequência |
|---|---|---|
| Imagine Conta Dev | A entrada em /cliente encaminhou à Conta. A inspeção de funções do serviço no Dev confirmou o adaptador e o painel de equipes. | Usar a mesma sessão, a validação de origem e a proteção CSRF existentes. |
| Persistência | Consulta de metadados em modo de leitura confirmou proposals25, studio35, drafts36 e work26. | Preservar os históricos. Estado de testes em SQLite separado, sem migrar essas tabelas. |
| Versões | Amostragem dos hashes estruturais de db25, html25, agents25, orders35, running40, dispatch40, init26, query26 e handle26 coincidiu com a reconstrução R41. active36 divergiu. | Nenhuma substituição integral. Não alterar direitos financeiros, processos de cobrança ou leitura da vigência. |
| Venda | O catálogo da Conta corresponde à lógica por função e faixa de desconto. A trilha R35–40 tem pedidos, aprovação, baixa Dev, implantação e vínculos no Portal. | Nova referência de vagas somente em pedido de teste identificado. Não converter os pedidos anteriores nem presumir elegibilidade de um cliente real. |
| Atendimento | Há consultas locais, funções anteriores de geração, times, protocolos, supervisão e rotinas. O serviço anterior de simulação também está ativo. | Não assumir que o conector pago, o titular de uma chave, a permissão de contato ou o provedor externo estejam homologados. |
| Dados e permissões | Na referência do painel, o par de empresa e titular vem do servidor. O legado tem uma empresa de piloto. | Nenhum seletor arbitrário de tenant. Para outros clientes é preciso validar o vínculo do Portal por sessão e vigência a cada operação. |
| Lacunas | Não foi demonstrado o fluxo completo por vagas, SDR com confirmação de um CRM de terceiro, governança de memória por finalidade ou conciliação de custo por provedor. | Cobrir o percurso em laboratório isolado com dupla empresa fictícia. |

## Plano de implementação

1. Estender o painel e o despachante existentes com um módulo isolado, cinco templates v1, orçamento separado e ativação após teste e aceite individual. O administrador titular supervisiona. O cliente controla a aprovação.
2. Implementar um adaptador Imagine Conecta de teste, com autorização, contrato de evento, tratamento de falhas, confirmação do sistema dono e rastreabilidade.
3. Separar fontes aprovadas, contexto com expiração e propostas de aprendizagem. Testar economia de chamadas locais, ambiguidade, correção, reversão, consumo e revogação.
4. Limitar transferências por função, exigir revisão e permitir pausa. Verificar usabilidade, administração e recuperação em bases descartáveis.

O código novo fica em dev/profissionais. Os testes usam uma cópia privada da versão de referência fora do Git. A alteração deve ser reversível sem reescrever as tabelas atuais.

## Referências e limites

Foram consultados AIA-01 a AIA-12, o roadmap v0.1, a especificação de profissões e ativação, o modelo BYOK v0.3, o documento de aprendizado progressivo v0.1 e a diretriz de contratação centralizada. A central técnica não recebe chaves de terceiros. [Autenticação oficial](https://developers.openai.com/api/reference/overview) e [acordo de serviços](https://openai.com/policies/services-agreement/) orientam a validação de uma integração autorizada pelo provedor. Chaves de API, OAuth presumido, identidade federada e despesas reais estão fora deste laboratório.
