# CyberSec Agent 🛡️

Plataforma de agentes especializados em **cibersegurança defensiva** e desenvolvimento de software. Inclui Skills modulares e um harness próprio. Inspirada na organização do [DIO Agent](https://github.com/digitalinnovationone/dio-agent), com conteúdo e políticas próprios.

## Início rápido

O projeto requer Python 3.10 ou superior e usa `uv` para gerenciar o ambiente. O harness CLI e a Web usam a biblioteca padrão; a interface Streamlit adiciona suas dependências próprias. Instale o `uv` seguindo a [documentação oficial](https://docs.astral.sh/uv/getting-started/installation/) e, na raiz do repositório, execute:

```bash
uv sync
uv run python -m harness --ask "Analise estes logs de exemplo e apresente hipóteses sem inventar eventos."
```

Para usar o projeto com um harness externo, como Codex, abra a pasta do repositório nesse ambiente. Para iniciar CLI, Web ou a plataforma Streamlit, copie `.env.example` para `.env` e siga o guia unificado [`HARNESS.md`](HARNESS.md).

1. Abra a pasta `cybersec-agent` no harness compatível com `AGENTS.md`.
2. Verifique se o harness lê `AGENTS.md` e consegue acessar `skills/*/SKILL.md` (a compatibilidade varia conforme o ambiente).
3. Para Claude Code, use o `CLAUDE.md` incluído, que aponta para o arquivo central.
4. Configure integrações e permissões separadamente se desejar consultas a SIEM, EDR ou outras fontes. Nenhuma integração vem conectada por padrão.

## Estrutura

- `AGENTS.md`: instruções centrais, roteamento e limites.
- `CLAUDE.md`: ponte para ambientes que usam esse arquivo.
- `agent/persona.md`: perfil e estilo.
- `agent/knowledge/`: referências e políticas de uso.
- `agent/prompts/report-template.md`: modelo de relatório.
- `skills/<nome>/SKILL.md`: sete habilidades com metadados e fluxos.
- `docs/architecture.md`: desenho e manutenção.
- [`docs/glossary.md`](docs/glossary.md): glossário de termos e siglas usados no projeto.
- [`docs/youcom-mcp.md`](docs/youcom-mcp.md): referência para conectar a busca do You.com via MCP.
- `docs/test-cases.md`: casos para validação manual.
- `agent_platform/registry.py`: catálogo de perfis e capacidades dos agentes.
- `streamlit_app.py`: plataforma Streamlit com conversas isoladas por agente.
- `skills/software-planning/SKILL.md`: capacidade própria do agente Planejamento no fluxo SDLC.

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
| `software-planning` | Objetivo, escopo, prioridades e critérios de sucesso de projetos de software |
| `software-analysis` | Requisitos, restrições e critérios de aceite |
| `software-design` | Arquitetura, interfaces e decisões técnicas |
| `software-implementation` | Tarefas e alterações de código revisáveis |
| `software-testing` | Testes, qualidade e regressão |
| `software-deployment` | Release, prontidão e plano de reversão |
| `software-maintenance` | Suporte, correções e evolução contínua |

## Uso seguro

O agente não está conectado a ferramentas reais. Para qualquer operação externa, requeira consentimento, escopo e permissões adequadas. Evite compartilhar dados pessoais, credenciais ou evidências sigilosas. Relatórios assistidos por IA exigem validação humana.

## Referências

- [NIST CSF 2.0 (guia em português)](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.1299.por.pdf)
- [MITRE ATT&CK](https://attack.mitre.org/)
- [OWASP Top 10:2025 (pt-BR)](https://top10.owasp.org/2025/pt-BR/)
- [CVE](https://www.cve.org/) e [NVD](https://nvd.nist.gov/)

Conteúdo de referência resumido. Consulte as fontes originais para atualizações e detalhes de licenciamento.

## Formas de uso

O projeto pode ser usado em um harness externo compatível com `AGENTS.md` ou pelas interfaces próprias de CLI, Web e Streamlit. O guia [`HARNESS.md`](HARNESS.md) cobre configuração e comandos para cada opção.

### Pesquisa na web

Em um harness externo, use a busca nativa quando disponível. Se ele não oferecer busca, é possível configurar uma integração MCP compatível; consulte o [guia local do You.com MCP](docs/youcom-mcp.md) e confira a compatibilidade com o seu harness. O CLI e a Web deste projeto não incluem busca na web.
