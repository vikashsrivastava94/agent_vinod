# EDA Agent - React + FastAPI Architecture

A modern, scalable data analysis assistant built with React frontend and FastAPI backend, powered by your existing Deep Agents framework.

## 🏗️ Architecture Overview

```
┌─────────────────┐    HTTP/WebSocket    ┌──────────────────┐    Python API    ┌─────────────────┐
│                 │ ◄─────────────────► │                  │ ◄──────────────► │                 │
│  React Frontend │                     │ FastAPI Backend  │                  │ Deep Agents     │
│                 │                     │                  │                  │ Framework       │
└─────────────────┘                     └──────────────────┘                  └─────────────────┘
```

### Components:

1. **React Frontend** (`/frontend`)
   - Modern TypeScript React app with Tailwind CSS
   - Real-time chat interface with proper message handling
   - File upload with drag & drop
   - Settings panel for model configuration
   - Responsive design with proper scrolling

2. **FastAPI Middleware** (`/backend`)
   - RESTful API with WebSocket support
   - Session management
   - File handling and processing
   - Integration with Deep Agents framework

3. **Deep Agents Backend** (existing framework)
   - Sub-agents with specialized tools
   - Bedrock model integration
   - Advanced reasoning and tool execution

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+ and npm
- AWS credentials configured for Bedrock

### Option 1: Automated Setup
```bash
cd /home/ec2-user/vikash/agent_vinod/react-eda-agent
python start_app.py
```

### Option 2: Manual Setup

1. **Backend Setup**:
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

2. **Frontend Setup**:
```bash
cd frontend
npm install
npm start
```

## 📱 Features

### ✅ Fixed Issues from Streamlit Version
- **No Session State Errors**: Proper state management with React
- **Perfect UI Layout**: Clean three-pane layout with vertical dividers
- **Smooth Scrolling**: All sections scroll properly
- **Responsive Design**: Works on all screen sizes
- **Real-time Updates**: Instant message updates without page refresh

### 🆕 New Features
- **Modern UI**: Professional design with Tailwind CSS
- **File Upload**: Drag & drop file upload with progress
- **Model Configuration**: Easy model switching and parameter tuning
- **Sub-agent Visibility**: See which sub-agent is handling your request
- **Tool Call Tracking**: Expandable tool call details
- **Thinking Process**: View agent reasoning (expandable)
- **Session Management**: Create, switch, and delete chat sessions
- **Markdown Support**: Rich text rendering with code highlighting
- **WebSocket Support**: Real-time communication (ready for streaming)

## 🔧 API Endpoints

### Sessions
- `POST /sessions` - Create new session
- `GET /sessions` - List all sessions
- `GET /sessions/{id}` - Get session details
- `DELETE /sessions/{id}` - Delete session

### Messages
- `POST /sessions/{id}/messages` - Send message to agent

### Files
- `POST /upload` - Upload file for analysis
- `GET /files` - List uploaded files

### System
- `GET /health` - Health check
- `GET /models` - Available Bedrock models

## 🤖 Sub-Agents

The system includes 4 specialized sub-agents:

### 📊 Data Analyst
- Statistical analysis and data exploration
- Tools: `python_repl`, `read_file`, `register_file`, `get_data_dictionary`

### 📈 Visualization Expert
- Charts, plots, and visual representations
- Tools: `python_repl`, `execute_code`, `write_file`

### 🔧 Data Engineer
- Data cleaning and preprocessing
- Tools: `python_repl`, `read_file`, `write_file`, `register_file`

### 🤖 ML Specialist
- Machine learning and model development
- Tools: `python_repl`, `execute_code`, `write_file`, `get_data_dictionary`

## 📂 Project Structure

```
react-eda-agent/
├── frontend/                 # React TypeScript app
│   ├── public/
│   ├── src/
│   │   ├── components/       # React components
│   │   │   ├── Sidebar.tsx
│   │   │   ├── ChatInterface.tsx
│   │   │   ├── MessageBubble.tsx
│   │   │   └── SettingsPanel.tsx
│   │   ├── services/         # API services
│   │   ├── types/           # TypeScript types
│   │   └── utils/           # Utility functions
│   ├── package.json
│   └── tailwind.config.js
├── backend/                  # FastAPI server
│   ├── main.py              # Main FastAPI app
│   └── requirements.txt
├── uploads/                 # File upload directory
├── start_app.py            # Automated startup script
└── README.md               # This file
```

## 🎨 UI Components

### Left Sidebar
- Session list with timestamps and message counts
- Create new session button
- Session management (delete, select)
- Responsive collapse/expand

### Main Chat Area
- Message bubbles with proper styling
- Code syntax highlighting
- Markdown rendering
- Tool call expansion
- Thinking process visibility
- File upload with drag & drop
- Auto-scrolling to latest messages

### Right Settings Panel
- Model selection and configuration
- Temperature, max tokens, top-p controls
- Sub-agent information
- System information

## 🔄 Data Flow

1. **User Input**: User types message or uploads file
2. **Frontend**: React sends request to FastAPI backend
3. **Middleware**: FastAPI processes request and calls Deep Agents
4. **Deep Agents**: Framework routes to appropriate sub-agent
5. **Sub-agent**: Executes tools and generates response
6. **Response**: Flows back through middleware to frontend
7. **UI Update**: React updates chat interface in real-time

## 🛠️ Development

### Adding New Components
```bash
cd frontend/src/components
# Create new component file
# Import and use in App.tsx
```

### Adding New API Endpoints
```python
# In backend/main.py
@app.post("/new-endpoint")
async def new_endpoint():
    return {"message": "Hello"}
```

### Customizing Sub-agents
```python
# In backend/main.py, modify EDA_SUB_AGENTS list
SubAgent(
    name="custom_agent",
    description="Custom functionality",
    prompt="You are a custom agent...",
    tools=["tool1", "tool2"]
)
```

## 🔍 Debugging

### Backend Logs
```bash
# Backend runs with --reload, check console output
# API docs available at http://localhost:8000/docs
```

### Frontend Logs
```bash
# Check browser console for React errors
# Network tab shows API requests
```

### Health Checks
```bash
curl http://localhost:8000/health
curl http://localhost:8000/models
```

## 🚀 Deployment

### Production Build
```bash
cd frontend
npm run build

# Serve build folder with FastAPI static files
```

### Docker (Optional)
```dockerfile
# Create Dockerfile for containerized deployment
FROM node:16 AS frontend-build
# ... frontend build steps

FROM python:3.9
# ... backend setup
COPY --from=frontend-build /app/build ./static
```

## 📊 Performance

- **Frontend**: React with TypeScript for type safety
- **Backend**: FastAPI with async/await for high performance
- **Real-time**: WebSocket support for streaming responses
- **Caching**: Session state maintained in memory
- **File Handling**: Efficient upload and processing

## 🔐 Security

- CORS configured for development
- File upload validation
- Session isolation
- AWS credentials handled securely

## 🎯 Next Steps

1. **Streaming Responses**: Implement WebSocket streaming for real-time agent responses
2. **Persistent Storage**: Add database for session persistence
3. **User Authentication**: Add user management and authentication
4. **Advanced Visualizations**: Integrate Plotly.js for interactive charts
5. **Export Features**: PDF/HTML report generation
6. **Collaboration**: Multi-user session sharing

## 🆚 Comparison with Streamlit Version

| Feature | Streamlit | React + FastAPI |
|---------|-----------|-----------------|
| UI Control | Limited | Full Control |
| Session State | Problematic | Robust |
| Real-time Updates | Page Refresh | Instant |
| File Upload | Basic | Advanced (Drag & Drop) |
| Customization | Limited | Unlimited |
| Performance | Slower | Faster |
| Scalability | Limited | High |
| Mobile Support | Poor | Excellent |

## 🎉 Success!

You now have a modern, scalable EDA Agent with:
- ✅ No session state errors
- ✅ Perfect UI layout with vertical dividers
- ✅ Smooth scrolling in all sections
- ✅ Professional design
- ✅ Real-time communication
- ✅ Full integration with your Deep Agents framework

The React + FastAPI architecture provides unlimited customization possibilities while maintaining the powerful backend capabilities of your existing Deep Agents framework.
