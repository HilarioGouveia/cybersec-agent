# Como usar o CyberSec Agent

O projeto pode ser usado de duas formas: com um harness externo compatível com `AGENTS.md` (por exemplo, Codex) ou com o harness próprio em CLI e Web. As duas opções usam as instruções, Skills e arquivos de conhecimento deste repositório.

## Requisitos do harness próprio

- Python 3.10 ou superior.
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/).
- CLI e Web usam a biblioteca padrão; a interface Streamlit instala dependências próprias.

Na raiz do repositório, sincronize o ambiente:

```bash
uv sync
```

## Harness externo: Codex e ambientes compatíveis

Abra a pasta do repositório no harness. Ele deve conseguir ler `AGENTS.md`, `skills/*/SKILL.md` e os arquivos de contexto em `agent/`. Para Claude Code, o arquivo `CLAUDE.md` aponta para as instruções centrais.

O harness externo fornece a conversa e o modelo. O runtime em `harness/` e o servidor em `web/` não precisam ser iniciados nesse modo. Ferramentas e integrações disponíveis dependem do ambiente externo e das permissões configuradas nele.

Para pesquisa na web, use a busca nativa do harness quando disponível. Caso contrário, pode ser configurada uma integração MCP compatível. Consulte o [guia local do You.com MCP](docs/youcom-mcp.md); os passos podem variar conforme o harness. O CLI e a Web próprios deste projeto não incluem pesquisa na web.

## Harness próprio: configurar o ambiente

Copie `.env.example` para `.env` e ajuste as variáveis conforme o provedor desejado. O arquivo `.env` é local e ignorado pelo Git; não coloque credenciais no `.env.example`.

PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux ou macOS:

```bash
cp .env.example .env
```

O `uv run --env-file .env` carrega essas variáveis sem exigir biblioteca dotenv no projeto. Variáveis já definidas no ambiente do processo têm precedência sobre os valores do arquivo. Consulte a [documentação do uv para arquivos de ambiente](https://docs.astral.sh/uv/configuration/files/).

## Harness próprio: CLI

```bash
uv run --env-file .env python -m harness --show-skills
uv run --env-file .env python -m harness --ask "Analise estes logs de exemplo"
uv run --env-file .env python -m harness --provider dry-run --skill incident-response --ask "Investigue o alerta"
```

O CLI seleciona até três Skills por palavras-chave ou permite seleção com `--skill`. O modo `dry-run` demonstra o roteamento e a leitura de contexto; não chama uma IA.

## Harness próprio: Web

```bash
uv run --env-file .env python -m web.server
```

Abra <http://127.0.0.1:8765>. O servidor escuta somente no loopback por padrão. A interface oferece o catálogo de Skills, chat e atividade temporária.

## Plataforma própria: Streamlit

A plataforma Streamlit oferece um catálogo de agentes, conversas isoladas por agente, perfil, Skills e contexto. O CyberSec Agent atua transversalmente; Planejamento, Análise, Projeto, Implementação, Testes, Implantação e Manutenção cobrem as etapas do SDLC. Inicie localmente com:

```bash
uv run --env-file .env streamlit run streamlit_app.py
```

Abra <http://localhost:8501>. O catálogo é extensível pelo registro em `agent_platform/registry.py`. O mesmo runtime Python do harness é reutilizado; a camada Streamlit é independente da interface Web atual.

### Deploy no Streamlit Community Cloud

O arquivo de entrada é `streamlit_app.py` e `requirements.txt` lista as dependências exportadas do lockfile do `uv`. Conecte o repositório GitHub, escolha a branch e informe esse arquivo como entrypoint. Configure `CYBERSEC_PROVIDER`, `CYBERSEC_MODEL`, `CYBERSEC_ENDPOINT` e, quando necessário, `CYBERSEC_API_KEY` nos secrets do app; não publique credenciais no `.env` nem no Git. A interface identifica automaticamente domínios `*.streamlit.app`; em hospedagem com domínio próprio, defina `CYBERSEC_RUNTIME_MODE=cloud` nos secrets para ajustar o indicador de ambiente.

O Ollama em `127.0.0.1` só funciona para execução local. Em um deploy remoto, configure um endpoint acessível pelo app hospedado. O estado de conversa é separado por sessão do navegador e não persiste após o encerramento da sessão.

## Configurar provedores LLM

O `.env.example` usa `dry-run` por padrão. Para respostas reais, altere `CYBERSEC_PROVIDER` e `CYBERSEC_MODEL` no `.env`.

### Ollama local

```dotenv
CYBERSEC_PROVIDER=ollama
CYBERSEC_MODEL=SEU_MODELO_INSTALADO
```

Inicie o serviço Ollama separadamente. O endpoint padrão do harness é `http://127.0.0.1:11434/api/chat`. Consulte a [documentação Ollama](https://docs.ollama.com/api/chat).

### Endpoint OpenAI-compatible

Para a API OpenAI padrão:

```dotenv
CYBERSEC_PROVIDER=openai-compatible
CYBERSEC_MODEL=NOME_DO_MODELO
CYBERSEC_API_KEY=SUA_CHAVE
```

Para outro provedor compatível, configure também `CYBERSEC_ENDPOINT=https://seu-servidor/v1/chat/completions`. O envio de `CYBERSEC_API_KEY` a um endpoint remoto personalizado exige que o destino seja validado e que `CYBERSEC_ALLOW_CUSTOM_ENDPOINT_KEY=1` esteja definido. O harness bloqueia redirecionamentos do provedor. As diferenças entre provedores podem exigir ajustes; consulte o [formato Chat Completions](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create).

### Groq

```dotenv
CYBERSEC_PROVIDER=groq
CYBERSEC_MODEL=ID_DO_MODELO_DISPONIVEL_NA_GROQ
CYBERSEC_API_KEY=SUA_CHAVE_GROQ
```

O harness usa `https://api.groq.com/openai/v1/chat/completions` e autentica com `CYBERSEC_API_KEY`. Consulte a [documentação da API Groq](https://console.groq.com/docs/api-reference#chat-create).

## Testes e validação local

```bash
uv run python -m unittest discover -s tests -v
uv run python -m harness --ask "Analise estes logs"
```

## Segurança e limites

- O harness próprio não executa shell, varreduras, plugins, ações em SIEM ou conectores MCP.
- O histórico é mantido apenas em memória. O harness web não oferece autenticação multiusuário e não deve ser publicado na internet.
- A API web exige origem local permitida e token CSRF temporário obtido pelo frontend.
- Solicitações enviadas a um provedor remoto incluem instruções e conteúdo do usuário. Não envie dados confidenciais sem autorização e controles de tratamento apropriados.
- O roteamento por palavras-chave pode selecionar Skills inadequadas; use seleção manual quando necessário.
- Não há trilha de auditoria segura, limite de custo ou garantia contra prompt injection. As políticas em Markdown orientam o modelo, mas não constituem uma barreira técnica suficiente para uso produtivo.

Arquivos da interface: `web/index.html`, `web/style.css`, `web/app.js` e `web/server.py`.
