import streamlit as st
from backend_langgraph import chatbot, llm
from langchain_core.messages import HumanMessage
from uuid import uuid4

# ************************************ Utility Functions *****************************************

def generate_thread_id():
    thread_id = uuid4()
    return thread_id


def add_thread(thread_id):
    if thread_id not in st.session_state['threads']:
        st.session_state['threads'].append(thread_id)


def reset_chat():
    thread_id = generate_thread_id()
    add_thread(thread_id)
    st.session_state['thread_id'] = thread_id
    st.session_state['message_history'] = []

def load_conversation(thread_id):
    return chatbot.get_state(config={
                'configurable': {
                    'thread_id': thread_id
                }
            }).values['messages']

# *************************************** Session state ********************************

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'threads' not in st.session_state:
    st.session_state['threads'] = []

add_thread(st.session_state['thread_id'])

# ************************************ Sidebar UI *****************************************
st.sidebar.title('Langgraph Chatbot')
if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('My Conversations')

for thread in st.session_state['threads']:
    if st.sidebar.button(str(thread)):
        st.session_state['thread_id'] = thread
        messages = load_conversation(thread)
        
        temp_messages = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role='user'
            else:
                role = 'assistant'
            temp_messages.append({'role': role, 'content': msg.content})
        
        st.session_state['message_history'] = temp_messages

# *********************************************************************************


# ************************************ Main UI *****************************************
CONFIG = {
    'configurable': {
        'thread_id': st.session_state['thread_id']
    }
}

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input('Type here')

if user_input:
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    with st.chat_message('assistant'):
        ai_message = st.write_stream(
            message_chunk.content for message_chunk, metadata in chatbot.stream(
                {'messages':[ HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode = 'messages'
            )
        )
    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})