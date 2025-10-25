# 🚨 Troubleshooting: 77 GB Error

## The Problem

You're seeing this error even with small models:
```
model requires more system memory (77.0 GiB) than is available (14.6 GiB)
```

**77 GB for phi3:mini is WRONG!** phi3:mini should only need ~2-4 GB.

## What This Means

This error suggests one of these issues:

### 1. **Ollama Server Problem** (Most Likely)
- Ollama might be miscalculating memory requirements
- A model might already be loaded and Ollama is counting it multiple times
- The Ollama server might be in a bad state

### 2. **Model Already Loaded**
- The first model loads successfully
- When the second model tries to load, Ollama sees existing memory usage and miscalculates

### 3. **Context Window Not Applied**
- The `num_ctx` parameter isn't being respected
- Ollama is trying to allocate the default (very large) context window

## 🔧 Solutions to Try

### Solution 1: Restart Ollama Server (RECOMMENDED)

**This usually fixes it!**

```bash
# Stop Ollama (in the terminal where it's running)
Ctrl+C

# Wait 5 seconds

# Start it again
ollama serve
```

Then restart Elder Brain:
```bash
python run.py
```

### Solution 2: Use Only ONE Model at a Time

Configure only one instance:
```
Instance 1: phi3:mini
Instance 2: --- None (Skip) ---
Instance 3: --- None (Skip) ---
Instance 4: --- None (Skip) ---
```

**If this works**, the issue is with multiple models simultaneously.

### Solution 3: Try Different Models

Some models might have issues. Try:
```
Instance 1: TinyLlama:latest  (smallest model)
Instance 2: --- None (Skip) ---
```

If TinyLlama works, it's a model-specific issue.

### Solution 4: Check What's Already Loaded

In a terminal:
```bash
# Check running processes
ollama ps

# If models are stuck loaded, restart Ollama server
```

### Solution 5: Use Ollama's Memory Management

Tell Ollama to keep models in memory for less time:

**Before starting Ollama:**
```bash
# Windows (in PowerShell)
$env:OLLAMA_KEEP_ALIVE="1m"
ollama serve

# Linux/Mac
OLLAMA_KEEP_ALIVE=1m ollama serve
```

This unloads models after 1 minute of inactivity.

### Solution 6: Sequential Loading

Try loading models one at a time:
1. Configure Instance 1
2. Click "Configure Instances"
3. Wait for success
4. Then select Instance 2
5. Click "Configure Instances" again

## 🐛 If Nothing Works

### Check Ollama Version
```bash
ollama --version
```

If it's old, update:
```bash
# Download latest from https://ollama.ai
```

### Try Command Line Direct
Test if Ollama works outside Elder Brain:
```bash
ollama run phi3:mini "Hello, how are you?"
```

If this fails, it's an Ollama issue, not Elder Brain.

### Check Model Files
```bash
ollama list
```

If phi3:mini shows weird size (like 77 GB), re-download:
```bash
ollama rm phi3:mini
ollama pull phi3:mini
```

## 📊 What SHOULD Happen

| Model | Expected Memory | Your Error Shows |
|-------|----------------|------------------|
| phi3:mini | ~4 GB | 77 GB ❌ |
| TinyLlama | ~1.5 GB | ? |
| gemma3:4b | ~5 GB | ? |

The 77 GB is clearly wrong!

## 🎯 Recommended Next Steps

1. **Stop Ollama server** (Ctrl+C)
2. **Wait 10 seconds**
3. **Start Ollama**: `ollama serve`
4. **Test single model**: `ollama run phi3:mini "test"`
5. **If that works**, restart Elder Brain
6. **Try ONE instance** first
7. **If success**, add second instance

## 💡 Why 77 GB?

Possible causes:
- **Bug in Ollama**: Miscalculating memory
- **Context overflow**: Trying to allocate huge context despite num_ctx
- **Multiple copies**: Counting same model multiple times
- **Corrupted model**: Model file has wrong metadata

## 📝 What I Changed in Code

I've now set even more aggressive limits:
```python
num_ctx=2048,        # Very small context (was 4096)
num_predict=512,     # Limit response length
repeat_penalty=1.1,  # Standard setting
```

**Restart Elder Brain to apply these changes.**

---

**If this persists, it's likely an Ollama server issue, not Elder Brain!**

Elder Brain v0.1  
Copyright Buttonwood Associates 2025

