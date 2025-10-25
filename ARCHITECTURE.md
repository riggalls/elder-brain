# Technical Architecture & Design Plan

## 1. Architecture Overview

### 1.1 High-Level Architecture
```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface Layer                     │
│  (Web UI or Desktop App - React/Electron/Tauri/CLI)         │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                  Application Logic Layer                     │
│  - Instance Manager                                          │
│  - Query Router                                              │
│  - Configuration Manager                                     │
│  - State Management                                          │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                  Process Management Layer                    │
│  - Ollama Process Spawner                                    │
│  - Process Monitor                                           │
│  - Health Check Service                                      │
└─────────────────────────┬───────────────────────────────────┘
                          │
         ┌────────────────┼────────────────┬─────────────┐
         │                │                │             │
┌────────▼───────┐ ┌─────▼────────┐ ┌─────▼────────┐ ┌─▼──────────┐
│ Ollama Instance│ │Ollama Instance│ │Ollama Instance│ │Ollama Inst │
│ Port: 11434    │ │Port: 11435    │ │Port: 11436    │ │Port: 11437 │
│ Model: llama3  │ │Model: mistral │ │Model: codellama│ │Model: phi  │
└────────────────┘ └───────────────┘ └───────────────┘ └────────────┘
```

### 1.2 Component Breakdown

#### Frontend Layer
- **UI Framework**: React (web) or Electron/Tauri (desktop)
- **State Management**: React Context/Redux or Zustand
- **HTTP Client**: Axios or Fetch API
- **UI Components**: Modern component library (shadcn/ui, MUI, or Chakra UI)

#### Backend/Application Layer
- **Runtime**: Node.js or Python
- **Process Management**: child_process (Node.js) or subprocess (Python)
- **HTTP Server**: Express.js (Node.js) or FastAPI (Python) - optional for web version
- **Configuration**: JSON/YAML file parser

#### Infrastructure Layer
- **Ollama Instances**: 4 separate processes
- **Port Range**: 11434-11437 (configurable)
- **API Communication**: REST over HTTP

## 2. Technology Stack Options

### Option 1: Python + Flask/FastAPI + React (Recommended for Desktop)
**Pros:**
- Python excellent for process management
- Easy to spawn and manage subprocesses
- Great library ecosystem
- Can package as desktop app with PyInstaller/cx_Freeze

**Cons:**
- Requires Python runtime
- Slightly larger distribution size

**Stack:**
- Backend: Python 3.11+
- Web Framework: Flask or FastAPI (if web interface)
- Process Management: subprocess, psutil
- Frontend: React with Vite
- Desktop Packaging: PyInstaller + Electron wrapper (optional)

### Option 2: Node.js + Electron + React
**Pros:**
- Single language (JavaScript/TypeScript)
- Electron provides native desktop experience
- Excellent for desktop applications
- Rich UI capabilities

**Cons:**
- Larger app size
- Higher memory usage

**Stack:**
- Runtime: Node.js 18+
- Desktop Framework: Electron
- Frontend: React with TypeScript
- Process Management: child_process
- State Management: Zustand or Redux Toolkit

### Option 3: Rust + Tauri + React (Advanced)
**Pros:**
- Smallest binary size
- Best performance
- Lowest resource usage
- Modern and secure

**Cons:**
- Steeper learning curve
- Longer development time

**Stack:**
- Backend: Rust
- Desktop Framework: Tauri
- Frontend: React + TypeScript
- Process Management: std::process

### Option 4: Pure Python CLI (Simplest)
**Pros:**
- Fastest to develop
- Minimal dependencies
- Easy to understand and modify

**Cons:**
- Basic UI (terminal only)
- Limited interactivity

**Stack:**
- Python 3.11+
- CLI Framework: Click or Typer
- UI: Rich or Textual (for TUI)
- Process Management: subprocess

## 3. Recommended Approach: Python + Gradio/Streamlit

### Why This Approach?
- **Rapid Development**: Gradio/Streamlit provide instant UI
- **Python Strengths**: Excellent for process management
- **Easy Deployment**: Single command to run
- **Gradual Upgrade Path**: Can evolve to full web/desktop app

### Tech Stack
```
Backend:
- Python 3.11+
- subprocess module for process management
- requests library for API calls
- psutil for process monitoring

Frontend:
- Gradio or Streamlit for instant web UI
- Or: React if building full web app
- Or: Rich/Textual for CLI/TUI

Configuration:
- YAML for config files (PyYAML)
- JSON for state persistence

Testing:
- pytest for unit tests
- pytest-asyncio for async tests
```

## 4. Data Models

### 4.1 Configuration Schema
```yaml
# config.yaml
instances:
  - name: "General Chat"
    model: "llama3"
    port: 11434
    parameters:
      temperature: 0.7
      context_length: 4096
  
  - name: "Code Assistant"
    model: "codellama"
    port: 11435
    parameters:
      temperature: 0.3
      context_length: 8192
  
  - name: "Creative Writing"
    model: "mistral"
    port: 11436
    parameters:
      temperature: 0.9
      context_length: 4096
  
  - name: "Fast Responses"
    model: "phi"
    port: 11437
    parameters:
      temperature: 0.7
      context_length: 2048

settings:
  ollama_path: "ollama"  # or full path to ollama binary
  auto_start: true
  save_conversations: true
  max_history_length: 50
```

### 4.2 Runtime State Schema
```json
{
  "instances": [
    {
      "id": "instance_1",
      "name": "General Chat",
      "model": "llama3",
      "port": 11434,
      "status": "running",
      "pid": 12345,
      "health": "healthy",
      "last_check": "2025-10-21T10:30:00Z",
      "conversations": [
        {
          "timestamp": "2025-10-21T10:25:00Z",
          "prompt": "Hello!",
          "response": "Hi! How can I help you?"
        }
      ]
    }
  ],
  "selected_instance": "instance_1"
}
```

### 4.3 API Request/Response Models
```python
# Query Request
{
    "model": "llama3",
    "prompt": "What is AI?",
    "stream": false,
    "options": {
        "temperature": 0.7
    }
}

# Query Response
{
    "model": "llama3",
    "created_at": "2025-10-21T10:30:00Z",
    "response": "AI stands for Artificial Intelligence...",
    "done": true,
    "total_duration": 1234567890,
    "tokens_evaluated": 45
}
```

## 5. Core Components Design

### 5.1 Instance Manager
```python
class OllamaInstanceManager:
    """Manages lifecycle of multiple Ollama instances"""
    
    def __init__(self, config_path: str):
        self.config = load_config(config_path)
        self.instances: Dict[str, OllamaInstance] = {}
        
    def start_all_instances(self) -> bool:
        """Start all configured instances"""
        
    def stop_all_instances(self) -> bool:
        """Gracefully stop all instances"""
        
    def restart_instance(self, instance_id: str) -> bool:
        """Restart a specific instance"""
        
    def get_instance_status(self, instance_id: str) -> InstanceStatus:
        """Get current status of an instance"""
        
    def health_check_all(self) -> Dict[str, bool]:
        """Check health of all instances"""
```

### 5.2 Ollama Instance Wrapper
```python
class OllamaInstance:
    """Wrapper for a single Ollama instance"""
    
    def __init__(self, config: InstanceConfig):
        self.name = config.name
        self.model = config.model
        self.port = config.port
        self.process = None
        self.status = InstanceStatus.STOPPED
        
    def start(self) -> bool:
        """Start the Ollama server with specified model"""
        
    def stop(self) -> bool:
        """Stop the Ollama server"""
        
    def query(self, prompt: str, stream: bool = False) -> Response:
        """Send a query to this instance"""
        
    def is_healthy(self) -> bool:
        """Check if instance is responding"""
        
    def get_metrics(self) -> InstanceMetrics:
        """Get performance metrics"""
```

### 5.3 Query Router
```python
class QueryRouter:
    """Routes queries to appropriate Ollama instance"""
    
    def __init__(self, instance_manager: OllamaInstanceManager):
        self.instance_manager = instance_manager
        
    def send_query(self, instance_id: str, prompt: str, 
                   stream: bool = False) -> Response:
        """Send query to specific instance"""
        
    def broadcast_query(self, prompt: str) -> Dict[str, Response]:
        """Send same query to all instances"""
        
    def auto_route(self, prompt: str) -> Response:
        """Automatically select best instance for prompt"""
```

### 5.4 UI Controller (Gradio Example)
```python
class UIController:
    """Controls the UI and handles user interactions"""
    
    def __init__(self, instance_manager: OllamaInstanceManager):
        self.manager = instance_manager
        self.query_router = QueryRouter(instance_manager)
        
    def create_interface(self) -> gr.Blocks:
        """Create Gradio interface"""
        
    def handle_query(self, instance_id: str, prompt: str) -> str:
        """Handle user query submission"""
        
    def refresh_status(self) -> List[Dict]:
        """Refresh instance status display"""
```

## 6. Implementation Workflow

### Phase 1: Core Infrastructure (Week 1)
1. Set up project structure
2. Implement configuration loader
3. Create OllamaInstance class
4. Implement process spawning and management
5. Add health check functionality

### Phase 2: Instance Management (Week 1-2)
1. Build InstanceManager
2. Implement start/stop/restart logic
3. Add error handling and recovery
4. Create QueryRouter
5. Test with actual Ollama instances

### Phase 3: Basic UI (Week 2)
1. Set up Gradio/Streamlit interface
2. Create instance selection dropdown
3. Add query input and response display
4. Implement status indicators
5. Add basic styling

### Phase 4: Enhanced Features (Week 3)
1. Add conversation history
2. Implement model comparison view
3. Add configuration UI
4. Implement export/import
5. Add performance metrics

### Phase 5: Polish & Testing (Week 3-4)
1. Comprehensive error handling
2. Unit and integration tests
3. Performance optimization
4. Documentation
5. User testing and feedback

## 7. File Structure

```
ollama-multi-manager/
├── README.md
├── REQUIREMENTS.md
├── ARCHITECTURE.md
├── requirements.txt
├── config.yaml
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── main.py                 # Entry point
│   ├── config/
│   │   ├── __init__.py
│   │   ├── loader.py           # Config file parser
│   │   └── models.py           # Config data models
│   ├── core/
│   │   ├── __init__.py
│   │   ├── instance.py         # OllamaInstance class
│   │   ├── manager.py          # InstanceManager class
│   │   └── router.py           # QueryRouter class
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── gradio_app.py       # Gradio interface
│   │   └── components.py       # Reusable UI components
│   └── utils/
│       ├── __init__.py
│       ├── process.py          # Process utilities
│       ├── health.py           # Health check utilities
│       └── logger.py           # Logging setup
├── tests/
│   ├── __init__.py
│   ├── test_instance.py
│   ├── test_manager.py
│   └── test_router.py
└── data/
    └── conversations/          # Saved conversations
```

## 8. API Endpoints (If Building Web Server)

```
GET  /api/instances              # List all instances
GET  /api/instances/{id}         # Get instance details
POST /api/instances/{id}/start   # Start instance
POST /api/instances/{id}/stop    # Stop instance
POST /api/instances/{id}/restart # Restart instance
POST /api/instances/{id}/query   # Send query
GET  /api/instances/{id}/health  # Health check
GET  /api/instances/{id}/metrics # Get metrics
POST /api/broadcast              # Send to all instances
```

## 9. Security Considerations

1. **Process Isolation**: Each Ollama instance runs in separate process
2. **Port Binding**: Bind to localhost only by default
3. **Input Validation**: Sanitize all user inputs
4. **Resource Limits**: Prevent resource exhaustion
5. **No Credential Storage**: Don't store sensitive data
6. **Safe Shutdown**: Ensure clean process termination

## 10. Error Handling Strategy

1. **Instance Startup Failures**: Retry with exponential backoff
2. **Port Conflicts**: Auto-detect and suggest alternative ports
3. **Model Not Found**: Provide clear error and download instructions
4. **API Timeouts**: Configurable timeout with user feedback
5. **Process Crashes**: Auto-restart with max retry limit
6. **Network Errors**: Retry mechanism with circuit breaker pattern

## 11. Performance Optimization

1. **Lazy Loading**: Only load models when first requested
2. **Connection Pooling**: Reuse HTTP connections
3. **Async Operations**: Use async/await for concurrent operations
4. **Caching**: Cache model metadata and common responses
5. **Resource Monitoring**: Track and display resource usage
6. **Batch Processing**: Support batch queries when applicable

