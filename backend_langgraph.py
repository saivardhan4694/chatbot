from httpcore import stream
from typing import List
from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_community.chat_models import ChatOllama
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import add_messages


llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0.7,
    streaming=True
)

class ChatState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]


def chat_node(state: ChatState):
    response = llm.invoke(state['messages'])
    return {'messages': [response]}

checkpointer = InMemorySaver()
builder = StateGraph(ChatState)

builder.add_node('chat_node', chat_node)

builder.add_edge(START, 'chat_node')
builder.add_edge('chat_node', END)

chatbot = builder.compile(checkpointer=checkpointer)
