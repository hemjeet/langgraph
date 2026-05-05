import streamlit as st
from langchain_core.messages import HumanMessage
import uuid
from chat import workflow 

# ==========================================
# NEW: Sidebar Controls
# ==========================================
with st.sidebar:
    st.header("⚙️ Controls")
    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.thread_id = str(uuid.uuid4()) 
        st.rerun()

st.title("🤖 Modular LangGraph Chatbot")

# 1. Initialize session memory
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

config = {'configurable': {'thread_id': st.session_state.thread_id}}

# 2. Fetch and display the chat history from LangGraph
current_state = workflow.get_state(config) # type: ignore

if current_state.values:
    for msg in current_state.values.get("messages", []):
        role = "user" if isinstance(msg, HumanMessage) else "assistant"
        st.chat_message(role).write(msg.content)

# 3. Handle new user input
if user_input := st.chat_input("Type your message here..."):
    
    # Display the user's message
    st.chat_message("user").write(user_input)
    
    # Format for LangGraph
    user_message = {'messages': [HumanMessage(content=user_input)]}
    
    # Generate the response
    with st.spinner("AI is typing..."):
        response_state = workflow.invoke(user_message, config=config) # type: ignore
        ai_response = response_state['messages'][-1].content
        
        # Display the AI's response
        st.chat_message("assistant").write(ai_response)