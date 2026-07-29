# RMIT Career Chatbot Backend

A FastAPI-based backend service that powers the RMIT Career Chatbot, integrating LangChain and LangGraph for intelligent conversation management and career guidance.

## 🚀 Quick Start

### Prerequisites

- Python 3.13+
- PostgreSQL 12+
- UV package manager (recommended) or pip
- Ollama (for local LLM) or Azure OpenAI API access

### Installation

1. **Clone and navigate to the backend directory:**

   ```bash
   git clone <repository-url>
   cd backend
   # Create and activate virtual environment
   uv venv
   source .venv/bin/activate  # On Unix/macOS
   # Or on Windows:
   # .venv\Scripts\activate

   ```

2. **Install dependencies:**

   ```bash
   # Using UV (recommended)
   uv sync

   # Or using pip
   pip install -e .
   ```

3. **Set up environment variables:**

   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Start PostgreSQL database:**

   ```bash
   # Using Docker
   docker run --name postgres-chatbot -e POSTGRES_PASSWORD=your_password -e POSTGRES_DB=career_chatbot -p 5432:5432 -d postgres:15

   # Or start your local PostgreSQL service
   ```

5. **Set up data files:**

   ```bash
   # Create data directory
   mkdir data

   # Create required CSV files
   touch data/courses.csv data/enrollments.csv data/profiles.csv

   # Add sample data to the CSV files:
   # courses.csv: code,name,description,objectives,credits,semesters
   # profiles.csv: student_id,name,email,program
   # enrollments.csv: student_id,course_code,status,enrolled_semester

   # Make scripts executable
   chmod +x scripts/prestart.sh

   # Run prestart script
   uv run scripts/prestart.sh
   ```

6. **Run the application:**

   ```bash
   # Using FastAPI CLI
   fastapi run  # Production mode
   # OR
   fastapi dev  # Development mode with auto-reload
   ```

## 🛠️ Development Setup

### Scripts

The project includes several helpful scripts in the `scripts/` directory:

- **`prestart.sh`** - Pre-startup script that:
  - Waits for database connection
  - Runs migrations (in staging/production)
  - Seeds initial data
- **`format.sh`** - Code formatting with Ruff
- **`lint.sh`** - Code linting and type checking

### Database Management

The backend uses Alembic for database migrations:

```bash
# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback to previous version
alembic downgrade -1
```

### Pre-start Process

The `prestart.py` script ensures the database is ready before starting the application:

- **Database Connection Check**: Retries connection up to 5 minutes
- **Migration Execution**: Runs Alembic migrations in staging/production
- **Data Seeding**: Creates initial admin user and sample data

## 🏗️ Architecture

### Core Components

- **FastAPI**: Web framework with automatic API documentation
- **SQLModel**: Database ORM with Pydantic integration
- **LangChain**: LLM framework for building AI applications
- **LangGraph**: State management for conversational AI workflows
- **Azure Integration**: Storage, AI Search, and OpenAI services

### Project Structure

```
backend/
├── app/
│   ├── api/           # API routes and endpoints
│   ├── core/          # Configuration and database setup
│   ├── models/        # SQLModel database models
│   ├── services/      # Business logic layer
│   ├── workflow/      # LangGraph workflow definitions
│   └── main.py        # FastAPI application entry point
├── scripts/           # Development and deployment scripts
├── tests/             # Test suite
└── data/              # Local data storage (ChromaDB, PDFs, CSVs)
```

### Workflow System

The chatbot uses LangGraph for managing conversation flows:

- **Classification**: Determines user intent (career advice, course info, etc.)
- **Subgraphs**: Modular conversation handlers for different topics
- **State Management**: Persistent conversation state with PostgreSQL
- **Tool Integration**: Document retrieval, course search, resume analysis

## 🔧 Configuration

### Environment Variables

Key configuration options (see `.env.example` for full list):

- **LLM Settings**: Model selection, API keys, provider choice
- **Database**: PostgreSQL connection details
- **Azure Services**: Storage, AI Search, OpenAI endpoints
- **Security**: JWT tokens, CORS origins, admin credentials

### LLM Providers

The backend supports multiple LLM providers:

- **Ollama**: Local models (recommended for development)
- **OpenAI**: GPT models via API
- **Azure OpenAI**: Enterprise-grade OpenAI services

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/unit_tests/test_basic.py
```

## 📊 API Documentation

Once running, visit:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## 🚀 Deployment

### Docker

```bash
# Build image
docker build -t chatbot-backend .

# Run container
docker run -p 8000:8000 --env-file .env chatbot-backend
```

### Production Considerations

- Set `ENVIRONMENT=production` in your `.env`
- Use strong passwords and secure API keys
- Configure proper CORS origins
- Set up monitoring and logging
- Use managed PostgreSQL service

## 🤝 Contributing

1. Follow the existing code style (enforced by Ruff)
2. Add tests for new features
3. Update documentation as needed
4. Run linting before committing: `./scripts/lint.sh`

## 📝 License

MIT License - see LICENSE file for details.
