"""
Streamlit UI for Agentic Real Estate Chatbot
"""
import streamlit as st
import httpx
import asyncio
import uuid
from datetime import datetime

# Page Configuration
st.set_page_config(
    page_title="Real Estate Chatbot",
    page_icon="🏠",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom CSS for better chat appearance
st.markdown("""
<style>
    .stChatMessage {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
    }
    .user-message {
        background-color: #e3f2fd;
    }
    .assistant-message {
        background-color: #f5f5f5;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
    .stTextInput > div > div > input {
        border-radius: 20px;
    }
    div[data-testid="stSidebarContent"] {
        padding-top: 1rem;
    }
    .status-badge {
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .status-online {
        background-color: #d4edda;
        color: #155724;
    }
    .status-offline {
        background-color: #f8d7da;
        color: #721c24;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "agent_info" not in st.session_state:
    st.session_state.agent_info = None
if "api_url" not in st.session_state:
    st.session_state.api_url = "http://localhost:8000"


async def send_message_async(message: str, agent_id: str, user_name: str) -> dict:
    """Send message to the API asynchronously."""
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.post(
                f"{st.session_state.api_url}/api/v1/chat",
                json={
                    "message": message,
                    "agent_id": agent_id,
                    "session_id": st.session_state.session_id,
                    "user_name": user_name
                }
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP Error: {e.response.status_code} - {e.response.text}"}
        except httpx.RequestError as e:
            return {"error": f"Connection Error: {str(e)}"}
        except Exception as e:
            return {"error": f"Error: {str(e)}"}


async def get_agent_info_async(agent_id: str) -> dict:
    """Get agent information from the API."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(
                f"{st.session_state.api_url}/api/v1/agent/{agent_id}"
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}


async def check_api_health() -> bool:
    """Check if the API is healthy."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{st.session_state.api_url}/api/v1/health")
            return response.status_code == 200
        except:
            return False


def send_message(message: str, agent_id: str, user_name: str) -> dict:
    """Wrapper to run async function."""
    return asyncio.run(send_message_async(message, agent_id, user_name))


def get_agent_info(agent_id: str) -> dict:
    """Wrapper to run async function."""
    return asyncio.run(get_agent_info_async(agent_id))


def check_health() -> bool:
    """Wrapper to run async health check."""
    return asyncio.run(check_api_health())


# Sidebar Configuration
with st.sidebar:
    st.title("⚙️ Configuration")
    
    # API URL Configuration
    api_url = st.text_input(
        "API URL",
        value=st.session_state.api_url,
        help="The base URL of the chatbot API"
    )
    st.session_state.api_url = api_url
    
    # Check API Health
    if st.button("🔄 Check Connection"):
        with st.spinner("Checking..."):
            is_healthy = check_health()
            if is_healthy:
                st.success("✅ API Connected")
            else:
                st.error("❌ API Not Available")
    
    st.divider()
    
    # Agent Configuration
    st.subheader("👤 Agent Settings")
    agent_id = st.text_input(
        "Agent ID",
        value="test_agent",
        help="The unique identifier of the agent to chat with"
    )
    
    user_name = st.text_input(
        "Your Name",
        value="Guest",
        help="Your name for the conversation"
    )
    
    # Load Agent Info Button
    if st.button("📋 Load Agent Info"):
        with st.spinner("Loading agent info..."):
            info = get_agent_info(agent_id)
            if "error" not in info:
                st.session_state.agent_info = info
                st.success(f"Loaded: {info.get('agent_name', 'Unknown')}")
            else:
                st.error(f"Error: {info.get('error')}")
    
    # Display Agent Info
    if st.session_state.agent_info:
        info = st.session_state.agent_info
        st.markdown("---")
        st.markdown(f"**Agent:** {info.get('agent_name', 'N/A')}")
        st.markdown(f"**Company:** {info.get('company_name', 'N/A')}")
        
        # Status Badge
        status = "🟢 Online" if info.get('chatbot_enabled') else "🔴 Offline"
        st.markdown(f"**Status:** {status}")
        
        # Capabilities
        if info.get('capabilities'):
            with st.expander("📊 Capabilities"):
                caps = info['capabilities']
                for cap, enabled in caps.items():
                    icon = "✅" if enabled else "❌"
                    st.markdown(f"{icon} {cap.replace('_', ' ').title()}")
    
    st.divider()
    
    # Session Management
    st.subheader("💬 Session")
    st.caption(f"Session ID: `{st.session_state.session_id[:8]}...`")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 New Session"):
            st.session_state.session_id = str(uuid.uuid4())
            st.session_state.messages = []
            st.rerun()
    
    with col2:
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.rerun()


# Main Chat Interface
st.title("🏠 Real Estate Chatbot")
st.caption("Your AI assistant for finding the perfect room or property in Singapore")

# Display chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("metadata"):
            with st.expander("📊 Details", expanded=False):
                st.json(msg["metadata"])

# Chat Input
if prompt := st.chat_input("Type your message here..."):
    # Add user message to chat
    st.session_state.messages.append({
        "role": "user",
        "content": prompt,
        "timestamp": datetime.now().isoformat()
    })
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = send_message(prompt, agent_id, user_name)
            
            if "error" in response:
                st.error(f"Error: {response['error']}")
                assistant_message = f"⚠️ {response['error']}"
                metadata = None
            else:
                assistant_message = response.get("response", "No response received")
                metadata = response.get("metadata")
                
                # Update session ID if returned
                if response.get("session_id"):
                    st.session_state.session_id = response["session_id"]
            
            st.markdown(assistant_message)
            
            if metadata:
                with st.expander("📊 Details", expanded=False):
                    st.json(metadata)
    
    # Add assistant message to chat
    st.session_state.messages.append({
        "role": "assistant",
        "content": assistant_message,
        "metadata": metadata,
        "timestamp": datetime.now().isoformat()
    })


# Welcome message if no messages
if not st.session_state.messages:
    st.info("""
    👋 **Welcome to the Real Estate Chatbot!**
    
    I can help you with:
    - 🏠 Finding rooms and co-living spaces
    - 📅 Booking property viewings
    - ❓ Answering questions about properties
    - 🤝 Connecting you with human agents
    
    **To get started:**
    1. Enter the Agent ID in the sidebar (or use the default)
    2. Type your message below
    
    Try saying: *"I'm looking for a room near Bedok"*
    """)


# Footer
st.markdown("---")
st.caption("Powered by LangGraph + OpenAI | Built with ❤️ using Streamlit")
