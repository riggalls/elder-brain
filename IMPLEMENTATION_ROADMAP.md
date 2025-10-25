# Implementation Roadmap

## Overview
This document provides a step-by-step implementation guide for building the Ollama Multi-Instance Manager application.

## Prerequisites

### System Requirements
- [ ] Ollama installed and accessible via command line
- [ ] Python 3.11 or later installed
- [ ] At least 16GB RAM (8GB minimum)
- [ ] 4 different models downloaded via Ollama (e.g., `ollama pull llama3`)

### Development Environment
- [ ] Code editor (VS Code, PyCharm, etc.)
- [ ] Git for version control
- [ ] Virtual environment tool (venv, conda, etc.)

## Phase 1: Project Setup & Configuration (Day 1)

### Step 1.1: Initialize Project Structure
```bash
mkdir ollama-multi-manager
cd ollama-multi-manager

# Create directory structure
mkdir -p src/{config,core,ui,utils}
mkdir -p tests
mkdir -p data/conversations

# Create __init__.py files
touch src/__init__.py
touch src/config/__init__.py
touch src/core/__init__.py
touch src/ui/__init__.py
touch src/utils/__init__.py
touch tests/__init__.py
```

### Step 1.2: Set Up Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate
```

### Step 1.3: Create Dependencies File
Create `requirements.txt`:
```
# Core dependencies
requests>=2.31.0
pyyaml>=6.0.1
psutil>=5.9.5

# UI Framework (choose one)
gradio>=4.0.0
# OR
# streamlit>=1.28.0

# Utilities
python-dotenv>=1.0.0
rich>=13.6.0

# Testing
pytest>=7.4.3
pytest-asyncio>=0.21.1
pytest-mock>=3.12.0

# Optional: For better logging
loguru>=0.7.2
```

Install dependencies:
```bash
pip install -r requirements.txt
```

### Step 1.4: Create Configuration File
Create `config.yaml`:
```yaml
instances:
  - name: "General Assistant"
    model: "llama3"
    port: 11434
    parameters:
      temperature: 0.7
      num_ctx: 4096
  
  - name: "Code Helper"
    model: "codellama"
    port: 11435
    parameters:
      temperature: 0.3
      num_ctx: 8192
  
  - name: "Creative Writer"
    model: "mistral"
    port: 11436
    parameters:
      temperature: 0.9
      num_ctx: 4096
  
  - name: "Quick Answers"
    model: "phi"
    port: 11437
    parameters:
      temperature: 0.7
      num_ctx: 2048

settings:
  ollama_binary: "ollama"
  auto_start: true
  save_conversations: true
  conversation_history_length: 50
  startup_timeout: 60
  health_check_interval: 30
  log_level: "INFO"
```

### Step 1.5: Create .gitignore
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
*.egg-info/

# IDE
.vscode/
.idea/
*.swp

# Data
data/conversations/
*.log

# OS
.DS_Store
Thumbs.db

# Config overrides
config.local.yaml
```

## Phase 2: Configuration Management (Day 1-2)

### Step 2.1: Create Configuration Models
Create `src/config/models.py`:
```python
from dataclasses import dataclass, field
from typing import Dict, Optional
from enum import Enum

class InstanceStatus(Enum):
    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    ERROR = "error"
    STOPPING = "stopping"

@dataclass
class ModelParameters:
    temperature: float = 0.7
    num_ctx: int = 4096
    top_p: float = 0.9
    top_k: int = 40
    repeat_penalty: float = 1.1

@dataclass
class InstanceConfig:
    name: str
    model: str
    port: int
    parameters: ModelParameters = field(default_factory=ModelParameters)

@dataclass
class AppSettings:
    ollama_binary: str = "ollama"
    auto_start: bool = True
    save_conversations: bool = True
    conversation_history_length: int = 50
    startup_timeout: int = 60
    health_check_interval: int = 30
    log_level: str = "INFO"

@dataclass
class AppConfig:
    instances: list[InstanceConfig]
    settings: AppSettings
```

### Step 2.2: Create Configuration Loader
Create `src/config/loader.py`:
```python
import yaml
from pathlib import Path
from typing import Optional
from .models import AppConfig, InstanceConfig, ModelParameters, AppSettings

class ConfigLoader:
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
    
    def load(self) -> AppConfig:
        """Load configuration from YAML file"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")
        
        with open(self.config_path, 'r') as f:
            data = yaml.safe_load(f)
        
        return self._parse_config(data)
    
    def _parse_config(self, data: dict) -> AppConfig:
        """Parse YAML data into AppConfig object"""
        instances = []
        for inst_data in data.get('instances', []):
            params = ModelParameters(**inst_data.get('parameters', {}))
            instance = InstanceConfig(
                name=inst_data['name'],
                model=inst_data['model'],
                port=inst_data['port'],
                parameters=params
            )
            instances.append(instance)
        
        settings = AppSettings(**data.get('settings', {}))
        
        return AppConfig(instances=instances, settings=settings)
    
    def save(self, config: AppConfig) -> None:
        """Save configuration to YAML file"""
        # Implementation for saving config
        pass
```

## Phase 3: Core Instance Management (Day 2-3)

### Step 3.1: Create Process Utilities
Create `src/utils/process.py`:
```python
import subprocess
import psutil
import time
from typing import Optional

def is_port_available(port: int) -> bool:
    """Check if a port is available"""
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) != 0

def kill_process_on_port(port: int) -> bool:
    """Kill process using specific port"""
    for proc in psutil.process_iter(['pid', 'name', 'connections']):
        try:
            for conn in proc.connections():
                if conn.laddr.port == port:
                    proc.kill()
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return False

def is_process_running(pid: int) -> bool:
    """Check if process is running"""
    try:
        return psutil.Process(pid).is_running()
    except psutil.NoSuchProcess:
        return False
```

### Step 3.2: Create OllamaInstance Class
Create `src/core/instance.py`:
```python
import subprocess
import requests
import time
from typing import Optional, Dict, Any
from ..config.models import InstanceConfig, InstanceStatus
from ..utils.process import is_port_available, is_process_running

class OllamaInstance:
    def __init__(self, config: InstanceConfig, ollama_binary: str = "ollama"):
        self.config = config
        self.ollama_binary = ollama_binary
        self.process: Optional[subprocess.Popen] = None
        self.status = InstanceStatus.STOPPED
        self.pid: Optional[int] = None
        self.base_url = f"http://localhost:{config.port}"
    
    def start(self, timeout: int = 60) -> bool:
        """Start the Ollama instance"""
        if self.status == InstanceStatus.RUNNING:
            return True
        
        # Check if port is available
        if not is_port_available(self.config.port):
            raise RuntimeError(f"Port {self.config.port} is already in use")
        
        try:
            self.status = InstanceStatus.STARTING
            
            # Start Ollama server
            env = {
                "OLLAMA_HOST": f"127.0.0.1:{self.config.port}"
            }
            
            self.process = subprocess.Popen(
                [self.ollama_binary, "serve"],
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.pid = self.process.pid
            
            # Wait for server to be ready
            if not self._wait_for_ready(timeout):
                self.stop()
                raise RuntimeError("Instance failed to start within timeout")
            
            # Load the model
            self._load_model()
            
            self.status = InstanceStatus.RUNNING
            return True
            
        except Exception as e:
            self.status = InstanceStatus.ERROR
            raise RuntimeError(f"Failed to start instance: {e}")
    
    def _wait_for_ready(self, timeout: int) -> bool:
        """Wait for instance to be ready"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self.is_healthy():
                return True
            time.sleep(1)
        return False
    
    def _load_model(self) -> bool:
        """Load the model into the instance"""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.config.model,
                    "prompt": "",
                    "stream": False
                },
                timeout=30
            )
            return response.status_code == 200
        except Exception:
            return False
    
    def stop(self) -> bool:
        """Stop the Ollama instance"""
        if self.status == InstanceStatus.STOPPED:
            return True
        
        try:
            self.status = InstanceStatus.STOPPING
            
            if self.process:
                self.process.terminate()
                self.process.wait(timeout=10)
            
            self.status = InstanceStatus.STOPPED
            self.pid = None
            return True
            
        except Exception as e:
            self.status = InstanceStatus.ERROR
            return False
    
    def is_healthy(self) -> bool:
        """Check if instance is healthy"""
        if self.status != InstanceStatus.RUNNING:
            return False
        
        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=5
            )
            return response.status_code == 200
        except Exception:
            return False
    
    def query(self, prompt: str, stream: bool = False) -> Dict[str, Any]:
        """Send a query to the instance"""
        if self.status != InstanceStatus.RUNNING:
            raise RuntimeError("Instance is not running")
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.config.model,
                    "prompt": prompt,
                    "stream": stream,
                    "options": {
                        "temperature": self.config.parameters.temperature,
                        "num_ctx": self.config.parameters.num_ctx
                    }
                },
                timeout=120
            )
            
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            raise RuntimeError(f"Query failed: {e}")
```

### Step 3.3: Create Instance Manager
Create `src/core/manager.py`:
```python
from typing import Dict, List, Optional
from .instance import OllamaInstance
from ..config.models import AppConfig, InstanceStatus

class OllamaInstanceManager:
    def __init__(self, config: AppConfig):
        self.config = config
        self.instances: Dict[str, OllamaInstance] = {}
        self._initialize_instances()
    
    def _initialize_instances(self):
        """Initialize all instances from config"""
        for idx, inst_config in enumerate(self.config.instances):
            instance_id = f"instance_{idx}"
            instance = OllamaInstance(
                inst_config,
                self.config.settings.ollama_binary
            )
            self.instances[instance_id] = instance
    
    def start_all(self) -> Dict[str, bool]:
        """Start all instances"""
        results = {}
        for inst_id, instance in self.instances.items():
            try:
                results[inst_id] = instance.start(
                    timeout=self.config.settings.startup_timeout
                )
            except Exception as e:
                print(f"Failed to start {inst_id}: {e}")
                results[inst_id] = False
        return results
    
    def stop_all(self) -> Dict[str, bool]:
        """Stop all instances"""
        results = {}
        for inst_id, instance in self.instances.items():
            results[inst_id] = instance.stop()
        return results
    
    def get_instance(self, instance_id: str) -> Optional[OllamaInstance]:
        """Get instance by ID"""
        return self.instances.get(instance_id)
    
    def get_all_statuses(self) -> Dict[str, InstanceStatus]:
        """Get status of all instances"""
        return {
            inst_id: instance.status
            for inst_id, instance in self.instances.items()
        }
    
    def health_check_all(self) -> Dict[str, bool]:
        """Check health of all instances"""
        return {
            inst_id: instance.is_healthy()
            for inst_id, instance in self.instances.items()
        }
```

## Phase 4: User Interface (Day 3-4)

### Step 4.1: Create Gradio Interface
Create `src/ui/gradio_app.py`:
```python
import gradio as gr
from typing import List, Tuple
from ..core.manager import OllamaInstanceManager
from ..config.models import InstanceStatus

class GradioInterface:
    def __init__(self, manager: OllamaInstanceManager):
        self.manager = manager
        self.conversation_history = {}
    
    def get_instance_choices(self) -> List[str]:
        """Get list of instances for dropdown"""
        return [
            f"{inst.config.name} ({inst.config.model})"
            for inst in self.manager.instances.values()
        ]
    
    def get_instance_id_from_choice(self, choice: str) -> str:
        """Extract instance ID from dropdown choice"""
        for inst_id, instance in self.manager.instances.items():
            if f"{instance.config.name} ({instance.config.model})" == choice:
                return inst_id
        return list(self.manager.instances.keys())[0]
    
    def query_instance(self, instance_choice: str, prompt: str, 
                      history: List) -> Tuple[List, str]:
        """Handle query submission"""
        if not prompt.strip():
            return history, ""
        
        instance_id = self.get_instance_id_from_choice(instance_choice)
        instance = self.manager.get_instance(instance_id)
        
        if not instance or instance.status != InstanceStatus.RUNNING:
            error_msg = "Instance is not running. Please start instances first."
            history.append([prompt, error_msg])
            return history, ""
        
        try:
            response = instance.query(prompt)
            answer = response.get('response', 'No response')
            history.append([prompt, answer])
            return history, ""
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            history.append([prompt, error_msg])
            return history, ""
    
    def get_status_display(self) -> str:
        """Get formatted status of all instances"""
        statuses = self.manager.get_all_statuses()
        health = self.manager.health_check_all()
        
        display = "## Instance Status\n\n"
        for inst_id, instance in self.manager.instances.items():
            status = statuses[inst_id].value
            is_healthy = health[inst_id]
            health_icon = "✅" if is_healthy else "❌"
            
            display += f"**{instance.config.name}**\n"
            display += f"- Model: {instance.config.model}\n"
            display += f"- Port: {instance.config.port}\n"
            display += f"- Status: {status} {health_icon}\n\n"
        
        return display
    
    def create_interface(self) -> gr.Blocks:
        """Create the Gradio interface"""
        with gr.Blocks(title="Ollama Multi-Instance Manager") as interface:
            gr.Markdown("# Ollama Multi-Instance Manager")
            gr.Markdown("Manage and query multiple Ollama instances simultaneously")
            
            with gr.Row():
                with gr.Column(scale=1):
                    status_display = gr.Markdown(
                        self.get_status_display(),
                        label="Status"
                    )
                    
                    start_btn = gr.Button("Start All Instances", variant="primary")
                    stop_btn = gr.Button("Stop All Instances", variant="stop")
                    refresh_btn = gr.Button("Refresh Status")
                
                with gr.Column(scale=2):
                    instance_dropdown = gr.Dropdown(
                        choices=self.get_instance_choices(),
                        label="Select Instance",
                        value=self.get_instance_choices()[0] if self.get_instance_choices() else None
                    )
                    
                    chatbot = gr.Chatbot(label="Conversation", height=400)
                    
                    with gr.Row():
                        prompt_input = gr.Textbox(
                            label="Your Question",
                            placeholder="Type your question here...",
                            lines=3
                        )
                    
                    with gr.Row():
                        submit_btn = gr.Button("Send", variant="primary")
                        clear_btn = gr.Button("Clear Conversation")
            
            # Event handlers
            def start_all():
                self.manager.start_all()
                return self.get_status_display()
            
            def stop_all():
                self.manager.stop_all()
                return self.get_status_display()
            
            def refresh_status():
                return self.get_status_display()
            
            start_btn.click(start_all, outputs=status_display)
            stop_btn.click(stop_all, outputs=status_display)
            refresh_btn.click(refresh_status, outputs=status_display)
            
            submit_btn.click(
                self.query_instance,
                inputs=[instance_dropdown, prompt_input, chatbot],
                outputs=[chatbot, prompt_input]
            )
            
            clear_btn.click(lambda: [], outputs=chatbot)
        
        return interface
```

### Step 4.2: Create Main Entry Point
Create `src/main.py`:
```python
import sys
from pathlib import Path
from config.loader import ConfigLoader
from core.manager import OllamaInstanceManager
from ui.gradio_app import GradioInterface

def main():
    """Main entry point for the application"""
    print("=== Ollama Multi-Instance Manager ===\n")
    
    # Load configuration
    print("Loading configuration...")
    config_loader = ConfigLoader("config.yaml")
    config = config_loader.load()
    print(f"Loaded {len(config.instances)} instance configurations\n")
    
    # Initialize instance manager
    print("Initializing instance manager...")
    manager = OllamaInstanceManager(config)
    
    # Auto-start if configured
    if config.settings.auto_start:
        print("Auto-starting instances...")
        results = manager.start_all()
        for inst_id, success in results.items():
            status = "✅ Started" if success else "❌ Failed"
            print(f"  {inst_id}: {status}")
        print()
    
    # Create and launch UI
    print("Launching web interface...")
    ui = GradioInterface(manager)
    interface = ui.create_interface()
    
    try:
        interface.launch(
            server_name="127.0.0.1",
            server_port=7860,
            share=False
        )
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        manager.stop_all()
        print("All instances stopped. Goodbye!")
        sys.exit(0)

if __name__ == "__main__":
    main()
```

## Phase 5: Testing (Day 4-5)

### Step 5.1: Create Unit Tests
Create `tests/test_instance.py`:
```python
import pytest
from src.config.models import InstanceConfig, ModelParameters
from src.core.instance import OllamaInstance

@pytest.fixture
def instance_config():
    return InstanceConfig(
        name="Test Instance",
        model="llama3",
        port=11434,
        parameters=ModelParameters()
    )

def test_instance_initialization(instance_config):
    instance = OllamaInstance(instance_config)
    assert instance.status.value == "stopped"
    assert instance.config.name == "Test Instance"

# Add more tests...
```

### Step 5.2: Manual Testing Checklist
- [ ] Configuration loads correctly
- [ ] All instances start successfully
- [ ] Each instance responds to queries
- [ ] Instances can be stopped gracefully
- [ ] Error handling works (port conflicts, model not found)
- [ ] UI displays correct status
- [ ] Conversation history maintains correctly
- [ ] Multiple queries work in sequence

## Phase 6: Documentation & Polish (Day 5)

### Step 6.1: Create User Guide
- Document installation steps
- Explain configuration options
- Provide usage examples
- Troubleshooting guide

### Step 6.2: Add Logging
```python
# src/utils/logger.py
import logging
from pathlib import Path

def setup_logger(log_level: str = "INFO"):
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('ollama_manager.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)
```

## Quick Start Commands

### 1. Download Models (Before Running App)
```bash
ollama pull llama3
ollama pull codellama
ollama pull mistral
ollama pull phi
```

### 2. Run the Application
```bash
# Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run the app
python -m src.main
```

### 3. Access the UI
Open browser to: `http://127.0.0.1:7860`

## Troubleshooting Guide

### Issue: Port Already in Use
**Solution**: Change ports in `config.yaml` or kill processes using those ports

### Issue: Model Not Found
**Solution**: Run `ollama pull <model-name>` for each model in config

### Issue: Instance Won't Start
**Solution**: 
1. Check Ollama is installed: `ollama --version`
2. Verify models are downloaded: `ollama list`
3. Check system resources (RAM)
4. Review logs in `ollama_manager.log`

### Issue: Slow Responses
**Solution**:
1. Reduce number of instances
2. Use smaller models
3. Reduce context length in config
4. Ensure GPU acceleration is enabled (if available)

## Future Enhancements

1. **Streaming Responses**: Implement real-time streaming
2. **Model Hot-Swapping**: Change models without restarting instances
3. **Comparison View**: Side-by-side model comparison
4. **Conversation Export**: Save/load conversations
5. **Advanced Metrics**: Token count, response time graphs
6. **Docker Support**: Containerize the application
7. **API Mode**: REST API for programmatic access
8. **Batch Processing**: Process multiple prompts at once

