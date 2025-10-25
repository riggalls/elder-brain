# Batched Execution Update - Think Button

## Overview
Updated the Elder Brain Tournament Stack to run LLM instances in batches of 2 with memory clearing between batches, AND progressive UI updates that show results immediately after each batch completes.

## Changes Made

### 1. Updated `tournament_manager.py`
- **Added `gc` import** for garbage collection
- **Added `_last_responses` tracker** to store responses for summary statistics
- **New method: `query_instances_batched()`** - Async method that processes instances in configurable batches
- **New method: `query_instances_batched_sync()`** - Synchronous wrapper for Gradio compatibility
- **New method: `query_instances_batched_with_progress()`** - Async generator that yields results after each batch
- **New method: `query_instances_batched_with_progress_sync()`** - Synchronous generator wrapper for progressive updates
- **New method: `get_last_batch_responses()`** - Returns stored responses for final statistics

#### Key Features:
- Processes instances in batches of 2 (configurable via `batch_size` parameter)
- Execution order: Instances 1-2, then 3-4, then 5-6
- Clears memory between batches using `gc.collect()`
- Includes 0.5 second delay after garbage collection to ensure memory is freed
- **YIELDS results after each batch completes** for progressive UI updates
- Console logging shows batch progress and memory clearing status

### 2. Updated `gradio_interface.py`
- **Modified `think_handler()`** to be a generator function that yields progressive updates
- Uses `query_instances_batched_with_progress_sync()` for batch-by-batch results
- Shows "⏳ Waiting..." placeholder for instances that haven't run yet
- Updates UI immediately after each batch completes
- Displays batch progress in summary statistics

## How It Works

When the **Think** button is pressed:

**Initial State:**
- All 6 result panels show "⏳ Waiting..."
- Summary shows "Processing..."

**Batch 1: Instances 1 & 2**
- Run simultaneously
- **UI updates immediately with results** ✨
- Instances 3-6 still show "⏳ Waiting..."
- Summary: "✅ Batch 1 completed | 2/6 instances done | Processing..."
- Memory cleared with `gc.collect()`
- Brief pause to ensure memory is freed

**Batch 2: Instances 3 & 4**
- Run simultaneously
- **UI updates immediately with results** ✨
- Instances 1-2 show their completed results
- Instances 5-6 still show "⏳ Waiting..."
- Summary: "✅ Batch 2 completed | 4/6 instances done | Processing..."
- Memory cleared with `gc.collect()`
- Brief pause to ensure memory is freed

**Batch 3: Instances 5 & 6**
- Run simultaneously
- **UI updates immediately with results** ✨
- All 6 instances now show completed results
- Final summary with statistics displayed

## Benefits

✅ **Reduced Memory Pressure**: Only 2 models loaded in memory at a time
✅ **Better Resource Management**: Garbage collection ensures full resources available for each batch
✅ **Progressive UI Updates**: See results immediately as each batch completes - no more waiting for all 6!
✅ **Better User Feedback**: Clear visual indicators ("⏳ Waiting...") show what's processing
✅ **Batch Progress Tracking**: Summary shows exactly which batch is running and how many instances are done
✅ **Same Layout**: Results still display all 6 instances side-by-side
✅ **Backward Compatible**: Old method `query_all_instances_sync()` still available if needed

## Console Output

You'll see helpful progress messages like:
```
🔄 Processing batch: Instances 1-2
🧹 Clearing memory after batch 1...
✅ Memory cleared, ready for next batch
🔄 Processing batch: Instances 3-4
🧹 Clearing memory after batch 2...
✅ Memory cleared, ready for next batch
🔄 Processing batch: Instances 5-6
✅ All batches completed
```

## Technical Details

- **Default batch size**: 2 instances (can be changed via `batch_size` parameter)
- **Memory clearing**: Python's `gc.collect()` forces garbage collection
- **Async execution**: Within each batch, instances still run concurrently for speed
- **Event loop compatible**: Works with Windows and Gradio's event handling

## User Experience Example

### What You'll See in the UI:

**After clicking "Think":**

```
[Instance 1] ⏳ Waiting...     [Instance 2] ⏳ Waiting...     [Instance 3] ⏳ Waiting...
[Instance 4] ⏳ Waiting...     [Instance 5] ⏳ Waiting...     [Instance 6] ⏳ Waiting...

Summary: Processing...
```

**After Batch 1 completes (~10-30 seconds):**

```
[Instance 1] **Instance 1**   [Instance 2] **Instance 2**   [Instance 3] ⏳ Waiting...
Model: llama3                  Model: mistral                
Latency: 12.45s                Latency: 15.23s               
Response: [full answer]        Response: [full answer]       

[Instance 4] ⏳ Waiting...     [Instance 5] ⏳ Waiting...     [Instance 6] ⏳ Waiting...

Summary: ✅ Batch 1 completed | 2/6 instances done | Processing...
```

**After Batch 2 completes (~10-30 seconds later):**

```
[Instance 1] [completed]       [Instance 2] [completed]       [Instance 3] **Instance 3**
                                                              Model: codellama
                                                              Latency: 18.92s
                                                              Response: [full answer]

[Instance 4] **Instance 4**    [Instance 5] ⏳ Waiting...     [Instance 6] ⏳ Waiting...
Model: phi
Latency: 8.12s
Response: [full answer]

Summary: ✅ Batch 2 completed | 4/6 instances done | Processing...
```

**After Batch 3 completes - ALL DONE:**

```
[All 6 instances show completed results]

Summary: ✅ All batches completed! 6/6 instances
⚡ Fastest: Instance 4 (8.12s)
📊 Average latency: 13.82s
```

## Testing

To test the new behavior:
1. Start the application: `python run.py`
2. Configure 2 or more instances (recommended: configure all 6 to see the full batching effect)
3. Click the "Think" button with a prompt
4. **Watch the UI update in real-time** as each batch completes! ✨
5. Watch the console for batch progress messages
6. Observe memory clearing between batches

## Key Implementation Details

### Progressive Updates with Gradio
The `think_handler()` is now a **generator function** that uses `yield` to send updates to the UI progressively. This is a powerful Gradio feature that allows real-time updates without blocking.

### Memory Management Strategy
- **Between batches**: Full garbage collection with `gc.collect()` + 0.5s delay
- **Within batches**: Two instances run concurrently for speed
- **Result**: Maximum available memory for each batch while maintaining performance

### Error Handling
- Each instance can fail independently
- Failed instances show clear error messages in their panel
- Other instances continue processing normally
- Final summary accurately reports success/failure counts

## Files Modified

- `src/core/tournament_manager.py` - Added batched execution methods with progressive yielding
- `src/ui/gradio_interface.py` - Updated Think button handler to use generator pattern

## Backward Compatibility

The original `query_all_instances_sync()` method is still available if you ever need to run all instances simultaneously without batching. This ensures backward compatibility with any other code that might use it.

---
*Elder Brain v0.3 | Copyright Buttonwood Associates 2025*


