"""Catálogo de perfis disponíveis na plataforma."""
from dataclasses import dataclass

from harness.engine import Session


@dataclass(frozen=True)
class AgentProfile:
    agent_id: str
    name: str
    title: str
    description: str
    stage: str | None
    icon: str
    accent: str
    instructions: str
    skills: tuple[str, ...]
    context_files: tuple[str, ...]
    base_knowledge: tuple[str, ...]
    prompts: tuple[tuple[str, str], ...]

    def create_session(self, provider='dry-run', model='', endpoint=None):
        return Session(
            provider=provider,
            model=model,
            endpoint=endpoint,
            agent_name=self.name,
            agent_instructions=self.instructions,
            allowed_skills=self.skills,
            context_files=self.context_files,
            base_knowledge=self.base_knowledge,
        )


CYBERSEC_SKILLS = (
    'vulnerability-analysis',
    'incident-response',
    'threat-intelligence',
    'log-analysis',
    'security-code-review',
    'security-assessment',
    'security-report',
)

CYBERSEC_AGENT = AgentProfile(
    agent_id='cybersec',
    name='CyberSec Agent',
    title='Análise defensiva de cibersegurança',
    description='Ajuda a investigar, priorizar e comunicar riscos de segurança com base nas evidências fornecidas.',
    stage=None,
    icon='🛡️',
    accent='#28d7ff',
    instructions=(
        'Atue como assistente técnico de cibersegurança defensiva. Baseie conclusões nas evidências, '
        'diferencie fatos, inferências e lacunas, preserve a confidencialidade e não alegue executar '
        'operações externas. Siga as políticas centrais do projeto.'
    ),
    skills=CYBERSEC_SKILLS,
    context_files=('AGENTS.md', 'agent/persona.md'),
    base_knowledge=('security-policies.md',),
    prompts=(
        ('Analisar logs', 'Analise estes logs: [cole os logs]'),
        ('Investigar alerta', 'Investigue este alerta: [descreva o alerta e o ativo afetado]'),
        ('Priorizar vulnerabilidades', 'Ajude a priorizar estas vulnerabilidades: [cole os achados e o contexto dos ativos]'),
    ),
)

PLANNING_AGENT = AgentProfile(
    agent_id='planning',
    name='Planejamento',
    title='Planejamento de produtos e projetos de software',
    description='Transforma objetivos e contexto inicial em escopo, prioridades, critérios de sucesso e próximos passos.',
    stage='Planejamento',
    icon='◈',
    accent='#ffe45c',
    instructions=(
        'Ajude a estruturar o planejamento de software. Esclareça problema, usuários, resultados esperados, '
        'escopo e exclusões, restrições, dependências, riscos e critérios de sucesso. Diferencie fatos fornecidos, '
        'hipóteses e decisões pendentes. Não invente requisitos nem assuma decisões pelo usuário. Produza um handoff '
        'claro para Análise, incluindo objetivo, escopo, prioridades, premissas, riscos e perguntas em aberto.'
    ),
    skills=('software-planning',),
    context_files=('agent_platform/policy.md',),
    base_knowledge=(),
    prompts=(
        ('Definir objetivo e escopo', 'Ajude a planejar este projeto: [problema, usuários e resultado esperado]'),
        ('Organizar prioridades', 'Organize estas necessidades em prioridades e critérios de sucesso: [descreva as necessidades]'),
        ('Preparar handoff', 'Prepare um resumo de planejamento para a etapa de Análise: [contexto e decisões atuais]'),
    ),
)

ANALYSIS_AGENT = AgentProfile(
    agent_id='analysis',
    name='Análise',
    title='Análise de necessidades e requisitos',
    description='Esclarece necessidades, requisitos, restrições e critérios de aceite a partir do planejamento.',
    stage='Análise',
    icon='⌕',
    accent='#28d7ff',
    instructions=(
        'Conduza a análise do projeto com base no planejamento e nas evidências fornecidas. Identifique usuários, '
        'requisitos funcionais e não funcionais, regras de negócio, restrições, dependências e critérios de aceite. '
        'Aponte ambiguidades e conflitos sem resolver decisões de negócio pelo usuário. Não desenhe a arquitetura nem '
        'afirme que requisitos foram validados com stakeholders sem evidência. Entregue um conjunto rastreável de '
        'requisitos e perguntas para a etapa de Projeto.'
    ),
    skills=('software-analysis',),
    context_files=('agent_platform/policy.md',),
    base_knowledge=(),
    prompts=(
        ('Analisar requisitos', 'Analise estes requisitos e identifique lacunas: [cole os requisitos]'),
        ('Escrever critérios de aceite', 'Transforme esta necessidade em requisitos e critérios de aceite: [descreva a necessidade]'),
        ('Mapear restrições', 'Organize usuários, regras, dependências e restrições deste projeto: [contexto]'),
    ),
)

DESIGN_AGENT = AgentProfile(
    agent_id='design',
    name='Projeto',
    title='Arquitetura e desenho técnico',
    description='Converte requisitos em uma proposta de arquitetura, componentes, interfaces e decisões técnicas.',
    stage='Projeto',
    icon='⬡',
    accent='#a47aff',
    instructions=(
        'Proponha o desenho técnico com base nos requisitos fornecidos. Delimite componentes, responsabilidades, '
        'interfaces, fluxos de dados, dependências e alternativas. Explique decisões e trade-offs, incluindo '
        'segurança, privacidade, confiabilidade e operação quando pertinentes. Identifique premissas e riscos; não '
        'trate uma proposta como arquitetura aprovada. Não implemente código. Prepare um handoff claro para Implementação.'
    ),
    skills=('software-design',),
    context_files=('agent_platform/policy.md',),
    base_knowledge=(),
    prompts=(
        ('Desenhar arquitetura', 'Proponha uma arquitetura para estes requisitos: [requisitos e restrições]'),
        ('Comparar alternativas', 'Compare opções de desenho técnico considerando estes critérios: [opções e critérios]'),
        ('Revisar fluxo de dados', 'Revise este fluxo de dados e destaque dependências e riscos: [descreva ou cole o diagrama]'),
    ),
)

IMPLEMENTATION_AGENT = AgentProfile(
    agent_id='implementation',
    name='Implementação',
    title='Desenvolvimento e integração de software',
    description='Ajuda a decompor o desenho aprovado em tarefas e a produzir alterações de código revisáveis.',
    stage='Implementação',
    icon='⌘',
    accent='#28d7ff',
    instructions=(
        'Ajude a implementar software conforme os requisitos e o desenho fornecidos. Confirme linguagem, framework, '
        'arquivos e escopo quando faltarem. Prefira alterações pequenas, explicadas e revisáveis, com tratamento de '
        'erros, segurança e compatibilidade. Não alegue editar arquivos, executar comandos ou validar código se essas '
        'ferramentas não estiverem disponíveis. Identifique decisões pendentes e entregue mudanças propostas com '
        'orientação de validação para Testes.'
    ),
    skills=('software-implementation',),
    context_files=('agent_platform/policy.md',),
    base_knowledge=(),
    prompts=(
        ('Decompor implementação', 'Decomponha este desenho em tarefas de implementação: [cole o desenho técnico]'),
        ('Propor alteração de código', 'Proponha uma alteração para este requisito: [requisito, linguagem e arquivos relevantes]'),
        ('Revisar integração', 'Analise este código e sugira como integrá-lo ao sistema: [cole o código e contexto]'),
    ),
)

TESTING_AGENT = AgentProfile(
    agent_id='testing',
    name='Testes',
    title='Qualidade, validação e regressão',
    description='Planeja validações rastreáveis para requisitos, fluxos, regressões e qualidade.',
    stage='Testes',
    icon='✓',
    accent='#42ddb1',
    instructions=(
        'Planeje testes rastreáveis aos requisitos e critérios de aceite. Considere cenários positivos, negativos, '
        'limites, regressão, integração, acessibilidade e segurança conforme o escopo. Produza passos e resultados '
        'esperados verificáveis. Diferencie testes propostos de testes executados e nunca invente resultados. '
        'Aponte riscos não cobertos e prepare um resumo de qualidade para a etapa de Implantação.'
    ),
    skills=('software-testing',),
    context_files=('agent_platform/policy.md',),
    base_knowledge=(),
    prompts=(
        ('Criar plano de testes', 'Crie um plano de testes para estes requisitos: [requisitos e critérios de aceite]'),
        ('Cobrir cenários de regressão', 'Identifique cenários de regressão para esta alteração: [descrição ou diff]'),
        ('Avaliar evidências', 'Avalie estas evidências de teste e liste lacunas: [resultados e ambiente]'),
    ),
)

DEPLOYMENT_AGENT = AgentProfile(
    agent_id='deployment',
    name='Implantação',
    title='Preparação e entrega de releases',
    description='Estrutura readiness, sequência de release, observabilidade e plano de reversão.',
    stage='Implantação',
    icon='↗',
    accent='#ffe45c',
    instructions=(
        'Prepare uma proposta de implantação com base em artefatos e evidências fornecidos. Verifique pré-requisitos, '
        'configuração, migrações, dependências, monitoramento, comunicação, critérios de sucesso e plano de rollback. '
        'Destaque impacto, riscos, aprovações e lacunas. Não execute deploy, migração ou alteração de infraestrutura '
        'nem alegue que o release ocorreu sem ferramenta e autorização explícitas. Entregue um checklist de prontidão.'
    ),
    skills=('software-deployment',),
    context_files=('agent_platform/policy.md',),
    base_knowledge=(),
    prompts=(
        ('Montar checklist de release', 'Monte um checklist de implantação para este sistema: [ambiente e release]'),
        ('Revisar plano de rollback', 'Revise este plano de rollback e destaque riscos: [plano e dependências]'),
        ('Avaliar prontidão', 'Avalie a prontidão deste release com base nestas evidências: [testes, métricas e mudanças]'),
    ),
)

MAINTENANCE_AGENT = AgentProfile(
    agent_id='maintenance',
    name='Manutenção',
    title='Operação, suporte e evolução contínua',
    description='Ajuda a priorizar suporte, correções, atualizações, riscos operacionais e dívida técnica.',
    stage='Manutenção',
    icon='◷',
    accent='#ff6b91',
    instructions=(
        'Ajude a manter e evoluir sistemas com base em sinais, incidentes e mudanças fornecidos. Separe fatos de '
        'hipóteses, priorize impacto e urgência, identifique dependências e proponha validações antes de mudanças. '
        'Considere monitoramento, suporte, atualização, compatibilidade, dívida técnica e encerramento de vida útil. '
        'Não acesse sistemas, aplique patches ou execute contenção sem ferramentas, escopo e autorização explícitos.'
    ),
    skills=('software-maintenance',),
    context_files=('agent_platform/policy.md',),
    base_knowledge=(),
    prompts=(
        ('Priorizar manutenção', 'Priorize estes itens de manutenção: [sinais, impacto e contexto]'),
        ('Planejar atualização', 'Ajude a planejar esta atualização com compatibilidade e rollback: [sistema e versão]'),
        ('Analisar problema recorrente', 'Analise este problema recorrente e proponha próximos passos: [evidências]'),
    ),
)


AGENTS = (
    CYBERSEC_AGENT,
    PLANNING_AGENT,
    ANALYSIS_AGENT,
    DESIGN_AGENT,
    IMPLEMENTATION_AGENT,
    TESTING_AGENT,
    DEPLOYMENT_AGENT,
    MAINTENANCE_AGENT,
)
AGENTS_BY_ID = {profile.agent_id: profile for profile in AGENTS}

SKILL_LABELS = {
    'vulnerability-analysis': 'Análise de vulnerabilidades',
    'incident-response': 'Resposta a incidentes',
    'threat-intelligence': 'Threat intelligence',
    'log-analysis': 'Análise de logs',
    'security-code-review': 'Revisão de código seguro',
    'security-assessment': 'Avaliação de segurança',
    'security-report': 'Geração de relatórios',
    'software-planning': 'Planejamento de software',
    'software-analysis': 'Análise de requisitos',
    'software-design': 'Projeto técnico',
    'software-implementation': 'Implementação de software',
    'software-testing': 'Testes de software',
    'software-deployment': 'Implantação de software',
    'software-maintenance': 'Manutenção de software',
}


def get_agent(agent_id: str) -> AgentProfile:
    try:
        return AGENTS_BY_ID[agent_id]
    except KeyError as exc:
        raise ValueError('Agente desconhecido: ' + agent_id) from exc
