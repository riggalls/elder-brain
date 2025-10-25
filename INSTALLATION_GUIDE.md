# 📦 Installation Guide - Elder Brain Phase 1

## Prerequisites

### 1. Ollama
```bash
# Download and install from: https://ollama.ai
# Or use package manager:

# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.com/install.sh | sh

# Windows
# Download installer from https://ollama.ai/download
```

### 2. Python 3.11+
```bash
# Check version
python --version

# Should show 3.11 or higher
```

### 3. Git (optional, for version control)
```bash
git --version
```

## Installation Steps

### Step 1: Install Ollama Models

```bash
# Start Ollama server (keep this running)
ollama serve

# In a new terminal, pull models (choose 2-4)
ollama pull llama3        # ~4.7GB - General purpose, good quality
ollama pull phi           # ~1.6GB - Small & fast
ollama pull mistral       # ~4.1GB - High quality
ollama pull codellama     # ~3.8GB - Code specialized

# Verify installation
ollama list
```

**Tip**: Start with `llama3` and `phi` for a good mix of quality and speed.

### Step 2: Set Up Elder Brain

#### Option A: Without Virtual Environment (Simpler)

```bash
# Navigate to project directory
cd "Elder Brain"

# Install dependencies
pip install -r requirements.txt
```

#### Option B: With Virtual Environment (Recommended)

```bash
# Navigate to project directory
cd "Elder Brain"

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Verify Installation

```bash
# Check key packages are installed
pip list | grep langchain
pip list | grep gradio

# You should see:
# langchain
# langchain-core
# langchain-ollama
# gradio
```

## Running Elder Brain

### Quick Start

```bash
# Make sure Ollama is running first!
# (In another terminal: ollama serve)

# Run Elder Brain
python run.py
```

### Expected Output

```
============================================================
🧠 Elder Brain - LangChain Ollama Tournament Stack
============================================================

Checking Ollama server connection...
✅ Ollama server is running
✅ Found 4 available model(s)
   Models: llama3, phi, mistral, codellama

============================================================
Starting Gradio interface...
============================================================

Running on local URL:  http://127.0.0.1:7860

To create a public link, set `share=True` in `launch()`.
```

### Access the Interface

Open your browser to: **http://127.0.0.1:7860**

## First Use

1. **Load Models**
   - Click "🔄 Load Available Models" button
   - Dropdowns will populate with your installed models

2. **Configure Instances**
   - Select a model for each instance (e.g., Instance 1: llama3, Instance 2: phi)
   - You don't need to configure all 4 - pick 2-4
   - Click "🎯 Configure Instances"
   - Wait for ✅ status indicators

3. **Ask a Question**
   - Enter prompt: "Explain quantum computing in simple terms"
   - Click "🧠 Think"
   - Wait for responses (10-30 seconds for first query)

4. **Compare Responses**
   - See all responses side-by-side
   - Compare quality and latency
   - Notice differences between models

## Troubleshooting

### ❌ "Cannot connect to Ollama server"

**Cause**: Ollama server not running

**Solution**:
```bash
# Start Ollama in a separate terminal
ollama serve
```

Keep this terminal open while using Elder Brain.

### ❌ "No models found"

**Cause**: No models downloaded

**Solution**:
```bash
# Pull at least one model
ollama pull llama3

# Verify
ollama list
```

### ❌ "ModuleNotFoundError: No module named 'langchain'"

**Cause**: Dependencies not installed

**Solution**:
```bash
# Ensure you're in the project directory
cd "Elder Brain"

# Install dependencies
pip install -r requirements.txt

# If using virtual environment, make sure it's activated
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
```

### ❌ "Address already in use" (Port 7860)

**Cause**: Another application using port 7860

**Solution**: Edit `src/main.py`:
```python
ui.launch(
    server_port=7861,  # Change to different port
    ...
)
```

### ⚠️ Slow First Response

**This is normal!**
- First query to each model loads it into memory (~10-30 seconds)
- Subsequent queries are much faster
- Smaller models (phi) load faster than larger ones (llama3)

### ⚠️ Out of Memory

**Cause**: Too many/large models for your RAM

**Solutions**:
1. Use fewer instances (configure only 2 instead of 4)
2. Use smaller models (phi instead of llama3)
3. Close other applications
4. Restart computer to free RAM

**RAM Requirements**:
- Minimum: 8GB (can run 1-2 small models)
- Recommended: 16GB (can run 2-3 medium models)
- Ideal: 32GB+ (can run 4 models comfortably)

## Updating

### Update Elder Brain Code
```bash
# If using git
git pull

# Reinstall dependencies (if requirements changed)
pip install -r requirements.txt --upgrade
```

### Update Ollama Models
```bash
# Pull latest version of a model
ollama pull llama3

# Remove old model versions (optional)
ollama rm llama3:old-version
```

### Update Python Packages
```bash
# Update all dependencies
pip install -r requirements.txt --upgrade
```

## Uninstallation

### Remove Virtual Environment
```bash
# Deactivate if active
deactivate

# Remove directory
# Windows:
rmdir /s venv

# macOS/Linux:
rm -rf venv
```

### Remove Ollama Models
```bash
# List models
ollama list

# Remove specific models
ollama rm llama3
ollama rm phi
```

### Remove Ollama (if desired)
```bash
# macOS
brew uninstall ollama

# Linux
sudo rm -rf /usr/local/bin/ollama
sudo rm -rf ~/.ollama

# Windows
# Use Windows "Add or Remove Programs"
```

## System Requirements

### Minimum
- **OS**: Windows 10+, macOS 11+, Linux
- **Python**: 3.11+
- **RAM**: 8GB (for 1-2 small models)
- **Disk**: 10GB free (for models)
- **CPU**: Modern multi-core processor

### Recommended
- **OS**: Windows 11, macOS 12+, Ubuntu 22.04+
- **Python**: 3.12+
- **RAM**: 16GB
- **Disk**: 20GB free
- **CPU**: 8+ cores
- **GPU**: NVIDIA GPU with CUDA (optional, for faster inference)

## Next Steps

After installation:
1. ✅ Read `START_HERE.md` for usage guide
2. ✅ Read `PHASE1_README.md` for detailed documentation
3. ✅ Experiment with different models
4. ✅ Try various prompts (coding, creative, factual)
5. ✅ Compare model responses and latencies

## Getting Help

If you encounter issues:
1. Check this troubleshooting section
2. Verify Ollama is running: `ollama list`
3. Check terminal output for error messages
4. Ensure all dependencies installed: `pip list`

## Support Resources

- **Ollama Documentation**: https://ollama.ai/docs
- **LangChain Documentation**: https://python.langchain.com/docs
- **Gradio Documentation**: https://gradio.app/docs

---

**Happy Model Comparing! 🚀**

---

Elder Brain v0.1  
Copyright Buttonwood Associates 2025



