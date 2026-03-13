from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated, List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph.message import add_messages

class ChatState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]


llm = ChatGoogleGenerativeAI(
    model="gemini-3-flash-preview",
    google_api_key='AIzaSyBjsPfL3v0VX0zhHT4YE_SomAT6iU-Kt7M'
)

def chat_node(state: ChatState):
    messages = state['messages']

    response = llm.invoke(messages)

    return {'messages': [response]}


graph = StateGraph(ChatState)

graph.add_node('chat_node', chat_node)

graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)

chatbot = graph.compile(debug=True)


while True:
    user_message = input('Type Here: ')
    print('User: ', user_message)

    if user_message.strip() in ['quit', 'exit', 'bye']:
        break
    
    response = chatbot.invoke({'messages': HumanMessage(content= user_message)})
    print(f'\n AI: {response['messages'][-1].content}')
        