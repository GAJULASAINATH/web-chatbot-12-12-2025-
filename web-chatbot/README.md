# 🏠 Agentic Real Estate Chatbot

A FastAPI-based agentic chatbot for real estate, powered by LangGraph and OpenAI GPT-4o.

## Features

- **🤖 Agentic Conversation Flow**: Powered by LangGraph for complex multi-step conversations
- **🏠 Property Search**: Intelligent property search with filters (location, budget, date, gender, nationality)
- **📅 Appointment Booking**: Full appointment scheduling flow with N8N integration
- **🤝 Human Handoff**: Seamless escalation to human agents when needed
- **📚 Knowledge Base**: Company-specific FAQ and document retrieval
- **🔄 Multi-tenant**: Support for multiple agents with different capabilities
- **💬 Session Management**: Persistent conversation sessions with history
- **🎨 Streamlit UI**: Beautiful chat interface for testing

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        FastAPI Application                       │
├─────────────────────────────────────────────────────────────────┤
│  POST /api/v1/chat          - Main chat endpoint                │
│  GET  /api/v1/agent/{id}    - Get agent information             │
│  POST /api/v1/session/new   - Create new session                │
│  POST /api/v1/session/history - Get conversation history        │
└─────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                    LangGraph Master Graph                        │
├─────────────────────────────────────────────────────────────────┤
│  Router Node ──► Intent Classification                          │
│       │                                                         │
│       ├──► Intelligent Chat (General Q&A, Knowledge Base)       │
│       ├──► Property Search Flow                                 │
│       ├──► Appointment Booking Flow                             │
│       └──► Human Handoff Flow                                   │
└─────────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- PostgreSQL database (Supabase recommended)
- OpenAI API key

### Step 1: Clone/Download the Project

Download and extract the zip file, or clone the repository.

### Step 2: Create Virtual Environment

```bash
cd web-chatbot
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root (or edit the existing one):

```env
# Database Settings
DATABASE_URL=postgresql+asyncpg://user:password@host:port/database

# OpenAI Settings
OPENAI_API_KEY=your_openai_api_key_here

# LocationIQ Settings (optional - for geocoding)
LOCATION_IQ_KEY=your_locationiq_api_key_here

# N8N Webhook URLs (optional)
N8N_GET_SLOTS_URL=https://your-n8n-instance/webhook/get_calender_events
N8N_SCHEDULE_URL=https://your-n8n-instance/webhook/schedule_appointment
N8N_HANDOFF_URL=https://your-n8n-instance/webhook/human-agent
```

### Step 5: Run the FastAPI Server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

### Step 6: Run the Streamlit UI (Optional)

In a new terminal:

```bash
# Activate venv first
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run Streamlit
streamlit run streamlit_app.py
```

The UI will be available at `http://localhost:8501`

## 📖 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 💬 Usage Examples

### Chat Endpoint

```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I am looking for a room near Bedok",
    "agent_id": "your_agent_id",
    "user_name": "John"
  }'
```

### Get Agent Info

```bash
curl "http://localhost:8000/api/v1/agent/your_agent_id"
```

## 🗄️ Database Setup

The chatbot expects the following tables in your PostgreSQL database:

1. **agent** - Agent/Real Estate Agent information
2. **coliving_property** - Co-living property listings
3. **prospect_info** - Lead/Prospect information
4. **chat_history_web** - Conversation history
5. **knowledge_base_faqs** - FAQs for each agent
6. **knowledge_base_documents** - Documents/policies for each agent
7. **property_geolocations** - Property coordinates (optional, for location-based search)

### Create Chat History Table

```sql
CREATE TABLE IF NOT EXISTS chat_history_web (
    id SERIAL PRIMARY KEY,
    session_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    agent_id VARCHAR(50) NOT NULL REFERENCES agent(agent_id) ON DELETE CASCADE,
    sender VARCHAR(20) NOT NULL,
    message TEXT NOT NULL,
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_chat_history_web_session ON chat_history_web(session_id);
CREATE INDEX idx_chat_history_web_user ON chat_history_web(user_id);
CREATE INDEX idx_chat_history_web_created ON chat_history_web(created_at);
```

## 🔧 Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Ensure your DATABASE_URL is correct
   - Check if your database is accessible from your network
   - Verify the password encoding (@ should be %40 in URL)

2. **OpenAI API Error**
   - Verify your OPENAI_API_KEY is valid
   - Check your OpenAI account has credits

3. **Agent Not Found**
   - Ensure the agent_id exists in your database
   - Check if `chatbot_enabled` is set to `true` for the agent

4. **Import Errors**
   - Make sure all dependencies are installed: `pip install -r requirements.txt`
   - Verify you're using Python 3.10+

## 📁 Project Structure

```
web-chatbot/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration settings
│   ├── api/
│   │   └── endpoints/
│   │       └── chat.py         # Chat API endpoints
│   ├── core/
│   │   ├── state.py            # LangGraph state definition
│   │   ├── agent_resolver.py   # Agent resolution logic
│   │   └── persistence.py      # State persistence
│   ├── db/
│   │   ├── session.py          # Database session management
│   │   ├── models.py           # SQLAlchemy models
│   │   └── repositories/       # Data access layer
│   ├── graphs/
│   │   ├── master_graph.py     # Main LangGraph workflow
│   │   └── nodes/              # Graph nodes (router, extractor, etc.)
│   ├── schemas/                # Pydantic models
│   ├── services/               # Business logic services
│   └── tools/                  # Tools (knowledge base, property search)
├── streamlit_app.py            # Streamlit UI
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker configuration
├── .env                        # Environment variables
└── README.md                   # This file
```

## 🐳 Docker Deployment

```bash
# Build the image
docker build -t web-chatbot .

# Run the container
docker run -p 8000:8000 --env-file .env web-chatbot
```

## 📝 License

MIT License

## 🙏 Acknowledgments

- OpenAI for GPT-4o
- LangChain/LangGraph for the agentic framework
- FastAPI for the web framework
- Streamlit for the UI framework
