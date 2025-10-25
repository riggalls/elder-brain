# Elder Brain - Error Fixes

## Error 1: "model requires 77.0 GiB memory" ❌

### The Problem
Error message:
```
model requires more system memory (77.0 GiB) than is available (13.1 GiB)
```

### Root Cause
Your system has an environment variable set:
```
OLLAMA_NUM_PARALLEL=50
```

This tells Ollama to pre-allocate memory for **50 concurrent requests**, resulting in:
- 50 × ~1.5 GB per request = **77 GB memory allocation**
- Completely overrides the `num_ctx=2048` setting in the code
- Makes even small models like phi3:mini fail to load

### The Fix ✅

**Already Applied in `run.py` (line 9):**
```python
os.environ['OLLAMA_NUM_PARALLEL'] = '1'
```

This overrides the system variable when you run Elder Brain.

### Additional Recommendation
**Permanently remove the environment variable:**

1. Press `Win + X` → Select "System"
2. Click "Advanced system settings"
3. Click "Environment Variables"
4. Find `OLLAMA_NUM_PARALLEL` in User or System variables
5. **Delete it** (it's not needed for desktop use)
6. Restart your terminal

### Verification
After fixing, verify it's gone:
```cmd
set | findstr OLLAMA_NUM_PARALLEL
```
Should return nothing or show `OLLAMA_NUM_PARALLEL=1`

---

## Error 2: "Event loop is closed" ❌

### The Problem
Error message:
```
Event loop is closed
```

### Root Cause
The original code in `tournament_manager.py` used:
```python
return asyncio.run(self.query_all_instances(prompt))
```

`asyncio.run()` creates a NEW event loop, runs the code, then **CLOSES** the loop. On Windows and with Gradio:
- First click works fine
- Second click fails because the loop is closed
- This is a known asyncio + Windows + Gradio compatibility issue

### The Fix ✅

**Updated in `src/core/tournament_manager.py` (lines 269-293):**
```python
def query_all_instances_sync(self, prompt: str) -> List[InstanceResponse]:
    """
    Synchronous wrapper for async query_all_instances.
    Windows/Gradio compatible - handles event loop properly.
    """
    try:
        # Try to get the existing event loop
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            # If closed, create a new one
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
    except RuntimeError:
        # No event loop exists, create one
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    # Run the async function in the event loop
    return loop.run_until_complete(self.query_all_instances(prompt))
```

This approach:
- ✅ Reuses existing event loop if available
- ✅ Creates a new one only if needed or closed
- ✅ Works with Windows + Gradio
- ✅ Allows multiple "Think" button clicks

---

## Summary of Fixes Applied

| Error | File | Status |
|-------|------|--------|
| 77 GB memory | `run.py` line 9 | ✅ Already fixed |
| Event loop closed | `src/core/tournament_manager.py` lines 269-293 | ✅ **Just fixed** |

---

## Testing the Fixes

### 1. Restart Everything
```cmd
# Stop Ollama if running
taskkill /F /IM ollama.exe

# Unload any models
ollama ps
# (Should show nothing)

# Start Ollama fresh
ollama serve
```

### 2. Run Elder Brain
```cmd
python run.py
```

### 3. Test Configuration
1. Configure 2 instances (e.g., `llama3` and `phi3:mini`)
2. Click "Configure Instances"
3. Should see: ✅ Success messages

### 4. Test Multiple Queries
1. Enter a prompt: "What is Python?"
2. Click "Think" → Should work
3. Click "Think" again → **Should still work** (no "Event loop is closed")
4. Click "Think" a third time → **Should still work**

---

## Expected Memory Usage

With fixes applied:

| Configuration | Memory Used | Status on 13 GB RAM |
|--------------|-------------|-------------------|
| 1 instance (llama3) | ~4.7 GB | ✅ Plenty of room |
| 2 instances (llama3 + phi3) | ~6.9 GB | ✅ Comfortable |
| 2 instances (llama3 + gemma3:4b) | ~8 GB | ✅ Should work |
| 3 instances (small models) | ~10 GB | ⚠️ Tight but possible |
| 4 instances | ~14+ GB | ❌ May swap/fail |

---

## What Changed

### `run.py` - No changes needed
Already had the OLLAMA_NUM_PARALLEL override.

### `src/core/tournament_manager.py` - Event loop fix
Changed `query_all_instances_sync` method to properly handle Windows/Gradio event loops.

---

## If Problems Persist

1. **Still getting 77 GB error:**
   - Check environment variable: `set | findstr OLLAMA`
   - Manually restart Ollama: `taskkill /F /IM ollama.exe` then `ollama serve`
   - Run `run.py` not `src/main.py` directly

2. **Still getting event loop error:**
   - Restart Python/terminal
   - Clear `__pycache__`: `del /S /Q src\__pycache__`
   - Verify changes saved in `tournament_manager.py`

3. **Memory still too high:**
   - Use smaller models (TinyLlama, phi3:mini)
   - Configure only 2 instances instead of 4
   - Check `ollama ps` to see what's actually loaded

---

**Both errors should now be resolved! 🎉**

Run the tests above to confirm everything works.


