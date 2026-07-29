# AI Core Service - RMIT Career Chatbot

A sophisticated AI-powered career guidance service built with LangGraph, FastAPI, and modern LLM technologies. This service provides intelligent career advice, course recommendations, CV analysis, and career consulting through an advanced workflow orchestration system.

## 🚀 Features

### **Core Capabilities**

- **Intelligent Intent Classification** - Automatically categorizes user queries
- **Multi-Service Routing** - Routes requests to specialized career services
- **Real-time Streaming** - Server-Sent Events (SSE) for live responses
- **Advanced Workflow Orchestration** - LangGraph-powered decision trees
- **Usage Analytics** - Comprehensive metadata tracking and analytics

### **Career Services**

- **FAQ System** - General career guidance and common questions
- **CV/Resume Review** - Analysis and improvement suggestions
- **Course-to-Career Mapping** - Educational path recommendations
- **Career Consulting** - Structured career advising and support

### **Intent Classification**

- **Career Related** - Job hunting, skills, courses, CV, interviews
- **Chitchat** - Casual conversation handling
- **Off Topic** - Out-of-scope query management
- **Urgent** - Critical issues requiring human escalation
- **Aggressive** - Inappropriate content handling

## 🏗️ Architecture

### **Technology Stack**

- **FastAPI** - High-performance web framework
- **LangGraph** - Advanced workflow orchestration
- **LangChain** - LLM integration and management
- **Chroma/PostgreSQL** - Vector storage and persistence
- **Ollama/OpenAI/Azure** - Multi-provider LLM support

### **Service Architecture**

```
User Request → Intent Classification → Service Routing → Response Generation
     ↓              ↓                    ↓              ↓
  FastAPI    LangGraph Nodes    Specialized Services   Streaming Response
```

### **Workflow Nodes**

1. **Intent Classification** - Determines user intent
2. **Service Classification** - Routes to appropriate career service
3. **Service Execution** - Runs specialized career logic
4. **Result Merging** - Combines multiple service outputs
5. **Response Generation** - Creates final user response

## 📁 Project Structure

```
ai-core/
├── app/
│   ├── api/
│   │   ├── routes/
│   │   │   └── query.py          # API endpoints
│   │   ├── security.py           # API key authentication
│   │   └── main.py               # API router
│   ├── core/
│   │   └── config.py             # Configuration management
│   ├── workflow/
│   │   ├── constants.py          # Service definitions
│   │   ├── graph.py              # LangGraph workflow
│   │   ├── nodes/                # Workflow node implementations
│   │   ├── prompts/              # LLM prompt templates
│   │   ├── retrievers/           # Vector search implementations
│   │   ├── states/               # State management
│   │   └── utils.py              # Utility functions
│   ├── main.py                   # FastAPI application
│   └── schemas.py                # Data models
├── data/                         # Vector database storage
├── tests/                        # Test suite
└── pyproject.toml               # Dependencies and configuration
```

## 🚀 Quick Start

### **Prerequisites**

- Python 3.13+
- Ollama (for local LLM) or OpenAI/Azure API keys
- PostgreSQL (optional, for production)

### **Installation**

1. **Clone and navigate to the project**

   ```bash
   cd ai-core
   ```

2. **Install dependencies**

   ```bash
   uv sync
   ```

3. **Set up environment variables**

   ```bash
   # Create .env file in parent directory
   ENVIRONMENT=local
   LLM_MODEL=gpt-oss:20b  # or your preferred model
   LLM_API_KEY=your-api-key  # if using OpenAI/Azure
   ```

4. **Start the service**
   ```bash
   uv run python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
   ```

### **Verify Installation**

- **Health Check**: `GET http://localhost:8001/api/v1/query/health`
- **API Docs**: `http://localhost:8001/docs`

## 🔌 API Endpoints

### **Core Endpoints**

#### **Health Check**

```http
GET /api/v1/query/health
```

Returns service health status.

#### **Process Query (Synchronous)**

```http
POST /api/v1/query/invoke
Authorization: x-api-key: YOUR_API_KEY
Content-Type: application/json

{
  "content": "What courses should I take for AI engineering?",
  "user_id": "user_123",
  "session_id": "session_456",
  "context": "I have a background in mathematics"
}
```

#### **Stream Chat Response**

```http
POST /api/v1/query/stream
Authorization: x-api-key: YOUR_API_KEY
Content-Type: application/json

{
  "content": "Help me improve my resume",
  "user_id": "user_123",
  "session_id": "session_456"
}
```

#### **Test Streaming**

```http
GET /api/v1/query/test-stream
```

No authentication required - tests streaming functionality.

### **Response Format**

#### **Streaming Response (SSE)**

```
data: {"type": "delta", "content": "Hello! I'm here to help with career advice."}

data: {"type": "delta", "content": " I can assist you with resume reviews..."}

data: {"type": "end", "content": {"message_id": "...", "intent": "career_related", ...}}
```

#### **Synchronous Response**

```json
{
  "message_id": "msg_123",
  "session_id": "session_456",
  "user_id": "user_123",
  "content": "Based on your background...",
  "intent": "career_related",
  "services": ["course_to_career"],
  "usage_metadata": { "tokens": 150, "cost": 0.003 }
}
```

## 🔐 Authentication

The service uses API key authentication via the `x-api-key` header:

```bash
curl -H "x-api-key: YOUR_API_KEY" \
     -X POST "http://localhost:8001/api/v1/query/stream" \
     -H "Content-Type: application/json" \
     -d '{"content": "Hello", "user_id": "user_123"}'
```

## 🧠 Workflow Logic

### **Intent Classification**

The system automatically classifies user queries into:

- **Career Related** → Routes to specialized services
- **Chitchat** → Generates friendly responses
- **Off Topic** → Provides helpful redirection
- **Urgent/Aggressive** → Escalates to human support

### **Service Routing**

Based on intent and content, routes to:

- **FAQ** - General career guidance
- **CV Review** - Resume analysis and improvement
- **Course to Career** - Educational path mapping
- **Career Consultant** - Structured career advising

### **Response Generation**

- **Multi-service integration** - Combines results from multiple sources
- **Context-aware responses** - Maintains conversation context
- **Usage tracking** - Comprehensive metadata collection
- **Streaming delivery** - Real-time response generation

## 🛠️ Configuration

### **Environment Variables**

```env
# Service Configuration
ENVIRONMENT=local                    # local, staging, production
PROJECT_NAME="RMIT Career Chatbot"

# LLM Configuration
LLM_MODEL=gpt-oss:20b              # Model to use
LLM_API_KEY=your-api-key           # API key for cloud providers
LLM_EMBEDDING_MODEL=llama3         # Embedding model
LLM_MAX_COMPLETION_TOKENS=1000     # Max response length

# Database Configuration
POSTGRES_SERVER=localhost
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your-password
POSTGRES_DB=career_chatbot
POSTGRES_PORT=5432

# Security
SECRET_KEY=your-secret-key         # For API authentication
```

### **LLM Provider Support**

- **Local**: Ollama with open-source models
- **Staging**: OpenAI GPT models
- **Production**: Azure OpenAI services

## 🧪 Testing

### **Run Tests**

```bash
uv run pytest
```

### **Test Streaming**

```bash
# Test endpoint (no auth required)
curl -N "http://localhost:8001/api/v1/query/test-stream"

# Test authenticated streaming
curl -N -H "x-api-key: YOUR_API_KEY" \
     -X POST "http://localhost:8001/api/v1/query/stream" \
     -H "Content-Type: application/json" \
     -d '{"content": "Test message", "user_id": "test_user"}'
```

## 📊 Monitoring & Analytics

### **Usage Metadata**

The service tracks comprehensive usage information:

- **Token consumption** - Prompt and completion tokens
- **Service utilization** - Which career services were used
- **Processing time** - Response generation duration
- **Intent patterns** - User query classification trends

### **Performance Metrics**

- **Response latency** - End-to-end processing time
- **Service routing accuracy** - Intent classification success rate
- **Resource utilization** - LLM and database usage patterns

## 🔧 Development

### **Adding New Services**

1. **Define service** in `constants.py`
2. **Implement node** in `workflow/nodes/services/`
3. **Add routing logic** in `graph.py`
4. **Update prompts** in `workflow/prompts/`

### **Customizing Workflows**

1. **Modify routing logic** in `graph.py`
2. **Add new nodes** in `workflow/nodes/`
3. **Update state management** in `workflow/states/`
4. **Extend prompts** for new capabilities

### **Local Development**

```bash
# Install development dependencies
uv add --group dev pytest httpx

# Run with auto-reload
uv run python -m uvicorn app.main:app --reload --port 8001

# Run tests with coverage
uv run pytest --cov=app tests/
```

## 🚀 Deployment

### **Production Considerations**

- **Environment variables** - Secure configuration management
- **API key rotation** - Regular security updates
- **Rate limiting** - Protect against abuse
- **Monitoring** - Health checks and alerting
- **Scaling** - Horizontal scaling with load balancers

### **Docker Support**

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
```

## 🤝 Contributing

1. **Fork the repository**
2. **Create feature branch** (`git checkout -b feature/amazing-feature`)
3. **Commit changes** (`git commit -m 'Add amazing feature'`)
4. **Push to branch** (`git push origin feature/amazing-feature`)
5. **Open Pull Request**

### **Development Guidelines**

- **Code style** - Follow PEP 8 and use Ruff for linting
- **Testing** - Maintain >90% test coverage
- **Documentation** - Update README and docstrings
- **Type hints** - Use comprehensive type annotations

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: Check this README and API docs
- **Issues**: Report bugs via GitHub Issues
- **Discussions**: Use GitHub Discussions for questions
- **Contributions**: Pull requests welcome!

---

**Built with ❤️ for RMIT Career Services**
