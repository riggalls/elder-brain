# Ollama Multi-Instance Manager

A powerful desktop application for managing and querying multiple Ollama AI model instances simultaneously. Run up to 6 different AI models at once and seamlessly switch between them for different tasks.

![Version](https://img.shields.io/badge/version-0.3-blue)
![Python](https://img.shields.io/badge/python-3.11+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## 🎯 Overview

Ollama Multi-Instance Manager allows you to:
- **Run up to 6 Ollama instances** simultaneously, each with a different model
- **Switch between models** instantly for different tasks
- **Manage instances** through an intuitive web interface
- **Maintain separate conversations** with each model
- **Compare model responses** and performance

Perfect for developers, researchers, and AI enthusiasts who need to work with multiple AI models efficiently.

## ✨ Features

### Core Features
- 🚀 **Multi-Instance Management**: Start, stop, and monitor up to 6 Ollama instances
- 🎨 **Web-Based UI**: Clean, modern interface built with Gradio
- 💬 **Conversational Interface**: Chat-style interaction with each model
- 📊 **Status Monitoring**: Real-time status and health checks for all instances
- ⚙️ **Configurable**: Easy YAML-based configuration
- 🔄 **Auto-Start**: Optionally start all instances on launch

### Coming Soon
- 📈 **Performance Metrics**: Response time and token count tracking
- 🔀 **Model Comparison**: Query multiple models simultaneously
- 💾 **Conversation Export**: Save and load conversation history
- 🎛️ **Advanced Parameters**: Fine-tune temperature, context length, and more

## 📋 Prerequisites

### Required
- **Ollama**: [Install Ollama](https://ollama.ai/download)
- **Python**: 3.11 or higher
- **RAM**: 16GB recommended (8GB minimum for 1-2 models)
- **Models**: At least 1-6 models downloaded via Ollama (you can skip instances you don't need)

### Recommended Models
```bash
ollama pull llama3          # General purpose chat
ollama pull codellama       # Code assistance
ollama pull mistral         # Creative writing
ollama pull phi             # Fast responses
ollama pull deepseek-coder  # Advanced coding
ollama pull gemma           # Additional model option
```

## 🚀 Quick Start

### 1. Clone or Create Project Directory
```bash
mkdir ollama-multi-manager
cd ollama-multi-manager
```

### 2. Set Up Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Your Instances
Edit `config.yaml` to specify which models to load:
```yaml
instances:
  - name: "General Assistant"
    model: "llama3"
    port: 11434
    parameters:
      temperature: 0.7
      num_ctx: 4096
  
  # Add up to 5 more instances (6 total)...
  # You can skip instances you don't need to conserve memory
```

### 5. Run the Application
```bash
python -m src.main
```

### 6. Access the Interface
Open your browser to: **http://127.0.0.1:7860**

## 📁 Project Structure

```
ollama-multi-manager/
├── README.md                    # This file
├── REQUIREMENTS.md              # Detailed requirements specification
├── ARCHITECTURE.md              # Technical architecture & design
├── IMPLEMENTATION_ROADMAP.md    # Step-by-step implementation guide
├── requirements.txt             # Python dependencies
├── config.yaml                  # Instance configuration
├── src/
│   ├── main.py                 # Application entry point
│   ├── config/
│   │   ├── loader.py           # Configuration file parser
│   │   └── models.py           # Configuration data models
│   ├── core/
│   │   ├── instance.py         # Ollama instance wrapper
│   │   ├── manager.py          # Instance lifecycle manager
│   │   └── router.py           # Query routing logic
│   ├── ui/
│   │   └── gradio_app.py       # Gradio web interface
│   └── utils/
│       ├── process.py          # Process management utilities
│       └── logger.py           # Logging configuration
├── tests/
│   └── test_*.py               # Unit tests
└── data/
    └── conversations/          # Saved conversation history
```

## ⚙️ Configuration

### Basic Configuration (`config.yaml`)

```yaml
instances:
  - name: "Your Instance Name"
    model: "model-name"          # Must match `ollama list`
    port: 11434                  # Unique port for this instance
    parameters:
      temperature: 0.7           # 0.0 (focused) to 1.0 (creative)
      num_ctx: 4096             # Context window size

settings:
  ollama_binary: "ollama"        # Path to Ollama binary
  auto_start: true               # Start instances on launch
  save_conversations: true       # Save conversation history
  conversation_history_length: 50
  startup_timeout: 60            # Seconds to wait for startup
  health_check_interval: 30      # Seconds between health checks
  log_level: "INFO"             # Logging verbosity
```

### Model Parameters

| Parameter | Description | Range | Default |
|-----------|-------------|-------|---------|
| `temperature` | Creativity/randomness | 0.0 - 1.0 | 0.7 |
| `num_ctx` | Context window size | 512 - 8192+ | 4096 |
| `top_p` | Nucleus sampling | 0.0 - 1.0 | 0.9 |
| `top_k` | Top-k sampling | 1 - 100 | 40 |
| `repeat_penalty` | Repetition penalty | 1.0 - 2.0 | 1.1 |

## 💡 Usage Examples

### Example 1: Code Assistance
1. Select "Code Helper (codellama)" from the dropdown
2. Ask: "Write a Python function to calculate Fibonacci numbers"
3. Get code-optimized response with lower temperature

### Example 2: Creative Writing
1. Select "Creative Writer (mistral)" from the dropdown
2. Ask: "Write a short story about a time traveler"
3. Get creative response with higher temperature

### Example 3: Quick Q&A
1. Select "Quick Answers (phi)" from the dropdown
2. Ask: "What is machine learning?"
3. Get fast, concise response from smaller model

## 🔧 Troubleshooting

### Problem: "Port already in use"
**Solution:**
```bash
# Find and kill process on port (Windows)
netstat -ano | findstr :11434
taskkill /PID <PID> /F

# Find and kill process on port (macOS/Linux)
lsof -ti:11434 | xargs kill -9
```

### Problem: "Model not found"
**Solution:**
```bash
# List available models
ollama list

# Pull missing model
ollama pull llama3
```

### Problem: "Instance failed to start"
**Solution:**
1. Check Ollama is installed: `ollama --version`
2. Verify sufficient RAM (each model needs 4-8GB)
3. Check logs in `ollama_manager.log`
4. Try starting instances manually: `OLLAMA_HOST=127.0.0.1:11434 ollama serve`

### Problem: "Out of memory"
**Solution:**
- Reduce number of instances (use 1-2 instead of 6 by selecting "--- None (Skip) ---")
- Use smaller models (phi, tinyllama)
- Reduce `num_ctx` in configuration
- Close other applications

## 📚 Documentation

- **[REQUIREMENTS.md](REQUIREMENTS.md)**: Complete requirements specification
- **[ARCHITECTURE.md](ARCHITECTURE.md)**: Technical architecture and design decisions
- **[IMPLEMENTATION_ROADMAP.md](IMPLEMENTATION_ROADMAP.md)**: Step-by-step implementation guide

## 🛠️ Development

### Running Tests
```bash
pytest tests/
```

### Development Mode
```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run with auto-reload (if using FastAPI instead)
uvicorn src.main:app --reload
```

### Code Style
```bash
# Format code
black src/ tests/

# Check linting
pylint src/

# Type checking
mypy src/
```

## 🗺️ Roadmap

### Version 0.2 (Current)
- ✅ Multi-instance management (up to 6 instances)
- ✅ Web-based UI
- ✅ Basic configuration
- ✅ Memory estimation and warnings
- ✅ Instance skipping to conserve memory

### Version 0.3 (Planned)
- [ ] Streaming responses
- [ ] Side-by-side model comparison
- [ ] Performance metrics dashboard
- [ ] Conversation export/import

### Version 2.0 (Future)
- [ ] Model hot-swapping
- [ ] REST API for programmatic access
- [ ] Docker support
- [ ] Advanced resource monitoring
- [ ] Custom model parameters per query

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai/) for the excellent LLM runtime
- [Gradio](https://gradio.app/) for the easy-to-use UI framework
- The open-source AI community

## 📧 Contact & Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/ollama-multi-manager/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/ollama-multi-manager/discussions)

## ⚠️ System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **RAM** | 8GB | 16GB+ |
| **CPU** | 4 cores | 8+ cores |
| **GPU** | None | NVIDIA/AMD GPU |
| **Disk** | 20GB | 50GB+ (for models) |
| **OS** | Windows 10, macOS 11, Linux | Latest version |

## 🎓 Learning Resources

### For Ollama
- [Ollama Documentation](https://github.com/ollama/ollama/blob/main/docs/api.md)
- [Ollama Model Library](https://ollama.ai/library)
- [Ollama GitHub](https://github.com/ollama/ollama)

### For AI/LLM Concepts
- Understanding temperature and sampling
- Context windows and token limits
- Model comparison and selection

---

**Built with ❤️ for the AI community**

*Start managing your AI models like a pro!*

