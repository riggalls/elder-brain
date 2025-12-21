# Automatic Execution Mode - Implementation Summary

## Overview
Successfully removed the "Run Concurrently" checkbox and implemented automatic parallel/sequential execution based on VRAM capacity detection.

## What Was Changed

### 1. **Removed "Run Concurrently" Checkbox**
- **File**: `src/ui/gradio_interface.py`
- **Change**: Removed the checkbox UI element that allowed users to manually select execution mode
- **Impact**: Users no longer need to manually choose between parallel and sequential execution

### 2. **Added VRAM Detection**
- **File**: `src/utils/system_info.py`
- **New Functions**:
  - `get_gpu_vram_gb()` - Detects total GPU VRAM using nvidia-smi
  - `get_available_gpu_vram_gb()` - Gets available (free) GPU VRAM
- **Compatibility**: Works on both Windows and Linux systems with NVIDIA GPUs
- **Fallback**: Returns 0.0 if no GPU is detected or nvidia-smi is unavailable

### 3. **Automatic Execution Mode Decision**
- **File**: `src/ui/gradio_interface.py`
- **New Method**: `_should_run_parallel(configured_models)`
- **Formula**: `V_GPU × 0.95 ≥ 2 × V_model`
  - `V_GPU` = Total GPU VRAM in GB
  - `V_model` = Memory required for the largest configured model
  - Uses 95% of GPU VRAM as usable capacity (5% safety margin)

### 4. **Execution Logic**
- **If condition is met** (V_GPU × 0.95 ≥ 2 × V_model):
  - ✅ Run in **PARALLEL mode**
  - All configured instances run simultaneously
  - Faster execution
  - Example: "✅ Completed 6/6 instances (parallel mode)"

- **If condition is NOT met**:
  - ⚠️ Run in **SEQUENTIAL mode**
  - Instances run one at a time (batch_size=1)
  - More memory-efficient
  - Progressive UI updates showing each instance completing
  - Example: "✅ Instance 1 completed | 1/6 instances done | Processing sequentially..."

### 5. **Console Logging**
The system now logs execution mode decisions:

**With sufficient VRAM (Parallel mode):**
```
✅ GPU VRAM: 24.0 GB (usable: 22.8 GB)
   Largest model: ~7.5 GB
   Running in PARALLEL mode (2+ instances at once)
```

**With insufficient VRAM (Sequential mode):**
```
⚠️  GPU VRAM: 8.0 GB (usable: 7.6 GB)
   Largest model: ~7.5 GB
   Running in SEQUENTIAL mode (1 instance at a time)
```

**No GPU detected:**
```
⚠️  No GPU detected. Running sequentially (1 instance at a time).
```

## Files Modified

### `src/utils/system_info.py`
- Added `subprocess` and `platform` imports
- Added `get_gpu_vram_gb()` function
- Added `get_available_gpu_vram_gb()` function

### `src/ui/gradio_interface.py`
- Removed "Run Concurrently" checkbox from UI
- Updated imports to include VRAM detection functions
- Added `_should_run_parallel()` method
- Updated `think_handler()` signature (removed `run_concurrent` parameter)
- Updated `think_handler()` to automatically determine execution mode
- Updated `_think_batched()` to run with batch_size=1 (sequential)
- Updated summary messages to reflect "parallel mode" vs "sequential mode"
- Removed `run_concurrent_checkbox` from think button event handler

## Testing Checklist

### Prerequisites
- [ ] NVIDIA GPU with nvidia-smi installed (for VRAM detection)
- [ ] Ollama running with at least one model

### Test Scenarios

#### Test 1: Automatic Mode Selection (Sufficient VRAM)
1. Configure 2+ instances with small models (e.g., llama3:8b)
2. Click "🧠 Think"
3. **Expected**: Console shows "Running in PARALLEL mode"
4. **Expected**: All instances respond quickly, results appear together
5. **Expected**: Summary shows "(parallel mode)"

#### Test 2: Automatic Mode Selection (Insufficient VRAM)
1. Configure 2+ instances with large models (e.g., llama3:70b)
2. Click "🧠 Think"
3. **Expected**: Console shows "Running in SEQUENTIAL mode"
4. **Expected**: Instances respond one at a time with progressive updates
5. **Expected**: Summary shows "(sequential mode)"

#### Test 3: No GPU Fallback
1. On a system without NVIDIA GPU (or nvidia-smi unavailable)
2. Configure instances and click "🧠 Think"
3. **Expected**: Console shows "No GPU detected. Running sequentially"
4. **Expected**: Sequential execution with batch_size=1

#### Test 4: Persona Integration
1. Configure instance with a persona
2. Click "🧠 Think"
3. **Expected**: Execution mode is determined automatically
4. **Expected**: Persona content is included in system prompt
5. **Expected**: LLM responds in character

## How It Works

### VRAM Calculation Example

**Scenario**: 3 instances configured with models requiring:
- Instance 1: llama3:8b (~7.5 GB)
- Instance 2: llama3:8b (~7.5 GB)  
- Instance 3: mistral (~4.1 GB)

**System**: GPU with 24 GB VRAM

**Calculation**:
1. Total VRAM: 24.0 GB
2. Usable VRAM (95%): 24.0 × 0.95 = 22.8 GB
3. Largest model: 7.5 GB
4. Check: 22.8 ≥ (2 × 7.5) = 22.8 ≥ 15.0 ✅
5. **Result**: Run in PARALLEL mode

**Scenario 2**: Same models, but 8 GB GPU

**Calculation**:
1. Total VRAM: 8.0 GB
2. Usable VRAM (95%): 8.0 × 0.95 = 7.6 GB
3. Largest model: 7.5 GB
4. Check: 7.6 ≥ (2 × 7.5) = 7.6 ≥ 15.0 ❌
5. **Result**: Run in SEQUENTIAL mode (1 at a time)

## Benefits

1. **Automatic Optimization**: System automatically chooses the best execution mode
2. **Memory Safety**: 95% threshold prevents VRAM overflow
3. **User-Friendly**: No need to understand parallel vs sequential execution
4. **Fallback Protection**: Works on systems without GPUs (uses sequential mode)
5. **Transparent**: Console logging shows decision-making process

## Limitations

1. **NVIDIA Only**: Currently only supports NVIDIA GPUs via nvidia-smi
2. **Static Detection**: VRAM is checked once when "Think" is clicked, not continuously
3. **Conservative Estimate**: Uses 95% of VRAM, which may be overly cautious for some systems
4. **Single GPU**: Assumes single GPU system (uses first GPU if multiple exist)

## Future Enhancements

- Support for AMD GPUs (ROCm)
- Support for Intel GPUs
- Dynamic batch sizing (e.g., run 3 instances if VRAM allows)
- Real-time VRAM monitoring during execution
- User-configurable safety margin (currently fixed at 95%)

## User Instructions

### To Use the New System

1. **Stop any running application**: `Ctrl+C`
2. **Restart the application**: `python run.py`
3. **Configure instances** as normal
4. **Click "🧠 Think"** - execution mode is now automatic!
5. **Watch the console** for execution mode confirmation

### No Action Required!
The system now works automatically. You don't need to:
- Choose between parallel and sequential
- Worry about VRAM capacity
- Manually adjust settings

The application will **automatically** select the optimal execution mode based on your hardware.

## Troubleshooting

### Issue: Always runs sequentially even with large GPU
- **Cause**: nvidia-smi might not be accessible
- **Solution**: Ensure nvidia-smi is in your PATH
- **Test**: Run `nvidia-smi` in terminal to verify

### Issue: VRAM detection shows 0.0 GB
- **Cause**: No NVIDIA GPU or nvidia-smi not installed
- **Impact**: System will run in sequential mode (safe fallback)
- **Solution**: This is expected behavior on systems without NVIDIA GPUs

### Issue: Models still run out of memory in parallel mode
- **Cause**: Model size estimates may be inaccurate
- **Solution**: Reduce number of configured instances
- **Note**: The 95% threshold should prevent this in most cases

