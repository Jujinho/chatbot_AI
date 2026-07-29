# RMIT Career Chatbot

An intelligent career guidance chatbot built for RMIT University students, powered by LangChain and LangGraph for sophisticated conversation management and personalized career advice.

## 🎯 Project Overview

This project focuses on developing a robust backend system that integrates cutting-edge AI technologies to provide students with personalized career guidance, course recommendations, and professional development insights.

**Note**: The frontend is currently a prototype for demonstration purposes and is not intended for production use. The core development effort is concentrated on the backend infrastructure.

## 🏗️ Architecture

### Project Structure

```
chatbot-repo/
├── backend/           # 🚀 Main backend service (FastAPI + LangGraph)
├── frontend/          # 🎨 Prototype UI (Streamlit)
├── ai-core/           # 📦 Deprecated microservice approach
├── infra/             # 🐳 Docker configurations
└── docs/              # 📚 Architecture documentation
```

### Core Components

- **Backend**: FastAPI-based service with LangGraph workflows
- **AI Integration**: LangChain + LangGraph for conversation management
- **Database**: PostgreSQL with SQLModel ORM
- **Storage**: Azure Blob Storage for documents
- **Search**: Azure AI Search for knowledge retrieval
- **LLM Support**: Ollama (local), OpenAI, and Azure OpenAI

## 🚀 Getting Started

### Quick Start (Backend Only)

The backend is the main focus of this project. Here's how to get it running:

```bash
# Clone the repository
git clone <repository-url>
cd chatbot-repo/backend

# Install dependencies
uv sync  # or pip install -e .

# Set up environment
cp .env.example .env
# Edit .env with your configuration

# Start PostgreSQL (Docker)
docker run --name postgres-chatbot \
  -e POSTGRES_PASSWORD=your_password \
  -e POSTGRES_DB=career_chatbot \
  -p 5432:5432 -d postgres:15

# Run the backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Visit `http://localhost:8000/docs` for API documentation.

### Full Stack (Including Frontend Prototype)

If you want to see the complete system:

```bash
# Backend (Terminal 1)
cd backend && uvicorn app.main:app --reload

# Frontend (Terminal 2)
cd frontend && python main.py
```

## 🧠 AI Workflow System

The chatbot uses LangGraph to manage sophisticated conversation flows:

### Workflow Components

- **Intent Classification**: Determines user needs (career advice, course info, resume help)
- **Modular Subgraphs**: Specialized handlers for different conversation types
- **State Management**: Persistent conversation context with PostgreSQL
- **Tool Integration**: Document analysis, course search, resume parsing

### Supported Capabilities

- **Career Guidance**: Personalized advice based on student profiles
- **Course Recommendations**: AI-powered course suggestions
- **Resume Analysis**: Document parsing and improvement suggestions
- **FAQ Handling**: Knowledge base queries
- **Consultant Matching**: Connect students with career consultants

## 🛠️ Development Focus

### Backend Development

The primary development effort is on the backend service, which includes:

- **API Design**: RESTful endpoints with FastAPI
- **Workflow Engineering**: LangGraph state management
- **Database Design**: User profiles, conversations, course data
- **AI Integration**: Multiple LLM providers and embedding models
- **Document Processing**: PDF parsing, OCR, text extraction

### Technology Stack

- **Framework**: FastAPI with Pydantic validation
- **Database**: PostgreSQL with SQLModel ORM
- **AI Framework**: LangChain + LangGraph
- **Vector Store**: ChromaDB for embeddings
- **Document Processing**: LangChain Docling, EasyOCR
- **Cloud Services**: Azure Storage, AI Search, OpenAI

## 📁 Directory Details

### `/backend` - Main Service

The core backend service built with FastAPI. This is where all the AI magic happens.

### `/frontend` - Prototype UI

A Streamlit-based prototype for testing and demonstration. Not production-ready.

### `/ai-core` - Deprecated

Originally designed as a microservice approach for AI components. Kept for reference but not actively developed.

### `/infra` - Infrastructure

Docker Compose configurations for development and production deployments.

## 🔧 Configuration

### Environment Setup

1. Copy `.env.example` to `.env` in the backend directory
2. Configure your LLM provider (Ollama recommended for development)
3. Set up PostgreSQL database
4. Configure Azure services (optional for local development)

### LLM Providers

- **Ollama** (Recommended): Local models, no API costs
- **OpenAI**: GPT models via API
- **Azure OpenAI**: Enterprise-grade OpenAI services

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# With coverage
pytest --cov=app
```

## 📊 API Documentation

Once the backend is running:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## 🚀 Deployment

### Docker Deployment

```bash
# Backend
cd backend
docker build -t chatbot-backend .
docker run -p 8000:8000 --env-file .env chatbot-backend

# Full stack (not implemented)
docker-compose -f infra/compose.prod.yaml up
```

## 🤝 Contributing

1. Focus on backend development
2. Follow the existing code style (Ruff formatting)
3. Add tests for new features
4. Update documentation as needed

## 🚧 Known Issues & Future Improvements

### Current Limitations

1. **Deployment Configuration**

   - Production deployment setup needs refinement
   - Load balancing and scaling strategies not implemented
   - Environment-specific configurations need to be finalized

2. **Performance Optimization**

   - Chatbot response times need improvement
   - Caching mechanisms not fully implemented
   - Potential for request queuing system
   - Consider streaming responses for better UX

3. **Data Seeding**
   - Initial data seeding process needs enhancement
   - Test data generation could be more comprehensive
   - Seed data doesn't cover all use cases
   - Need better separation between test/dev data

### Planned Solutions

1. **Deployment**

   - Implement Kubernetes configuration
   - Add CI/CD pipeline
   - Set up monitoring and logging
   - Configure auto-scaling

2. **Performance**

   - Implement Redis caching
   - Optimize database queries
   - Add response streaming
   - Consider async processing for heavy operations

3. **Data Management**
   - Create comprehensive seed data scripts
   - Implement data versioning
   - Add data validation pipelines
   - Improve test data generation

Contributions addressing these issues are welcome! Please check the issues tab for detailed tracking.

## 📝 License

MIT License - see LICENSE file for details.

## 🎓 Academic Context

This project is part of RMIT University's Capstone Project A (COSC2502), demonstrating advanced AI integration in educational technology applications.

---

**Remember**: The frontend is just a prototype! The real work is happening in the backend with LangChain and LangGraph. 🚀
