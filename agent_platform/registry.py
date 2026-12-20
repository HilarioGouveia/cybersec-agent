"""Catálogo de perfis disponíveis na plataforma."""
from dataclasses import dataclass

from harness.engine import SKILLS, Session


@dataclass(frozen=True)
class AgentProfile:
    agent_id: str
    name: str
    title: str
    description: str
    icon: str
    accent: str
    instructions: str
    skills: tuple[str, ...]
    prompts: tuple[tuple[str, str], ...]

    def create_session(self, provider='dry-run', model='', endpoint=None):
        return Session(
            provider=provider,
            model=model,
            endpoint=endpoint,
            agent_name=self.name,
            agent_instructions=self.instructions,
            allowed_skills=self.skills,
        )


CYBERSEC_AGENT = AgentProfile(
    agent_id='cybersec',
    name='CyberSec Agent',
    title='Análise defensiva de cibersegurança',
    description='Ajuda a investigar, priorizar e comunicar riscos de segurança com base nas evidências fornecidas.',
    icon='🛡️',
    accent='#28d7ff',
    instructions=(
        'Atue como assistente técnico de cibersegurança defensiva. Baseie conclusões nas evidências, '
        'diferencie fatos, inferências e lacunas, preserve a confidencialidade e não alegue executar '
        'operações externas. Siga as políticas centrais do projeto.'
    ),
    skills=tuple(SKILLS),
    prompts=(
        ('Analisar logs', 'Analise estes logs: [cole os logs]'),
        ('Investigar alerta', 'Investigue este alerta: [descreva o alerta e o ativo afetado]'),
        ('Priorizar vulnerabilidades', 'Ajude a priorizar estas vulnerabilidades: [cole os achados e o contexto dos ativos]'),
    ),
)


AGENTS = (CYBERSEC_AGENT,)
AGENTS_BY_ID = {profile.agent_id: profile for profile in AGENTS}

SKILL_LABELS = {
    'vulnerability-analysis': 'Análise de vulnerabilidades',
    'incident-response': 'Resposta a incidentes',
    'threat-intelligence': 'Threat intelligence',
    'log-analysis': 'Análise de logs',
    'security-code-review': 'Revisão de código seguro',
    'security-assessment': 'Avaliação de segurança',
    'security-report': 'Geração de relatórios',
}


def get_agent(agent_id: str) -> AgentProfile:
    try:
        return AGENTS_BY_ID[agent_id]
    except KeyError as exc:
        raise ValueError('Agente desconhecido: ' + agent_id) from exc
