"""Plataforma Streamlit com catálogo de agentes e conversas isoladas."""
import os
import socket
import ssl
import uuid
from urllib.parse import urlparse

import streamlit as st

from agent_platform.registry import AGENTS, SKILL_LABELS, get_agent


st.set_page_config(
    page_title='Agent Hub',
    page_icon='assets/cybersec-agent-mark.svg',
    layout='wide',
    initial_sidebar_state='expanded',
)

st.markdown(
    '''
    <style>
    :root {
      --navy: #061122;
      --surface: #0d1b31;
      --cyan: #28d7ff;
      --violet: #a47aff;
      --yellow: #ffe45c;
      --rose: #ff6b91;
      --green: #42ddb1;
    }
    .stApp { background: radial-gradient(ellipse at 75% 0%, #102746 0%, var(--navy) 52%); }
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #08172c, #071326); border-right: 1px solid #1a3651; }
    .block-container { max-width: 1500px; padding-top: 1.5rem; }
    [data-testid="stChatMessage"] { border: 1px solid #203c59; border-radius: 14px; background: #0d1b31bb; }
    div[data-testid="stForm"] { border: 1px solid #1e3a56; background: #0b192dcc; border-radius: 14px; padding: 14px; }
    .agent-kicker { color: var(--agent-accent, var(--cyan)); font-size: .72rem; letter-spacing: .14em; text-transform: uppercase; font-weight: 700; }
    .agent-subtitle { color: #91a9c3; margin-top: -.5rem; }
    .available-banner { display: flex; align-items: center; gap: .55rem; color: #b5cbe0; font-size: .82rem; margin: .25rem 0 1.1rem; }
    .runtime-dot { display: inline-block; width: .48rem; height: .48rem; border-radius: 50%; background: var(--green); box-shadow: 0 0 10px #42ddb188; }
    .runtime-card { border: 1px solid #20504d; border-radius: 11px; background: #0a2330; padding: 11px 12px; margin: .6rem 0 1rem; }
    .runtime-card strong, .runtime-card small { display: block; }
    .runtime-card strong { color: #d2f7ec; font-size: .84rem; }
    .runtime-card small { color: #87a8b6; margin-top: .2rem; font-size: .72rem; }
    .workflow-wrap { border: 1px solid #203b58; border-radius: 12px; padding: 11px; margin: .4rem 0 .8rem; background: #0a182b; }
    .workflow-heading { display: flex; justify-content: space-between; gap: .5rem; margin-bottom: .55rem; }
    .workflow-heading strong { color: #a8bfd5; font-size: .68rem; letter-spacing: .1em; text-transform: uppercase; }
    .workflow-heading small { color: #8aa4be; font-size: .68rem; }
    .workflow-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .45rem; }
    .workflow-step { min-width: 0; border: 1px solid #203650; border-radius: 9px; padding: .5rem .55rem; background: #0c1b30; color: #7890aa; }
    .workflow-step b { display: inline; font-size: .76rem; line-height: 1.25; }
    .workflow-step small { display: block; margin-top: .2rem; color: #7087a0; font-size: .62rem; line-height: 1.25; }
    .workflow-step .step-heading { display: flex; align-items: baseline; gap: .4rem; min-width: 0; }
    .workflow-step .step-no { flex: 0 0 auto; font-size: .57rem; letter-spacing: .08em; }
    .workflow-step.active { border-color: var(--cyan); color: #e2f9ff; background: linear-gradient(130deg, #103a50, #10243b); box-shadow: 0 0 14px #28d7ff18; }
    .workflow-step.active small { color: #a7dbe9; }
    .workflow-step.complete { border-color: #247b67; color: #b9f6e5; }
    .workflow-step.complete small { color: #83b9ab; }
    .workflow-step.failed { border-color: var(--rose); color: #ffe0e9; background: #351c2b; }
    .workflow-step.failed small { color: #e5a9b9; }
    [data-testid="stChatInput"] textarea {
      height: 3.5rem !important;
      min-height: 3.5rem !important;
      max-height: 3.5rem !important;
      overflow-y: auto !important;
      resize: none !important;
    }
    .semantic-card { border: 1px solid #263e5b; border-radius: 13px; padding: 14px; background: linear-gradient(140deg, #10233b, #0b192f); margin: .55rem 0; }
    .semantic-card strong { display: block; margin-bottom: .3rem; }
    .semantic-card small { color: #9ab0c8; }
    .skill-violet { border-left: 3px solid var(--violet); }
    .knowledge-yellow { border-left: 3px solid var(--yellow); }
    .guardrail-rose { border-left: 3px solid var(--rose); }
    .output-green { border-left: 3px solid var(--green); }
    [data-testid="stMetric"] { border: 1px solid #203c59; border-radius: 12px; padding: 12px; background: #0d1b31; }
    @media (max-width: 760px) {
      .st-key-main-panel, .st-key-context-panel { height: auto !important; max-height: none !important; overflow: visible !important; }
      .st-key-conversation-scroll { height: auto !important; max-height: none !important; overflow: visible !important; }
      .workflow-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    </style>
    ''',
    unsafe_allow_html=True,
)


def setting(name, default=''):
    value = os.getenv(name)
    if value:
        return value
    try:
        value = st.secrets.get(name, default)
    except Exception:
        value = default
    return str(value or default)


def provider_configuration():
    provider = setting('CYBERSEC_PROVIDER', 'dry-run')
    model = setting('CYBERSEC_MODEL', '')
    endpoint = setting('CYBERSEC_ENDPOINT', '') or None
    api_key = setting('CYBERSEC_API_KEY', '')
    allow_custom_key = setting('CYBERSEC_ALLOW_CUSTOM_ENDPOINT_KEY', '0')
    if api_key:
        os.environ['CYBERSEC_API_KEY'] = api_key
    if allow_custom_key:
        os.environ['CYBERSEC_ALLOW_CUSTOM_ENDPOINT_KEY'] = allow_custom_key
    return provider, model, endpoint


def runtime_environment():
    configured = setting('CYBERSEC_RUNTIME_MODE', '').strip().lower()
    if configured in ('local', 'cloud'):
        return configured
    try:
        hostname = urlparse(st.context.url).hostname or ''
    except Exception:
        hostname = ''
    return 'cloud' if hostname == 'streamlit.app' or hostname.endswith('.streamlit.app') else 'local'


@st.cache_data(ttl=30, show_spinner=False)
def provider_status(provider, endpoint):
    """Verifica alcance TCP/TLS do provedor sem enviar prompt ou credenciais."""
    if provider == 'dry-run':
        return 'simulated', 'Simulação ativa · API não utilizada'
    if provider not in ('ollama', 'openai-compatible', 'groq'):
        return 'unknown', 'Provedor não reconhecido'
    url = endpoint or ('http://127.0.0.1:11434/api/chat' if provider == 'ollama'
                       else 'https://api.groq.com/openai/v1/chat/completions' if provider == 'groq'
                       else 'https://api.openai.com/v1/chat/completions')
    parsed = urlparse(url)
    if parsed.scheme not in ('http', 'https') or not parsed.hostname:
        return 'offline', 'Endpoint inválido'
    port = parsed.port or (443 if parsed.scheme == 'https' else 80)
    try:
        with socket.create_connection((parsed.hostname, port), timeout=1.5) as connection:
            if parsed.scheme == 'https':
                context = ssl.create_default_context()
                with context.wrap_socket(connection, server_hostname=parsed.hostname):
                    pass
        return 'online', 'Servidor acessível · sem chamada de geração'
    except (OSError, ssl.SSLError, ValueError):
        return 'offline', 'Servidor indisponível ou inacessível'


def new_conversation(agent, provider, model, endpoint):
    conversation_id = uuid.uuid4().hex[:10]
    return {
        'id': conversation_id,
        'title': 'Nova conversa',
        'messages': [],
        'workflow_state': 'idle',
        'runtime': agent.create_session(provider, model, endpoint),
    }


def agent_conversations(agent, provider, model, endpoint):
    sessions = st.session_state.setdefault('agent_conversations', {})
    conversations = sessions.setdefault(agent.agent_id, {})
    if not conversations:
        conversation = new_conversation(agent, provider, model, endpoint)
        conversations[conversation['id']] = conversation
        st.session_state['active_conversation_' + agent.agent_id] = conversation['id']
    return conversations


def render_messages(conversation):
    messages = conversation['messages']
    if not messages:
        return
    for message in messages:
        with st.chat_message(message['role'], avatar='🛡️' if message['role'] == 'assistant' else '👤'):
            st.markdown(message['content'])
            if message.get('skills'):
                chips = ' · '.join(SKILL_LABELS.get(skill, skill) for skill in message['skills'])
                st.caption('Skills: ' + chips)


def render_workflow(target, state):
    steps = (
        ('input', 'Entrada', 'Solicitação recebida'),
        ('orchestration', 'Orquestração', 'Agente e Skill definidos'),
        ('execution', 'Execução', 'Modelo processando'),
        ('result', 'Resultado', 'Resposta pronta'),
    )
    if state == 'idle':
        current_index = -1
        note = 'Aguardando uma solicitação'
        failed_index = -1
    elif state.startswith('error:'):
        failed_key = state.split(':', 1)[1]
        failed_index = next((i for i, item in enumerate(steps) if item[0] == failed_key), 0)
        current_index = failed_index
        note = 'Falha durante ' + steps[failed_index][1].lower()
    else:
        failed_index = -1
        current_index = next((i for i, item in enumerate(steps) if item[0] == state), 0)
        note = 'Fluxo concluído' if state == 'result' else 'Em andamento · ' + steps[current_index][1]

    parts = []
    for index, (key, label, detail) in enumerate(steps):
        if index == failed_index and state.startswith('error:'):
            css_state, step_detail = 'failed', 'Falha nesta etapa'
        elif state == 'result' or index < current_index:
            css_state, step_detail = 'complete', 'Concluído'
        elif index == current_index:
            css_state, step_detail = 'active', detail
        else:
            css_state, step_detail = '', detail
        parts.append(
            '<div class="workflow-step ' + css_state + '"><div class="step-heading"><span class="step-no">0' +
            str(index + 1) + '</span><b>' + label + '</b></div><small>' + step_detail + '</small></div>'
        )
    target.markdown(
        '<div class="workflow-wrap"><div class="workflow-heading"><strong>Fluxo operacional</strong><small>' +
        note + '</small></div><div class="workflow-grid">' + ''.join(parts) + '</div></div>',
        unsafe_allow_html=True,
    )


provider, model, endpoint = provider_configuration()
runtime_mode = runtime_environment()
runtime_label = 'Ambiente: Local' if runtime_mode == 'local' else 'Ambiente: Cloud'
runtime_detail = 'App em execução localmente' if runtime_mode == 'local' else 'App hospedado no Streamlit Community Cloud'

with st.sidebar:
    logo_col, brand_col = st.columns([0.32, 0.68], vertical_alignment='center')
    with logo_col:
        st.image('assets/cybersec-agent-mark.svg', width=54, alt='Emblema digital CyberSec Agent')
    with brand_col:
        st.markdown('### AGENT HUB')
        st.caption('Plataforma multiagente')
    st.divider()

    st.markdown('### Agentes')
    selected_agent_id = st.selectbox(
        'Selecionar agente',
        options=[profile.agent_id for profile in AGENTS],
        format_func=lambda agent_id: get_agent(agent_id).name,
        label_visibility='collapsed',
        key='agent_selector',
    )
    agent = get_agent(selected_agent_id)
    conversations = agent_conversations(agent, provider, model, endpoint)

    if st.button('＋ Nova conversa', use_container_width=True, type='primary'):
        conversation = new_conversation(agent, provider, model, endpoint)
        conversations[conversation['id']] = conversation
        st.session_state['active_conversation_' + agent.agent_id] = conversation['id']
        st.session_state['conversation_list_' + agent.agent_id] = conversation['id']
        st.rerun()

    conversation_ids = list(conversations)
    active_key = 'active_conversation_' + agent.agent_id
    active_id = st.session_state.get(active_key, conversation_ids[-1])
    if active_id not in conversations:
        active_id = conversation_ids[-1]
    st.markdown('### Conversas')
    selected_conversation_id = st.radio(
        'Conversas deste agente',
        options=conversation_ids,
        index=conversation_ids.index(active_id),
        format_func=lambda item: conversations[item]['title'],
        label_visibility='collapsed',
        key='conversation_list_' + agent.agent_id,
    )
    st.session_state[active_key] = selected_conversation_id
    conversation = conversations[selected_conversation_id]

    st.divider()
    st.markdown('### Ambiente / Modelo')
    st.markdown(
        '<div class="runtime-card"><strong><span class="runtime-dot"></span> ' + runtime_label +
        '</strong><small>' + runtime_detail + '</small></div>',
        unsafe_allow_html=True,
    )
    api_state, api_detail = provider_status(provider, endpoint)
    status_colors = {'online': '#42ddb1', 'simulated': '#ffe45c', 'offline': '#ff6b91', 'unknown': '#8aa4be'}
    api_color = status_colors[api_state]
    api_label = {'online': 'API acessível', 'simulated': 'API em simulação',
                 'offline': 'API indisponível', 'unknown': 'Estado desconhecido'}[api_state]
    st.markdown(
        '<div class="runtime-card" style="border-color:' + api_color + '55"><strong><span '
        'class="runtime-dot" style="background:' + api_color + ';box-shadow:0 0 10px ' + api_color +
        '88"></span> ' + api_label + '</strong><small>' + api_detail + '</small></div>',
        unsafe_allow_html=True,
    )
    st.write('**' + ('Simulação' if provider == 'dry-run' else provider) + '**')
    st.caption(model or 'Nenhum modelo configurado')
    if provider == 'dry-run':
        st.warning('Modo de demonstração: nenhuma IA será chamada.', icon='ℹ️')


st.markdown('<style>:root { --agent-accent: ' + agent.accent + '; }</style>', unsafe_allow_html=True)
st.title(agent.title)

main_col, context_col = st.columns([0.72, 0.28], gap='large')
with main_col.container(height=620, border=True, key='main-panel', autoscroll=True):
    title_col, skill_col = st.columns([0.58, 0.42], vertical_alignment='center')
    with title_col:
        st.markdown('#### ' + conversation['title'])
    skill_options = ['Automática'] + [SKILL_LABELS[skill] for skill in agent.skills]
    label_to_id = {SKILL_LABELS[skill]: skill for skill in agent.skills}
    with skill_col:
        skill_label_col, skill_select_col = st.columns([0.22, 0.78], vertical_alignment='center')
        with skill_label_col:
            st.markdown('**Skill**')
        with skill_select_col:
            chosen_label = st.selectbox(
                'Skill',
                skill_options,
                key='skill_' + agent.agent_id + '_' + conversation['id'],
                label_visibility='collapsed',
            )
    forced_skill = label_to_id.get(chosen_label)

    workflow_slot = st.empty()
    render_workflow(workflow_slot, conversation.get('workflow_state', 'idle'))

    with st.container(height=315, border=False, key='conversation-scroll', autoscroll=True):
        render_messages(conversation)
        prompt_cols = st.columns(len(agent.prompts))
        draft_key = 'draft_' + agent.agent_id + '_' + conversation['id']
        for index, (label, prompt_text) in enumerate(agent.prompts):
            with prompt_cols[index]:
                if st.button(label, key='prompt_' + agent.agent_id + '_' + str(index), use_container_width=True):
                    st.session_state[draft_key] = prompt_text
                    st.rerun()

    draft_key = 'draft_' + agent.agent_id + '_' + conversation['id']
    prompt = st.chat_input(
        'Agente pronto. Descreva o objetivo, o contexto e as evidências que você tem. Cole apenas evidências autorizadas...',
        key=draft_key,
        max_chars=20000,
        submit_mode='disable',
        height=88,
    )

    if prompt and prompt.strip():
        conversation['messages'].append({'role': 'user', 'content': prompt.strip()})
        conversation['workflow_state'] = 'input'
        render_workflow(workflow_slot, 'input')
        if conversation['title'] == 'Nova conversa':
            conversation['title'] = prompt.strip().replace('\n', ' ')[:42]
            if len(prompt.strip()) > 42:
                conversation['title'] += '…'
        try:
            def update_workflow(stage):
                conversation['workflow_state'] = stage
                render_workflow(workflow_slot, stage)

            with st.spinner(agent.name + ' está analisando...'):
                skills, answer = conversation['runtime'].ask(
                    prompt.strip(), forced_skill, on_stage=update_workflow
                )
            conversation['messages'].append({'role': 'assistant', 'content': answer, 'skills': skills})
        except (ValueError, RuntimeError) as exc:
            conversation['workflow_state'] = 'error:' + conversation.get('workflow_state', 'input')
            render_workflow(workflow_slot, conversation['workflow_state'])
            conversation['messages'].append({'role': 'assistant', 'content': 'Não foi possível concluir: ' + str(exc)})
        st.rerun()

with context_col.container(height=620, border=True, key='context-panel'):
    st.markdown('### Perfil do agente')
    st.markdown('<div class="semantic-card"><strong>' + agent.name + '</strong><small>' + agent.description + '</small></div>', unsafe_allow_html=True)
    stage_text = 'Agente transversal' if agent.stage is None else 'Etapa SDLC · ' + agent.stage
    st.markdown('<div class="semantic-card"><strong>◷ ' + stage_text + '</strong><small>Perfil e sessões próprios</small></div>', unsafe_allow_html=True)

    st.markdown('<div class="semantic-card skill-violet"><strong>◇ Capacidades</strong><small>' + str(len(agent.skills)) + ' Skills disponíveis para este agente</small></div>', unsafe_allow_html=True)
    with st.expander('Ver Skills'):
        for skill in agent.skills:
            st.markdown('• ' + SKILL_LABELS[skill])

    st.markdown('<div class="semantic-card knowledge-yellow"><strong>▤ Contexto do agente</strong><small>Instruções e referências selecionadas conforme o perfil e a capacidade</small></div>', unsafe_allow_html=True)
    st.markdown('<div class="semantic-card guardrail-rose"><strong>♧ Salvaguardas</strong><small>Uso defensivo, evidências rastreáveis e controle humano</small></div>', unsafe_allow_html=True)
    st.markdown('<div class="semantic-card output-green"><strong>▣ Sessão isolada</strong><small>Histórico mantido nesta sessão do navegador e neste agente</small></div>', unsafe_allow_html=True)
