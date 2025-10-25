# Quick Start Guide - Ollama Multi-Instance Manager

## 🚀 Get Running in 5 Minutes

### Step 1: Install Ollama (if not already installed)

**Windows:**
```powershell
# Download from https://ollama.ai/download
# Run the installer
```

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### Step 2: Download Models

```bash
# Download 4 different models (this may take a while)
ollama pull llama3          # ~4.7GB - General chat
ollama pull codellama       # ~3.8GB - Code assistance  
ollama pull mistral         # ~4.1GB - Creative writing
ollama pull phi             # ~1.6GB - Fast responses

# Verify models are downloaded
ollama list
```

### Step 3: Set Up Project

```bash
# Create and enter project directory
mkdir ollama-multi-manager
cd ollama-multi-manager

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Create requirements.txt
# (See requirements.txt content below)

# Install dependencies
pip install -r requirements.txt
```

**requirements.txt:**
```
requests>=2.31.0
pyyaml>=6.0.1
psutil>=5.9.5
gradio>=4.0.0
python-dotenv>=1.0.0
rich>=13.6.0
pytest>=7.4.3
```

### Step 4: Create Configuration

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

### Step 5: Follow Implementation Roadmap

The complete implementation is detailed in `IMPLEMENTATION_ROADMAP.md`. Follow these phases:

1. **Phase 1**: Project setup & configuration (copy code from roadmap)
2. **Phase 2**: Configuration management
3. **Phase 3**: Core instance management
4. **Phase 4**: User interface
5. **Phase 5**: Testing

Or simply copy the code examples from the roadmap - they're complete and ready to use!

### Step 6: Run the Application

```bash
python -m src.main
```

### Step 7: Access the Web Interface

Open your browser to: **http://127.0.0.1:7860**

## 🎯 First Time Usage

1. **Wait for Instances to Start**: Takes 30-60 seconds
2. **Check Status Panel**: All instances should show green ✅
3. **Select an Instance**: Use the dropdown menu
4. **Ask a Question**: Type in the text box and click "Send"
5. **View Response**: See the AI's answer in the chat window

## 📝 Quick Tips

### Model Selection Guide

| Task | Recommended Model | Why |
|------|------------------|-----|
| General conversation | llama3 | Well-rounded, accurate |
| Coding help | codellama | Optimized for code |
| Creative writing | mistral | High creativity |
| Quick answers | phi | Fast, lightweight |

### Temperature Settings

- **0.0 - 0.3**: Focused, deterministic (good for code, facts)
- **0.4 - 0.7**: Balanced (good for general chat)
- **0.8 - 1.0**: Creative, varied (good for writing)

### Common Commands

```bash
# Check Ollama version
ollama --version

# List installed models
ollama list

# Test a model manually
ollama run llama3 "Hello!"

# Check what's using a port (Windows)
netstat -ano | findstr :11434

# Check what's using a port (macOS/Linux)
lsof -i :11434

# Stop all Python processes (if needed)
# Windows: Ctrl+C in terminal
# macOS/Linux: Ctrl+C or kill -9 $(pgrep python)
```

## ⚠️ Troubleshooting

### "Port already in use"
```bash
# Change ports in config.yaml to different numbers
# Or kill the process using that port
```

### "Model not found"
```bash
# Make sure model name in config.yaml matches exactly
ollama list  # Check exact names
```

### "Out of memory"
```bash
# Use fewer instances (2-3 instead of 4)
# Use smaller models (phi, tinyllama)
# Reduce num_ctx in config.yaml
```

### "Ollama command not found"
```bash
# Verify Ollama is installed
ollama --version

# Add Ollama to PATH if needed
# Windows: Add C:\Users\YourName\AppData\Local\Programs\Ollama to PATH
# macOS/Linux: Usually installed to /usr/local/bin
```

## 🔄 Next Steps

1. **Read ARCHITECTURE.md**: Understand the system design
2. **Read IMPLEMENTATION_ROADMAP.md**: Get implementation details
3. **Read REQUIREMENTS.md**: See all features and requirements
4. **Experiment**: Try different models and parameters
5. **Customize**: Modify config.yaml for your use case

## 📞 Need Help?

- Check the full **IMPLEMENTATION_ROADMAP.md** for detailed code
- Review **ARCHITECTURE.md** for design decisions
- See **REQUIREMENTS.md** for feature specifications
- Look at **README.md** for comprehensive documentation

---

**You're ready to go! 🎉**

Start with the implementation roadmap and build your multi-instance manager step by step.

