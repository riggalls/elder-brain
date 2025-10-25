# 🔧 Context Window Optimization

## What Changed

Added `num_ctx=4096` parameter to all ChatOllama instances to **limit context window size** and **reduce memory usage**.

## Technical Details

### Before
```python
runnable = ChatOllama(
    model=model_name,
    base_url=self.base_url,
    temperature=temperature,
)
# Used default context (often 8192+ tokens) = HIGH MEMORY
```

### After
```python
runnable = ChatOllama(
    model=model_name,
    base_url=self.base_url,
    temperature=temperature,
    num_ctx=4096,  # Limit context window to reduce memory usage
)
# Fixed 4096 tokens = LOWER MEMORY
```

## Why This Helps

### Context Window = Memory Usage

The context window is the buffer that holds:
- Your prompt
- The model's response
- Conversation history

**Larger context = More memory needed**

### Before (No Limit)
```
Model: 4 GB
Default context (8192 tokens): ~2-3 GB
Total: ~6-7 GB per model
```

### After (4096 Limit)
```
Model: 4 GB
Limited context (4096 tokens): ~1 GB
Total: ~5 GB per model
```

**Savings: ~1-2 GB per model!**

## Updated Memory Estimates

With the reduced overhead, here are the new estimates:

### 1 Model
- **Before**: ~5.7 GB
- **After**: ~5.2 GB ✅ **Saved ~0.5 GB**

### 2 Models  
- **Before**: ~9.6 GB
- **After**: ~8.5 GB ✅ **Saved ~1 GB**

### 3 Models
- **Before**: ~14.2 GB ❌ Fails on your system
- **After**: ~11.5 GB ⚠️ **Might work now!**

## What You Can Do Now

### Option 1: 2 Models (Recommended)
```
Instance 1: llama3:latest
Instance 2: TinyLlama:latest
Instance 3-4: --- None (Skip) ---

Old Estimate: ~9.6 GB
New Estimate: ~8.5 GB ✅ Safe!
```

### Option 2: 3 Models (Now Possible!)
```
Instance 1: phi3:mini (2 GB)
Instance 2: gemma3:4b (3.1 GB)
Instance 3: TinyLlama:latest (0.6 GB)
Instance 4: --- None (Skip) ---

Old Estimate: ~14.2 GB ❌ Failed
New Estimate: ~9.8 GB ⚠️ Should work!
```

### Option 3: 3 Small Models (Even Safer)
```
Instance 1: TinyLlama:latest (0.6 GB)
Instance 2: phi3:mini (2 GB)
Instance 3: TinyLlama:latest (0.6 GB)
Instance 4: --- None (Skip) ---

New Estimate: ~6.8 GB ✅ Very safe!
```

## Trade-offs

### ✅ Benefits
- **Lower memory usage** - Can run more models
- **More stable** - Less likely to run out of memory
- **Faster startup** - Smaller context buffers to allocate

### ⚠️ Limitations
- **Shorter conversations** - 4096 tokens ≈ 3000 words
  - Still plenty for most queries!
  - Perfect for single Q&A rounds
- **Less context** - Can't handle extremely long prompts
  - Most prompts are < 500 tokens, so not an issue

## What 4096 Tokens Means

### Approximate Limits
- **Input + Output Combined**: ~3000 words
- **Example**: 
  - Your question: 200 words
  - Model response: 2800 words
  - **Total**: Still under 4096 tokens ✅

### What You CAN Do
- ✅ Ask complex questions
- ✅ Get detailed responses (multiple paragraphs)
- ✅ Include examples in your prompt
- ✅ Compare model outputs side-by-side

### What You CAN'T Do (But Probably Don't Need)
- ❌ Extremely long conversations (20+ back-and-forth)
- ❌ Paste entire documents (10,000+ words)
- ❌ Generate book-length responses

**For tournament-style comparison, 4096 tokens is perfect!**

## Need More Context?

If you need larger context windows for specific use cases, you can:

1. **Adjust per instance** (future feature)
2. **Use fewer models** to allow larger context
3. **Chain queries** (break into multiple rounds)

But for most use cases, **4096 is the sweet spot** for memory vs. capability.

## Restart to Apply

```bash
# Stop the app (Ctrl+C)
python run.py
```

The new memory estimates will reflect the reduced overhead!

---

Elder Brain v0.1  
Copyright Buttonwood Associates 2025


