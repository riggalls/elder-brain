# Proactive RAM Check Feature

**Added:** November 17, 2025  
**Version:** 0.4.1  

## Overview

Elder Brain now proactively checks if Ollama can load each selected model **before** you click "Think". If a model requires more RAM than is available, you'll see a clear warning in the Instance Status section.

## The Problem This Solves

Previously, you would:
1. Configure instances with models
2. Click "🧠 Think"
3. Get a 500 error: "model requires more system memory (X GiB) than is available (Y GiB)"
4. Have to reconfigure and try again

Now, you get warned **immediately** during configuration!

## How It Works

### When You Click "🎯 Configure Instances"

For each selected model, Elder Brain:

1. **Test Loads** the model with a minimal generation request
2. **Detects** if Ollama returns a memory error (500 status)
3. **Extracts** the exact memory requirements from the error message
4. **Displays** a warning in the Instance Status box

### Example Warnings

#### ✅ Model Can Load
```
✅ Instance 1: mistral:latest - Ready
```

#### ⚠️ Model Cannot Load (Insufficient RAM)
```
⚠️ Instance 1: llama3.2:latest - MEMORY WARNING
   Needs 23.7 GB, only 21.2 GB available
   Will fail when you click 'Think'!
```

#### ⚪ Not Configured
```
⚪ Instance 2: Not configured (no model selected)
```

## What You'll See

### Console Output

When you click "Configure Instances", the console shows:

```
🔍 Checking if llama3.2:latest can be loaded by Ollama...
⚠️  llama3.2:latest cannot load: needs 23.7 GB, only 21.2 GB available

🔍 Checking if mistral:latest can be loaded by Ollama...
✅ mistral:latest can be loaded
```

### UI Status Boxes

Each instance's status box (now 3 lines tall) displays:
- ✅ Green checkmark if model can load
- ⚠️ Yellow warning with specific memory details if it cannot
- ⚪ White circle if not configured

### Overall Configuration Status

The main status line also warns you:

```
⚠️ 2 instance(s) configured (~30 GB). 
WARNING: 1 model(s) cannot load due to insufficient memory! 
Check status messages above. Close other apps or select smaller models.
```

## Technical Implementation

### New Method: `OllamaHelper.check_model_can_load()`

```python
def check_model_can_load(self, model_name: str, num_ctx: int = 2048) -> Dict[str, Any]:
    """
    Check if Ollama can load a model with the specified context size.
    
    Returns:
        Dictionary with:
            - 'can_load': bool - Whether the model can be loaded
            - 'error': str or None - Error message if it cannot load
            - 'required_gb': float or None - Required memory in GB
            - 'available_gb': float or None - Available memory in GB
    """
```

### How It Tests

The method:
1. Sends a minimal `POST /api/generate` request to Ollama
2. Requests only 1 token generation (`num_predict: 1`)
3. Uses `keep_alive: 0` to unload immediately
4. Catches 500 errors and parses memory requirements using regex
5. Times out after 30 seconds (assumes success if loading is slow)

### Memory Requirement Parsing

Uses regex to extract values from Ollama error messages:

```
Error: "model requires more system memory (29.0 GiB) than is available (25.4 GiB)"

Extracted:
- required_gb: 29.0
- available_gb: 25.4
```

### Integration Points

**Modified Files:**
- `src/utils/ollama_helper.py` - Added `check_model_can_load()` method
- `src/ui/gradio_interface.py` - Added checks in `configure_instances_handler()`
- All 6 instance status boxes increased from 1 line to 3 lines

## User Workflow

### Old Workflow (Before This Feature)
1. Select models
2. Configure instances
3. ✅ "Configured successfully"
4. Click "Think"
5. ❌ ERROR: Insufficient memory
6. Frustrated, try different models
7. Repeat...

### New Workflow (With This Feature)
1. Select models
2. Click "Configure Instances"
3. ⚠️ **Immediate warning: "Instance 1: MEMORY WARNING - Needs 23.7 GB, only 21.2 GB available"**
4. **Before clicking "Think"**, you know there's a problem
5. Close other apps or select a smaller model
6. Reconfigure
7. ✅ All clear! Now click "Think" with confidence

## Benefits

### For Users

1. **No More Surprises** - Know immediately if models won't work
2. **Save Time** - Don't waste time clicking "Think" for models that can't load
3. **Clear Guidance** - Exact memory numbers help you decide what to close or change
4. **Better Decision Making** - Choose models that actually fit in your RAM

### For System

1. **Fewer Failed Requests** - Don't attempt to load models that will fail
2. **Better UX** - Proactive warnings vs reactive errors
3. **Clearer Feedback** - Specific memory values vs generic errors

## What Triggers a Warning

A model will show a memory warning if:

1. **Ollama Returns 500 Error** - Server explicitly rejects the model
2. **Error Contains "system memory"** - It's specifically a RAM issue
3. **Available RAM < Required RAM** - Not enough memory for the model

### Common Causes

- **Large Context Windows** - Models like `llama3.2:latest` (131K context)
- **Large Parameter Counts** - 70B+ models
- **Other Apps Using RAM** - Chrome, Cursor, etc. consuming memory
- **Multiple Models Selected** - Even in sequential mode, each needs to fit

## Solutions When You See Warnings

### Option 1: Close Other Applications
```
Close Chrome, Discord, etc. to free 2-4 GB
```

### Option 2: Select Smaller Models
```
Instead of: llama3.2:latest (needs 24 GB)
Try: mistral:latest (needs 8 GB)
```

### Option 3: Use Fewer Instances
```
Configure only 1-2 instances instead of 3-4
```

### Option 4: Clear Ollama Memory
```
Click "🧹 Clear Ollama Memory" button
Frees models stuck in memory from previous runs
```

## Performance Impact

### Minimal Overhead

- **Check Time:** ~1-3 seconds per model
- **Network:** One small API request per model
- **Memory:** Model loads briefly, then unloads immediately
- **Total:** ~5-10 seconds for 3-4 models (happens during configuration)

### Worth It?

**Yes!** The 5-10 second check saves you from:
- Waiting 30+ seconds for "Think" to fail
- Trial-and-error reconfiguration cycles
- Frustration and confusion

## Edge Cases Handled

### Case 1: Model Loads Slowly
- **Behavior:** Request times out after 30 seconds
- **Assumption:** If it's loading (not erroring), it can probably run
- **Result:** Status shows ✅ "Ready"

### Case 2: Network Error
- **Behavior:** Connection fails
- **Result:** Shows ⚠️ "Connection error: [details]"

### Case 3: Model Not Found
- **Behavior:** Ollama returns 404
- **Result:** Shows ❌ "Configuration failed"

### Case 4: Model Already Loaded
- **Behavior:** Ollama returns success immediately
- **Result:** Shows ✅ "Ready"

## Future Enhancements (Possible)

- [ ] Cache check results (don't re-check same model)
- [ ] Show estimated load time
- [ ] Suggest alternative models that will fit
- [ ] "Free up RAM" button to close background apps
- [ ] Pre-check before showing model list
- [ ] Warning icon next to models in dropdown

## Configuration Options

### Adjust Check Timeout

The default timeout is 30 seconds. To change it, modify:

```python
# In src/utils/ollama_helper.py, line ~159
timeout=30  # Increase if models load slowly
```

### Adjust Context Size

The check uses `num_ctx=2048` (same as tournament instances). To change:

```python
# In src/ui/gradio_interface.py, line ~263
check_result = self.ollama_helper.check_model_can_load(model, num_ctx=2048)
```

### Disable Checks (Not Recommended)

To skip checks and revert to old behavior:

```python
# Comment out lines 258-272 in src/ui/gradio_interface.py
# model_check_results = {}
# for inst_id, model in model_selections.items():
#     ... (entire check block)
```

## Example Scenarios

### Scenario 1: Sufficient RAM

**System:** 32 GB RAM, 20 GB available  
**Selected:** `mistral:latest` (needs 8 GB)

**Result:**
```
✅ Instance 1: mistral:latest - Ready
✅ 1 instance(s) configured (~8 GB). Ready to think!
```

### Scenario 2: Insufficient RAM

**System:** 24 GB RAM, 21 GB available  
**Selected:** `llama3.2:latest` (needs 24 GB)

**Result:**
```
⚠️ Instance 1: llama3.2:latest - MEMORY WARNING
   Needs 23.7 GB, only 21.2 GB available
   Will fail when you click 'Think'!

⚠️ 1 instance(s) configured (~24 GB). 
WARNING: 1 model(s) cannot load due to insufficient memory!
```

### Scenario 3: Mixed Results

**System:** 24 GB RAM, 21 GB available  
**Selected:** 
- Instance 1: `llama3.2:latest` (needs 24 GB)
- Instance 2: `mistral:latest` (needs 8 GB)

**Result:**
```
⚠️ Instance 1: llama3.2:latest - MEMORY WARNING
   Needs 23.7 GB, only 21.2 GB available
   Will fail when you click 'Think'!

✅ Instance 2: mistral:latest - Ready

⚠️ 2 instance(s) configured (~32 GB). 
WARNING: 1 model(s) cannot load due to insufficient memory!
```

**Action:** Unselect Instance 1 or choose a smaller model

## Troubleshooting

### Q: Check is slow (takes 30+ seconds per model)

**A:** Your models are large and load slowly. This is normal. The check time reflects actual load time.

### Q: False positive - model shows warning but actually works

**A:** Rare, but possible if:
- Available RAM changed between check and run
- Other apps freed memory
- Ollama's memory calculation changed

### Q: False negative - model shows "Ready" but fails later

**A:** Possible if:
- Another app consumed RAM after configuration
- Multiple models compete for memory
- System memory was freed during check

### Q: All models show warnings even small ones

**A:** You likely have insufficient base RAM. Solutions:
1. Close all other applications
2. Restart computer to clear memory
3. Use only the smallest models (2B-3B)
4. Consider upgrading RAM

## Compatibility

- **Ollama:** 0.12.x+ (tested with 0.12.11)
- **Windows:** ✅ Fully tested
- **Linux:** ✅ Should work (not tested)
- **macOS:** ✅ Should work (not tested)
- **Python:** 3.8+
- **Dependencies:** `requests` (already required)

## Related Features

- **Memory Estimation** - Shows estimated total RAM usage
- **RAM Protection** - Blocks configuration if largest model won't fit
- **Clear Ollama Memory** - Manually unload stuck models
- **Sequential Execution** - Runs models one at a time to save RAM

## Files Modified

### `src/utils/ollama_helper.py`
- Added `check_model_can_load()` method (~80 lines)
- Imports `re` for regex parsing

### `src/ui/gradio_interface.py`
- Modified `configure_instances_handler()` to check models
- Updated status generation logic with warnings
- Increased all status boxes from 1 to 3 lines
- Added overall warning for models with memory issues

### No Breaking Changes
- Existing functionality unchanged
- Configuration still works the same
- Just adds proactive checks and warnings

---

**Feature Status:** ✅ Complete and Tested  
**Performance:** Minimal overhead (~5-10 seconds during config)  
**User Impact:** Highly positive - prevents frustrating failures  

Copyright Buttonwood Associates 2025


