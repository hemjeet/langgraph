import streamlit as st
import uuid
from langchain_core.messages import HumanMessage

from chat import workflow
import sqlite3

st.title("🤖 Multi-Session LangGraph Chatbot")

# ==========================================
# 1. INITIALIZE SESSION STATE
# ==========================================

if "threads" not in st.session_state:
    try:
        # Try to load existing threads from the database
        conn = sqlite3.connect("chat_history.db", check_same_thread=False)
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT thread_id FROM checkpoints")
        rows = cursor.fetchall()
        saved_threads = [row[0] for row in rows]
        if saved_threads:
            st.session_state.threads = saved_threads
            st.session_state.thread_id = saved_threads[-1]  # Set the most recent thread as active
        else:
            # if database is empty, insert new one 
            initial_id = str(uuid.uuid4())
            st.session_state.threads = [initial_id]
            st.session_state.thread_id = initial_id
    except Exception as e:
        initial_id = str(uuid.uuid4())
        st.session_state.threads = [initial_id]
        st.session_state.thread_id = initial_id

# ==========================================
# 2. SIDEBAR: CHAT HISTORY & CONTROLS
# ==========================================
with st.sidebar:
    st.title("Conversations")
    
  
    if st.button("➕ New Chat", use_container_width=True):
        new_id = str(uuid.uuid4())
        st.session_state.threads.append(new_id) # Add to our list
        st.session_state.thread_id = new_id     # Set as active
        st.rerun()

    st.divider()
    st.subheader("Recent Chats")
    

    for t_id in reversed(st.session_state.threads):
        
        chat_state = workflow.get_state({'configurable': {'thread_id': t_id}})
        
        button_label = "New Chat"
        if chat_state.values and "messages" in chat_state.values:
            for msg in chat_state.values["messages"]:
                if isinstance(msg, HumanMessage):
                    button_label = f"💬 {msg.content[:20]}..."
                    break
        

        if t_id == st.session_state.thread_id:
            button_label = "🟢 " + button_label
            
        if st.button(button_label, key=t_id, use_container_width=True):
            st.session_state.thread_id = t_id     # Set as active
            st.rerun()

# ==========================================
# 3. MAIN CHAT UI
# ==========================================
config = {'configurable': {'thread_id': st.session_state.thread_id}}

# Fetch and display the active chat history
current_state = workflow.get_state(config) # type: ignore

if current_state.values:
    for msg in current_state.values.get("messages", []):
        role = "user" if isinstance(msg, HumanMessage) else "assistant"
        st.chat_message(role).write(msg.content)

# Handle new user input
if user_input := st.chat_input("Type your message here..."):
    
    st.chat_message("user").write(user_input)
    
    with st.chat_message("assistant"):
        def stream_response():
            user_message = {'messages': [HumanMessage(content=user_input)]}
            
            for msg, metadata in workflow.stream(user_message, config=config, stream_mode="messages"): # type: ignore
                if msg.content and metadata.get("langgraph_node") == "chat": # type: ignore
                    yield msg.content # type: ignore
        
        st.write_stream(stream_response)
        
    # We force a rerun after the AI responds so the sidebar preview text updates immediately
    st.rerun()