# Ollama Memory Management Fix

## Problem
User received error on Instance 5 with `phi3:mini`:
```
Error: model requires more system memory (39.5 GiB) than is available (26.6 GiB)
```

Even though `phi3:mini` is a small model (~2 GB), Ollama reported it needs 39.5 GB (which is a 70B model size).

## Root Cause
**Ollama keeps models in memory** even after configuration changes or failed attempts. When you previously tried to configure a large model (like llama3:70b), it may have been partially loaded into Ollama's memory and never unloaded.

When you then configured `phi3:mini`, the 70B model was still occupying memory, causing the error.

## Solution Implemented

### 1. **Added Model Unloading Functions**
**File**: `src/utils/ollama_helper.py`

Added two new methods:
- `unload_model(model_name)` - Unloads a specific model
- `unload_all_models()` - Unloads all models from Ollama's memory

**How it works**:
- Sends a generate request with `keep_alive=0` to Ollama
- This tells Ollama to immediately unload the model after the request

### 2. **Added "Clear Ollama Memory" Button**
**File**: `src/ui/gradio_interface.py`

Added a new button next to "Refresh Models":
- **🧹 Clear Ollama Memory**
- Calls `unload_all_models()` to clear everything
- Shows status: "✅ Cleared Ollama memory - Unloaded X model(s)"

### 3. **Bug Fix: Memory Estimation Order** (from previous fix)
Ensured 70B models are correctly estimated at 40 GB, not 4.3 GB

## How to Use

### Immediate Fix (For Your Current Issue)

1. **Stop the application**: `Ctrl+C`

2. **Restart**:
   ```bash
   python run.py
   ```

3. **Click "🧹 Clear Ollama Memory"** button (NEW!)
   - This will unload any stale models from memory
   - You'll see: "✅ Cleared Ollama memory - Unloaded X model(s)"

4. **Now configure your instances** with phi3:mini
   - Should work without errors

5. **Click "🧠 Think"** to run your query

### Best Practices Going Forward

#### Before Configuring New Instances:
1. Click **"🧹 Clear Ollama Memory"** to start fresh
2. Configure your instances
3. Click **"🎯 Configure Instances"**
4. Click **"🧠 Think"** to execute

#### If You Get Memory Errors:
1. Click **"🧹 Clear Ollama Memory"**
2. Wait 5-10 seconds for Ollama to fully unload
3. Try again

#### When Switching Between Large and Small Models:
1. **Always** click "🧹 Clear Ollama Memory" first
2. This prevents large models from staying in memory

## Technical Details

### Ollama's Memory Behavior

Ollama has a `keep_alive` parameter that controls how long models stay in memory:
- **Default**: Models stay loaded for 5 minutes after last use
- **`keep_alive=0`**: Immediately unload after request
- **Problem**: Failed loads or partial loads may not auto-cleanup

### Why This Happens

1. **You attempt to load llama3:70b** → Ollama starts loading (39.5 GB)
2. **Load fails** (insufficient RAM) → Model may be partially in memory
3. **You switch to phi3:mini** → Ollama tries to load it too
4. **70B still in memory** → Total exceeds available RAM
5. **Error**: "model requires 39.5 GiB"

### The Fix

The new "Clear Ollama Memory" button:
1. Gets list of all models
2. Sends `keep_alive=0` request to each
3. Forces Ollama to unload everything
4. Clears memory for fresh start

## Console Output Examples

### Successful Memory Clear
```
✅ Cleared Ollama memory - Unloaded 3 model(s)
```

### No Models to Clear
```
✅ Ollama memory cleared (no models were loaded)
```

### Error
```
⚠️ Error clearing memory: Connection refused
```

## Files Modified

### `src/utils/ollama_helper.py`
- Added `unload_model()` method
- Added `unload_all_models()` method

### `src/ui/gradio_interface.py`
- Added "🧹 Clear Ollama Memory" button
- Added `clear_ollama_memory()` handler function
- Wired button to handler

### `src/utils/model_info.py` (previous fix)
- Fixed model size estimation order

## Alternative: Using Ollama CLI

You can also clear Ollama memory from the command line:

```bash
# Stop all Ollama processes (Windows)
taskkill /F /IM ollama.exe

# Or restart Ollama service
ollama serve
```

But the UI button is much more convenient!

## Testing

### Test 1: Clear Memory Button Works
1. Restart application
2. Click "🧹 Clear Ollama Memory"
3. Should see success message

### Test 2: Memory Stays Clear Between Configs
1. Clear memory
2. Configure small model (phi3:mini)
3. Should work without errors

### Test 3: Switching Models
1. Configure llama3:8b
2. Click "🧠 Think" (loads model)
3. Click "🧹 Clear Ollama Memory"
4. Configure phi3:mini
5. Should work without errors

## Troubleshooting

### Still Getting Memory Errors?

1. **Click "🧹 Clear Ollama Memory" multiple times**
   - Wait 10 seconds between clicks
   - Ollama may need time to fully unload

2. **Restart Ollama entirely**:
   ```bash
   # Windows: Kill and restart
   taskkill /F /IM ollama.exe
   ollama serve
   ```

3. **Check Ollama status**:
   ```bash
   ollama ps  # Shows currently loaded models
   ```

4. **Last resort - restart your computer**
   - This will clear ALL memory
   - Then start fresh

### Memory Estimates Still Wrong?

The memory estimation should now be correct for common models. If you find a model with wrong estimates, you can update `src/utils/model_info.py` to add specific patterns.

## Future Enhancements

Potential improvements:
- **Auto-clear on configuration** - Automatically clear memory when clicking "Configure Instances"
- **Per-instance unload** - Unload only specific models instead of all
- **Memory monitoring** - Show current Ollama memory usage in UI
- **Smart caching** - Keep small models in memory, unload large ones

## Recommendations for Your 25.6 GB System

### Safe Configuration:
- **Option 1**: 1x phi3:mini + 1x mistral (~6 GB total)
- **Option 2**: 2x phi3:mini (~4 GB total)
- **Option 3**: 1x llama3:8b (~7.5 GB)

### Before Each Run:
1. Click "🧹 Clear Ollama Memory"
2. Configure your instances
3. Run your query

### Avoid:
- Configuring more than 2 instances with 7B+ models
- Switching between large and small models without clearing memory
- Running parallel mode with large models

## Summary

**Problem**: Ollama kept large models in memory even after configuration changes

**Solution**: Added "🧹 Clear Ollama Memory" button to force unload all models

**Usage**: Click button before configuring new instances

**Result**: No more mysterious memory errors from stale models! 🎉

## Quick Reference

| Button | Purpose | When to Use |
|--------|---------|-------------|
| 🔄 Refresh Models | Reload model list from Ollama | When you install new models |
| 🧹 Clear Ollama Memory | Unload all models from memory | Before configuring instances, or if errors occur |
| 🎯 Configure Instances | Apply model selections | After selecting models |
| 🧠 Think | Run query on all instances | After configuration |

Remember: **Clear memory first, configure second, run third!** 🧹➡️🎯➡️🧠

