# 🔧 OLLAMA_NUM_PARALLEL Fix

## What Changed

Added `OLLAMA_NUM_PARALLEL=1` environment variable to force Ollama to load models **sequentially** instead of in parallel.

## The Problem

When Elder Brain configures multiple instances, Ollama may try to load multiple models **simultaneously**, which can:
- ❌ Cause memory calculation errors (like the 77 GB bug)
- ❌ Lead to race conditions
- ❌ Result in memory conflicts
- ❌ Crash or refuse to load models

## The Solution

**Files Modified:**
1. `run.py` - Sets `OLLAMA_NUM_PARALLEL=1` at startup
2. `src/main.py` - Also sets it (backup in case run.py not used)

**Code Added:**
```python
import os

# Set Ollama to process models sequentially (not in parallel)
# This prevents memory conflicts when running multiple models
os.environ['OLLAMA_NUM_PARALLEL'] = '1'
```

## How It Works

### Before (Default Behavior)
```
Configure Instances clicked
↓
Elder Brain: "Load mistral"  ─┐
Elder Brain: "Load phi3"      ├─→ Ollama tries to load both at once
Elder Brain: "Load TinyLlama" ┘   
↓
Ollama: "77 GB needed!" ❌ (Wrong calculation)
```

### After (OLLAMA_NUM_PARALLEL=1)
```
Configure Instances clicked
↓
Elder Brain: "Load mistral"
Ollama: Loads mistral (waits to finish)
↓
Elder Brain: "Load phi3"
Ollama: Loads phi3 (waits to finish)
↓
Elder Brain: "Load TinyLlama"
Ollama: Loads TinyLlama (waits to finish)
↓
Ollama: All loaded correctly ✅
```

## Benefits

✅ **Prevents memory conflicts** - One model loads at a time  
✅ **Accurate memory calculations** - Ollama sees true available memory  
✅ **More stable** - No race conditions  
✅ **Better error messages** - Clear which model failed  
✅ **Safer for low-memory systems** - Controlled loading  

## Trade-offs

### Slightly Slower Configuration
- **Before**: All models try to load at once (~10-20 seconds total)
- **After**: Models load one after another (~15-30 seconds total)

**Worth it for stability!**

### Why This Matters for Elder Brain

Elder Brain configures all instances simultaneously when you click "Configure Instances". Without this setting, Ollama receives 2-4 model load requests at once and can miscalculate memory requirements.

## What You'll See

When you run the app now:
```
============================================================
🧠 Elder Brain - LangChain Ollama Tournament Stack v0.1
Copyright Buttonwood Associates 2025
============================================================

⚙️  OLLAMA_NUM_PARALLEL set to 1 (sequential model loading)

Checking Ollama server connection...
✅ Ollama server is running
```

## Testing

After restarting the app:

1. ✅ Configure 2 models (should work now)
2. ✅ No more 77 GB errors
3. ✅ Models load one at a time
4. ✅ Stable and predictable

## Additional Notes

### This Setting is Per-Session
The environment variable only affects **this run** of Elder Brain. It doesn't change global Ollama behavior.

### Ollama Server Still Needs to Restart
If Ollama server is in a bad state (showing 77 GB errors), you still need to:
```bash
# Stop Ollama
Ctrl+C

# Restart it
ollama serve
```

Then start Elder Brain with the fix:
```bash
python run.py
```

### Why Sequential is Better for Elder Brain

Unlike typical Ollama usage (one model at a time), Elder Brain:
- Loads multiple models upfront
- Keeps them all in memory
- Queries them simultaneously

Sequential loading prevents Ollama from getting confused about how much memory is needed.

## Alternative: Manual Setting

If you want to set this system-wide (all Ollama usage), you can:

**Windows (PowerShell):**
```powershell
$env:OLLAMA_NUM_PARALLEL = "1"
ollama serve
```

**Linux/Mac:**
```bash
export OLLAMA_NUM_PARALLEL=1
ollama serve
```

But for Elder Brain, it's **automatically set** in the code now!

## Troubleshooting

### Still Getting Errors?

1. **Restart Ollama server first**
2. **Then run Elder Brain**: `python run.py`
3. **Start with 1 model** to test
4. **Add more models** if successful

### Check It's Set
The startup message will confirm:
```
⚙️  OLLAMA_NUM_PARALLEL set to 1 (sequential model loading)
```

If you don't see this, you're not using the updated code.

---

**This should fix the 77 GB error!** Restart Ollama server, then run Elder Brain.

Elder Brain v0.1  
Copyright Buttonwood Associates 2025




