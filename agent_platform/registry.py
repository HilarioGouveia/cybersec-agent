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


AGENTS = (CYBERSEC_AGENT, PLANNING_AGENT)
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
}


def get_agent(agent_id: str) -> AgentProfile:
    try:
        return AGENTS_BY_ID[agent_id]
    except KeyError as exc:
        raise ValueError('Agente desconhecido: ' + agent_id) from exc
