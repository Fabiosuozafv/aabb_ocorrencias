# Manual do Usuário - Sistema de Ocorrências AABB (Versão Completa Final)

## Visão Geral do Sistema

O Sistema de Ocorrências AABB é uma solução completa e profissional para gerenciamento de ocorrências no clube. O sistema oferece funcionalidades avançadas que atendem a todas as necessidades de registro, monitoramento, análise, notificação automática e controle rigoroso de acesso.

## URL de Acesso

**Sistema Online:** https://0vhlizcg0yp6.manus.space

## Credenciais Iniciais

**Usuário Administrador:**
- **Usuário:** admin
- **Senha:** admin123
- **Tipo:** Master (Administrador)

**IMPORTANTE:** Altere a senha padrão imediatamente após o primeiro acesso.

## Funcionalidades Principais

### 1. Sistema de Registro Seguro com Aprovação

#### Como Funciona o Novo Sistema de Segurança

O sistema agora implementa um processo rigoroso de aprovação de usuários que garante que apenas pessoas autorizadas pelo clube possam acessar e registrar ocorrências.

#### Processo de Registro para Novos Usuários

1. **Registro Inicial:** Qualquer pessoa pode se registrar na página inicial
2. **Status Pendente:** O usuário fica com status "Pendente de Aprovação"
3. **Bloqueio de Acesso:** Não consegue fazer login até ser aprovado
4. **Notificação aos Administradores:** Badge visual indica usuários pendentes
5. **Aprovação Manual:** Apenas usuários master podem aprovar ou rejeitar

#### Para Administradores: Como Aprovar Usuários

1. **Acesse o Menu:** Clique no ícone ☰ no header
2. **Seção "Aprovar Usuários":** Verá um badge com o número de pendentes
3. **Visualize Solicitações:** Lista completa com informações dos candidatos
4. **Tome Decisão:** Clique em "Aprovar" ou "Rejeitar"
5. **Confirmação:** Sistema solicita confirmação antes de executar a ação

#### Informações Disponíveis para Aprovação

- **Nome de usuário e email** do solicitante
- **Data de registro** da solicitação
- **Tempo de espera** (destaque para solicitações antigas)
- **Estatísticas gerais** de usuários no sistema

### 2. Sistema de Registro de Ocorrências

#### Campos Obrigatórios para Registro

- **Data e Hora:** Automaticamente preenchidos com data/hora atual
- **Local:** Onde ocorreu o incidente (ex: Piscina, Quadra, Restaurante)
- **Nome do Associado:** Nome completo da pessoa envolvida
- **Código do Associado:** Número de identificação do associado
- **Descrição da Ocorrência:** Relato detalhado do que aconteceu

#### Como Registrar uma Ocorrência

1. **Acesse o Dashboard:** Após fazer login, você estará na tela principal
2. **Clique em "Nova Ocorrência":** Botão azul no canto superior direito
3. **Preencha os Campos:** Todos os campos são obrigatórios
4. **Salve a Ocorrência:** Clique em "Salvar Ocorrência"
5. **Confirmação:** Sistema mostra mensagem de sucesso

#### Identificação Automática

O sistema registra automaticamente quem criou cada ocorrência, garantindo rastreabilidade completa de todas as ações.

### 3. Sistema de Filtros Avançados

#### Filtros Disponíveis

- **Data da Ocorrência:** Selecione uma data específica
- **Local:** Filtre por local específico (Piscina, Quadra, etc.)
- **Nome do Associado:** Busque por nome completo ou parcial
- **Código do Associado:** Filtre por código específico
- **Registrado Por:** (Apenas Masters) Filtre por quem registrou

#### Como Usar os Filtros

1. **Acesse a Área de Filtros:** Localizada acima da lista de ocorrências
2. **Selecione os Critérios:** Preencha um ou mais campos de filtro
3. **Aplique o Filtro:** Clique em "Filtrar"
4. **Limpe os Filtros:** Use "Limpar" para remover todos os filtros

#### Combinação de Filtros

Você pode combinar múltiplos filtros para buscas mais específicas. Por exemplo: filtrar por "Piscina" + "João Silva" para ver todas as ocorrências do João na piscina.

### 4. Gerenciamento de Usuários (Apenas Masters)

#### Funcionalidades de Gerenciamento

- **Listar Usuários:** Visualize todos os usuários do sistema
- **Buscar Usuários:** Encontre usuários por nome ou email
- **Promover a Master:** Conceda privilégios administrativos
- **Rebaixar para Comum:** Remova privilégios administrativos
- **Excluir Usuários:** Remova usuários do sistema permanentemente

#### Como Gerenciar Usuários

1. **Acesse o Menu:** Clique no ícone ☰ no header
2. **Selecione "Gerenciar Usuários":** Segunda opção do menu
3. **Use a Busca:** Digite nome ou email para encontrar usuários específicos
4. **Escolha a Ação:** Clique nos botões de ação ao lado de cada usuário
5. **Confirme a Operação:** Sistema solicita confirmação para ações críticas

#### Estatísticas de Usuários

O sistema exibe estatísticas em tempo real:
- Total de usuários cadastrados
- Número de usuários master
- Número de usuários comuns

### 5. Sistema de Exportação de Dados

#### Tipos de Exportação Disponíveis

- **Exportação Filtrada:** Use os filtros para selecionar dados específicos
- **Exportação Completa:** Exporte todos os dados do sistema
- **Exportação por Associado:** Dados específicos de um associado

#### Como Exportar Dados

1. **Acesse "Exportar Dados":** Terceira opção do menu lateral
2. **Configure os Filtros:** Selecione os critérios desejados
3. **Visualize o Preview:** Clique em "Visualizar Preview" para ver os dados
4. **Exporte para CSV:** Clique em "Exportar CSV" para download

#### Formato dos Dados Exportados

Os arquivos CSV incluem todas as informações das ocorrências:
- Data e hora da ocorrência
- Local do incidente
- Dados do associado (nome e código)
- Descrição completa
- Informações de quem registrou
- Data de criação do registro

### 6. Sistema de Notificações de Limite

#### Funcionalidade de Monitoramento

O sistema monitora automaticamente associados que atingem um número específico de ocorrências em um período determinado, permitindo ação preventiva.

#### Como Configurar e Usar

1. **Acesse "Notificações":** Quarta opção do menu lateral
2. **Configure os Parâmetros:**
   - **Limite de Ocorrências:** Número que dispara o alerta (ex: 4)
   - **Período em Dias:** Janela de tempo para análise (ex: 30 dias)
3. **Execute a Verificação:** Clique em "Verificar Limites"
4. **Analise os Resultados:** Sistema mostra associados que atingiram o limite

#### Informações Fornecidas

- **Lista de Associados:** Quem atingiu o limite configurado
- **Classificação por Níveis:** Atenção (4-5 ocorrências) e Crítico (6+)
- **Estatísticas do Período:** Total de ocorrências, associados únicos
- **Detalhes Individuais:** Histórico completo de cada associado
- **Análise de Locais:** Onde cada associado teve mais ocorrências

### 7. Notificações Automáticas por E-mail

#### Sistema de E-mail Profissional

O sistema envia automaticamente e-mails formatados profissionalmente para todos os usuários master quando associados atingem limites críticos.

#### Como Configurar E-mails Automáticos

1. **Acesse a Seção de Notificações Automáticas:** Dentro de "Notificações"
2. **Configure os Parâmetros:** Limite e período para verificação automática
3. **Teste o E-mail:** Use "Testar E-mail" para verificar configuração
4. **Dispare Manualmente:** Use "Enviar Notificação Agora" quando necessário

#### Conteúdo dos E-mails

Os e-mails incluem:
- **Design Profissional:** Logo e cores da AABB
- **Estatísticas Resumidas:** Quantos associados no limite
- **Lista Detalhada:** Nome, código, total de ocorrências
- **Classificação Visual:** Badges coloridos por nível de atenção
- **Link Direto:** Acesso rápido ao sistema
- **Recomendações:** Orientações para ações preventivas

### 8. Controle de Acesso e Permissões

#### Níveis de Usuário

**Usuário Comum:**
- Registrar novas ocorrências
- Visualizar apenas suas próprias ocorrências
- Usar filtros básicos (data, local)
- Exportar apenas seus próprios dados

**Usuário Master (Administrador):**
- Todas as funcionalidades de usuário comum
- Visualizar todas as ocorrências do sistema
- Editar e excluir qualquer ocorrência
- Gerenciar usuários (promover, rebaixar, excluir)
- Aprovar novos usuários
- Acessar sistema de notificações
- Exportar todos os dados do sistema
- Receber notificações automáticas por e-mail

#### Segurança Implementada

- **Autenticação Obrigatória:** Login necessário para todas as operações
- **Aprovação Manual:** Novos usuários precisam ser aprovados
- **Controle de Sessão:** Timeout automático por inatividade
- **Logs de Auditoria:** Registro completo de todas as ações
- **Rate Limiting:** Proteção contra tentativas de abuso
- **Validação de Dados:** Sanitização de todas as entradas

### 9. Interface e Navegação

#### Menu Lateral Responsivo

O sistema possui um menu lateral moderno que se adapta a diferentes dispositivos:

**Para Desktop:**
- Menu sempre visível na lateral esquerda
- Navegação rápida entre seções

**Para Mobile/Tablet:**
- Menu retrátil ativado pelo botão ☰
- Overlay que fecha automaticamente após seleção

#### Seções Disponíveis

1. **Dashboard:** Tela principal com lista de ocorrências
2. **Gerenciar Usuários:** (Apenas Masters) Administração de usuários
3. **Aprovar Usuários:** (Apenas Masters) Aprovação de novos registros
4. **Exportar Dados:** (Masters: todos os dados / Comuns: próprios dados)
5. **Notificações:** (Apenas Masters) Sistema de monitoramento e alertas

#### Design Responsivo

- **Cores da AABB:** Tema azul e branco oficial
- **Logo Integrado:** Identidade visual do clube
- **Adaptação Automática:** Funciona em computadores, tablets e celulares
- **Feedback Visual:** Animações e transições suaves

### 10. Logs de Auditoria e Segurança

#### Eventos Registrados

O sistema mantém logs detalhados de todas as ações importantes:

- **Autenticação:** Logins, logouts, tentativas falhadas
- **Ocorrências:** Criação, edição, exclusão de registros
- **Usuários:** Criação, aprovação, promoção, exclusão
- **Exportações:** Quem exportou quais dados e quando
- **Notificações:** Envios de e-mail e verificações de limite

#### Informações dos Logs

Cada entrada de log inclui:
- **Timestamp:** Data e hora exata da ação
- **Usuário:** Quem executou a ação
- **Tipo de Evento:** Categoria da ação realizada
- **Detalhes:** Informações específicas sobre a ação
- **IP/Sessão:** Dados técnicos para rastreamento

## Instruções de Uso Diário

### Para Funcionários (Usuários Comuns)

1. **Acesso Diário:**
   - Acesse o sistema com suas credenciais
   - Verifique se há ocorrências recentes no dashboard

2. **Registro de Ocorrências:**
   - Registre imediatamente qualquer incidente
   - Seja detalhado na descrição
   - Verifique se todos os campos estão corretos

3. **Consulta de Histórico:**
   - Use os filtros para encontrar ocorrências específicas
   - Exporte seus dados quando necessário para relatórios

### Para Administradores (Usuários Master)

1. **Verificação Matinal:**
   - Verifique badge de usuários pendentes de aprovação
   - Aprove ou rejeite solicitações conforme política do clube
   - Revise ocorrências registradas no dia anterior

2. **Monitoramento Semanal:**
   - Execute verificação de limites de ocorrências
   - Analise associados que requerem atenção
   - Configure notificações automáticas conforme necessário

3. **Gestão Mensal:**
   - Exporte dados para análise de tendências
   - Revise logs de auditoria para segurança
   - Atualize configurações conforme necessário

## Solução de Problemas Comuns

### Problemas de Acesso

**"Sua conta ainda não foi aprovada"**
- Solução: Entre em contato com um administrador do clube
- Causa: Conta registrada mas não aprovada por um master

**"Credenciais inválidas"**
- Solução: Verifique usuário e senha, use "Esqueci minha senha" se disponível
- Causa: Erro de digitação ou senha incorreta

### Problemas de Funcionalidade

**"Não consigo ver o menu de gerenciamento"**
- Solução: Apenas usuários master têm acesso a essas funcionalidades
- Causa: Usuário comum tentando acessar funções administrativas

**"Exportação não funciona"**
- Solução: Verifique se há dados nos filtros selecionados
- Causa: Filtros muito restritivos que não retornam resultados

### Problemas de E-mail

**"Não recebo notificações por e-mail"**
- Solução: Verifique spam/lixo eletrônico, teste configuração de e-mail
- Causa: Configuração de e-mail incorreta ou filtros de spam

## Backup e Manutenção

### Proteção de Dados

- **Backup Automático:** Sistema mantém backup de todos os dados
- **Logs Permanentes:** Histórico completo de ações preservado
- **Exportação Regular:** Recomenda-se exportar dados mensalmente

### Manutenção Preventiva

- **Verificação Mensal:** Revise logs de segurança
- **Limpeza de Dados:** Remova usuários inativos conforme política
- **Atualização de Senhas:** Altere senhas administrativas regularmente

## Suporte e Contato

### Para Questões Técnicas

- **Problemas de Acesso:** Entre em contato com administradores do clube
- **Dúvidas sobre Funcionalidades:** Consulte este manual ou administradores
- **Problemas Técnicos:** Reporte para a administração do clube

### Treinamento

- **Novos Usuários:** Recomenda-se treinamento básico antes do uso
- **Administradores:** Treinamento completo sobre todas as funcionalidades
- **Atualizações:** Comunicação sobre novas funcionalidades quando implementadas

## Conclusão

O Sistema de Ocorrências AABB representa uma solução completa e profissional para gerenciamento de ocorrências no clube. Com funcionalidades avançadas de segurança, monitoramento, análise e notificação, o sistema garante controle total sobre os registros de ocorrências, permitindo ação preventiva e gestão eficiente.

A implementação do sistema de aprovação de usuários garante que apenas pessoas autorizadas tenham acesso ao sistema, mantendo a integridade e segurança dos dados do clube.

Use este manual como referência para aproveitar ao máximo todas as funcionalidades disponíveis e manter o clube seguro e bem gerenciado.

---

**Sistema de Ocorrências AABB - Versão Completa Final**
**Solução Profissional de Gerenciamento**
**Setembro 2025**

