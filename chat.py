# import libraries
import operator
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from typing_extensions import  TypedDict, Annotated, List, Literal
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import BaseMessage, HumanMessage
from pydantic import BaseModel, Field
from langgraph.checkpoint.memory import MemorySaver, InMemorySaver
import operator

# define the chatbot state
class ChatbotState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]


# load model 
env = load_dotenv()
model = ChatOpenAI(model = 'gpt-5.4-mini-2026-03-17')

# deffine chat node
def chat_node(state: ChatbotState) -> ChatbotState: # type: ignore
    # create a chat prompt template
    prompt = ChatPromptTemplate.from_messages(state['messages'])
    response = (prompt | model).invoke({})
    return {'messages': [response]}

# create a state graph
graph = StateGraph(ChatbotState)
graph.add_node("chat", chat_node)

# create a memory saver
memory_saver = InMemorySaver()

# create edges
graph.add_edge(START, "chat")
graph.add_edge("chat", END)

# compile the graph
workflow = graph.compile(checkpointer= memory_saver)

