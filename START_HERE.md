# 🧠 Elder Brain - Quick Start Guide

## Phase 1: Tournament Stack - Get Running in 5 Minutes!

### Step 1: Prerequisites Check ✓

Open a terminal and verify:

```bash
# Check Ollama is installed
ollama --version

# Check Python version (need 3.11+)
python --version
```

### Step 2: Start Ollama Server

```bash
# Start the Ollama server
ollama serve
```

⚠️ **Important**: Leave this terminal window open! Ollama must keep running.

### Step 3: Pull Models

Open a **new terminal** and download some models:

```bash
# Download models (choose 2-4 models, each ~2-8GB)
ollama pull llama3       # General purpose, ~4GB
ollama pull phi          # Fast & small, ~1.5GB
ollama pull mistral      # Good quality, ~4GB
ollama pull codellama    # For code, ~4GB

# Verify they downloaded
ollama list
```

### Step 4: Install Elder Brain

In the **project directory**:

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 5: Run Elder Brain!

```bash
python run.py
```

You should see:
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
```

### Step 6: Use the Interface

1. Open browser to: **http://127.0.0.1:7860**

2. Click **"🔄 Load Available Models"**

3. Select models from dropdowns (e.g., llama3, phi, mistral, codellama)

4. Click **"🎯 Configure Instances"**

5. Wait for ✅ status indicators

6. Type a question: *"Explain quantum computing in simple terms"*

7. Click **"🧠 Think"**

8. Watch all 4 models respond simultaneously!

## Troubleshooting

### ❌ "Cannot connect to Ollama server"
**Fix**: Make sure `ollama serve` is running in another terminal

### ❌ "No models found"
**Fix**: Pull models with `ollama pull llama3` etc.

### ⚠️ Responses are slow
**Fix**: 
- Use smaller models like `phi` or `tinyllama`
- Configure fewer instances (you don't need all 4)
- Close other applications to free up RAM

### 💻 Port 7860 in use
**Fix**: Edit `src/main.py` and change `server_port=7860` to another port like `7861`

## What You Can Do

### Compare Model Personalities
Try: *"Write a haiku about AI"*
- See how different models handle creative tasks

### Test Technical Knowledge
Try: *"Explain Python decorators with examples"*
- Compare code generation across models

### Evaluate Response Speed
- Check latency metrics to see which model is fastest
- Smaller models (phi) are usually faster but less capable
- Larger models (llama3) are slower but more comprehensive

### Mix and Match
- Use the same model 4 times to see response variation
- Use different models to compare quality
- Leave some instances unconfigured (only use 2-3)

## Tips for Best Results

1. **Start Small**: Configure 1-2 instances first, then add more
2. **Choose Wisely**: Mix fast (phi) and capable (llama3) models
3. **Be Patient**: First query to each model can be slow (loading)
4. **Experiment**: Try different combinations of models
5. **Monitor RAM**: Each model uses 2-8GB of RAM

## Next: Learn More

- Read `PHASE1_README.md` for detailed documentation
- Check `REQUIREMENTS.md` for technical specifications
- See `ARCHITECTURE.md` for system design

## Need Help?

Check that:
1. ✅ Ollama server is running (`ollama serve`)
2. ✅ Models are downloaded (`ollama list`)
3. ✅ Virtual environment is activated
4. ✅ Dependencies are installed (`pip list | grep langchain`)

---

**Enjoy comparing LLM responses! 🚀**

---

Elder Brain v0.1  
Copyright Buttonwood Associates 2025



