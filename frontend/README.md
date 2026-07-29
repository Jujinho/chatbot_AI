# RMIT Career Chatbot Frontend (Prototype)

> **⚠️ Important**: This frontend is a **prototype for demonstration purposes only** and is not intended for production use. The main development focus of this project is on the backend service.

A Gradio-based web interface that provides a simple way to interact with the RMIT Career Chatbot backend service. This prototype demonstrates the core functionality and user experience concepts.

## 🎯 Purpose

This frontend serves as:

- **Demonstration Tool**: Shows how the backend API can be consumed
- **Testing Interface**: Allows developers to test chatbot functionality
- **Prototype Reference**: Provides UI/UX concepts for future production frontend
- **Development Aid**: Quick way to interact with the backend during development

## 🚀 Quick Start

### Prerequisites

- Python 3.13+
- Backend service running (see `/backend/README.md`)
- UV package manager (recommended) or pip

### Installation

1. **Navigate to frontend directory:**

   ```bash
   cd frontend
   ```

2. **Install dependencies:**

   ```bash
   # Using UV (recommended)
   uv sync

   # Or using pip
   pip install -e .
   ```

3. **Set up environment:**

   ```bash
   cp .env.example .env
   # Edit .env with your backend configuration
   ```

4. **Start the frontend:**

   ```bash
   # Using the main script
   python main.py

   # Or using stream.py directly
   python stream.py
   ```

5. **Access the interface:**
   - Open your browser to `http://localhost:7860`
   - The interface will connect to your backend service

## 🏗️ Architecture

### Technology Stack

- **Gradio**: Web interface framework for ML applications
- **HTTPX**: Async HTTP client for backend communication
- **Python-dotenv**: Environment variable management

### Project Structure

```
frontend/
├── app/
│   ├── components/     # UI page components
│   ├── core/          # Configuration management
│   ├── handlers/      # API communication logic
│   └── main.py        # Main Gradio application
├── main.py            # Application entry point
├── stream.py          # Simple streaming chat interface
└── .env.example       # Environment configuration template
```

### Components

- **Login Page**: User authentication interface
- **Register Page**: User registration form
- **Chatbot Page**: Main chat interface
- **Settings Page**: User preferences and configuration
- **Admin Page**: Administrative functions
- **Terms of Service**: Legal information

## 🔧 Configuration

### Environment Variables

The frontend connects to the backend service using these configuration options:

- **Backend Connection**: Host, port, and API endpoint
- **LLM Service**: Direct LLM service connection (if needed)
- **Frontend Settings**: Host and port for the Gradio interface

See `.env.example` for all available options.

### Backend Integration

The frontend communicates with the backend through:

- **REST API**: Standard HTTP requests for user management
- **Streaming**: Server-sent events for real-time chat responses
- **Authentication**: JWT token-based user sessions

## 🎨 Interface Features

### Chat Interface

- **Real-time Streaming**: Live response generation
- **Multimodal Support**: Text and file upload capabilities
- **Session Management**: Persistent conversation context
- **Error Handling**: Graceful handling of connection issues

### User Management

- **Authentication**: Login/logout functionality
- **Registration**: New user account creation
- **Profile Settings**: User preference management
- **Admin Panel**: Administrative controls

## 🧪 Development

### Running in Development Mode

```bash
# Start with auto-reload
python main.py

# Or use Gradio's built-in reload
gradio app/main.py --reload
```

### Testing Backend Integration

1. Ensure backend is running on `http://localhost:8000`
2. Start frontend: `python main.py`
3. Navigate to `http://localhost:7860`
4. Test chat functionality and user flows

## 🚨 Limitations & Considerations

### Prototype Limitations

- **Not Production Ready**: Missing security hardening, error handling, and performance optimization
- **Basic UI**: Simple Gradio interface, not a polished production frontend
- **Limited Customization**: Basic theming and layout options
- **No Mobile Optimization**: Desktop-focused interface

### Security Considerations

- **Development Only**: Not suitable for production deployment
- **Basic Authentication**: Simple token-based auth for demo purposes
- **No HTTPS**: HTTP-only for local development

## 🔄 Backend Dependencies

This frontend requires the backend service to be running:

1. **Backend Service**: Must be accessible at configured URL
2. **Database**: Backend needs PostgreSQL connection
3. **LLM Service**: Backend needs LLM provider configured
4. **API Endpoints**: Backend must have all required routes available

## 📝 Usage Notes

### For Developers

- Use this to test backend API functionality
- Modify components to experiment with UI/UX concepts
- Reference the code for understanding backend integration patterns

### For Demonstrations

- Shows core chatbot functionality
- Demonstrates user authentication flow
- Provides example of streaming chat interface
- Illustrates multimodal input capabilities

## 🤝 Contributing

Since this is a prototype:

1. Focus on backend development (see `/backend/README.md`)
2. Use this frontend for testing and demonstration
3. Report backend integration issues
4. Suggest UI/UX improvements for future production frontend

## 📝 License

MIT License - see LICENSE file for details.

---

**Remember**: This is just a prototype! The real work is happening in the backend with LangChain and LangGraph. 🚀
