# CyberSec Agent 🛡️

Agente declarativo de **cibersegurança defensiva** com sete Skills especializadas. Inspirado na organização do [DIO Agent](https://github.com/digitalinnovationone/dio-agent), mas com conteúdo e políticas próprios.

## Início rápido

1. Extraia o repositório e abra a pasta `cybersec-agent` no harness compatível com `AGENTS.md`.
2. Verifique se o harness lê `AGENTS.md` e consegue acessar `skills/*/SKILL.md` (a compatibilidade varia conforme o ambiente).
3. Para Claude Code, use o `CLAUDE.md` incluído, que aponta para o arquivo central.
4. Teste: **"Analise estes logs de exemplo e apresente hipóteses sem inventar eventos."**
5. Configure integrações e permissões separadamente se desejar consultas a SIEM, EDR ou outras fontes. Nenhuma integração vem conectada por padrão.

## Estrutura

- `AGENTS.md`: instruções centrais, roteamento e limites.
- `CLAUDE.md`: ponte para ambientes que usam esse arquivo.
- `agent/persona.md`: perfil e estilo.
- `agent/knowledge/`: referências e políticas de uso.
- `agent/prompts/report-template.md`: modelo de relatório.
- `skills/<nome>/SKILL.md`: sete habilidades com metadados e fluxos.
- `docs/architecture.md`: desenho e manutenção.
- `docs/test-cases.md`: casos para validação manual.

## Skills

| Skill | Função |
| --- | --- |
| `vulnerability-analysis` | Triagem e priorização de achados de vulnerabilidades |
| `incident-response` | Análise e planejamento de resposta a incidentes |
| `threat-intelligence` | Contextualização defensiva de IOCs |
| `log-analysis` | Correlação e investigação de eventos |
| `security-code-review` | Revisão de código orientada a segurança |
| `security-assessment` | Avaliação de controles e lacunas |
| `security-report` | Relatórios executivos e técnicos |

## Uso seguro

O agente não está conectado a ferramentas reais. Para qualquer operação externa, requeira consentimento, escopo e permissões adequadas. Evite compartilhar dados pessoais, credenciais ou evidências sigilosas. Relatórios assistidos por IA exigem validação humana.

## Referências

- [NIST CSF 2.0 (guia em português)](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.1299.por.pdf)
- [MITRE ATT&CK](https://attack.mitre.org/)
- [OWASP Top 10:2025 (pt-BR)](https://top10.owasp.org/2025/pt-BR/)
- [CVE](https://www.cve.org/) e [NVD](https://nvd.nist.gov/)

Conteúdo de referência resumido. Consulte as fontes originais para atualizações e detalhes de licenciamento.
