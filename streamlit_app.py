"""Plataforma Streamlit com catálogo de agentes e conversas isoladas."""
import os
import uuid

import streamlit as st

from agent_platform.registry import AGENTS, SKILL_LABELS, get_agent


st.set_page_config(
    page_title='CyberSec Agent Hub',
    page_icon='🛡️',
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


def new_conversation(agent, provider, model, endpoint):
    conversation_id = uuid.uuid4().hex[:10]
    return {
        'id': conversation_id,
        'title': 'Nova conversa',
        'messages': [],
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
        st.info('Agente pronto. Descreva o objetivo, o contexto e as evidências que você tem.')
        return
    for message in messages:
        with st.chat_message(message['role'], avatar='🛡️' if message['role'] == 'assistant' else '👤'):
            st.markdown(message['content'])
            if message.get('skills'):
                chips = ' · '.join(SKILL_LABELS.get(skill, skill) for skill in message['skills'])
                st.caption('Skills: ' + chips)


provider, model, endpoint = provider_configuration()

with st.sidebar:
    logo_col, brand_col = st.columns([0.32, 0.68], vertical_alignment='center')
    with logo_col:
        st.image('assets/cybersec-agent-mark.svg', width=54, alt='Emblema digital CyberSec Agent')
    with brand_col:
        st.markdown('### AGENT HUB')
        st.caption('CyberSec workspace')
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
    st.caption('MODELO')
    st.write('**' + ('Simulação' if provider == 'dry-run' else provider) + '**')
    st.caption(model or 'Nenhum modelo configurado')
    if provider == 'dry-run':
        st.warning('Modo de demonstração: nenhuma IA será chamada.', icon='ℹ️')


st.markdown('<style>:root { --agent-accent: ' + agent.accent + '; }</style>', unsafe_allow_html=True)
st.markdown('<div class="agent-kicker">Plataforma multiagente · workspace</div>', unsafe_allow_html=True)
st.title(agent.name + '  ' + agent.icon)
st.markdown('<p class="agent-subtitle">' + agent.title + '</p>', unsafe_allow_html=True)

main_col, context_col = st.columns([0.72, 0.28], gap='large')
with main_col.container(height=620, border=True, key='main-panel', autoscroll=True):
    st.markdown('#### ' + conversation['title'])
    render_messages(conversation)

    if not conversation['messages']:
        st.markdown('**📝 Modelos de prompt**')
        st.caption('Use um exemplo e preencha os campos entre colchetes. O agente pode pedir contexto adicional.')
        prompt_cols = st.columns(len(agent.prompts))
        draft_key = 'draft_' + agent.agent_id + '_' + conversation['id']
        for index, (label, prompt_text) in enumerate(agent.prompts):
            with prompt_cols[index]:
                if st.button(label, key='prompt_' + agent.agent_id + '_' + str(index), use_container_width=True):
                    st.session_state[draft_key] = prompt_text
                    st.rerun()

    skill_options = ['Automática'] + [SKILL_LABELS[skill] for skill in agent.skills]
    label_to_id = {SKILL_LABELS[skill]: skill for skill in agent.skills}
    chosen_label = st.selectbox(
        'Skill para esta conversa',
        skill_options,
        key='skill_' + agent.agent_id + '_' + conversation['id'],
    )
    forced_skill = label_to_id.get(chosen_label)

    draft_key = 'draft_' + agent.agent_id + '_' + conversation['id']
    with st.form('chat_form_' + agent.agent_id + '_' + conversation['id'], clear_on_submit=True):
        prompt = st.text_area(
            'Mensagem',
            key=draft_key,
            height=110,
            placeholder='Descreva uma necessidade de segurança ou cole evidências autorizadas...',
            label_visibility='collapsed',
        )
        sent = st.form_submit_button('Enviar mensagem  ↗', type='primary', use_container_width=True)

    if sent and prompt.strip():
        conversation['messages'].append({'role': 'user', 'content': prompt.strip()})
        if conversation['title'] == 'Nova conversa':
            conversation['title'] = prompt.strip().replace('\n', ' ')[:42]
            if len(prompt.strip()) > 42:
                conversation['title'] += '…'
        try:
            with st.spinner(agent.name + ' está analisando...'):
                skills, answer = conversation['runtime'].ask(prompt.strip(), forced_skill)
            conversation['messages'].append({'role': 'assistant', 'content': answer, 'skills': skills})
        except (ValueError, RuntimeError) as exc:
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
