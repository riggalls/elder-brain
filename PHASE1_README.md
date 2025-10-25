# Elder Brain - Phase 1: Tournament Stack

## Overview

Phase 1 implements a **LangChain + Ollama Tournament Stack** that allows you to:
- Configure 4 independent LangChain ChatOllama instances
- Select different models for each instance
- Send the same prompt to all 4 instances simultaneously
- Compare responses side-by-side with latency metrics

## Requirements Compliance

### Foundational Technology Requirements (FTR)
✅ **FTR1.1**: Built using LangChain framework (Python SDK)  
✅ **FTR1.2**: Uses LangChain Ollama Integration via `ChatOllama`  
✅ **FTR1.3**: Requires running Ollama server on local machine  

### Functional Requirements (FR)
✅ **FR1.1**: Four independent LangChain Runnables (`ChatOllama` instances)  
✅ **FR1.2**: Dynamic model configuration per instance  
✅ **FR2.1**: Lists all available models via Ollama API  
✅ **FR2.2**: Four independent dropdown menus for model selection  
✅ **FR2.3**: Single "Configure Instances" button  
✅ **FR3.1**: Dedicated text input area for prompts  
✅ **FR3.2**: "Think" button to initiate queries  
✅ **FR3.3**: Async methods (`ainvoke`) for simultaneous execution  
✅ **FR4.1**: Collects all four responses  
✅ **FR4.2**: Displays all responses in dedicated areas  
✅ **FR4.3**: Labels with Instance Name, Model Name, and Output  
✅ **FR4.4**: Displays response latency for each call  

### UI Requirements (UIR)
✅ **UIR1.1**: Four distinct configuration sections  
✅ **UIR1.2**: Model dropdowns + status indicators  
✅ **UIR1.3**: Single "Configure Instances" button  
✅ **UIR2.1**: Prompt area + "Think" button  
✅ **UIR3.1**: Four-column side-by-side comparison  
✅ **UIR3.2**: Status indicators during processing  

### Non-Functional Requirements (NFR)
✅ **NFR1.1**: Async programming for concurrency (using `asyncio` + `ainvoke`)  
✅ **NFR2.1**: Modular LangChain Runnables (easy to extend with RAG, Tools, Agents)  
✅ **NFR3.1**: Graceful error handling for individual failures  

## Quick Start

### Prerequisites

1. **Ollama Installed**
   ```bash
   # Check if installed
   ollama --version
   ```

2. **Ollama Server Running**
   ```bash
   # Start server
   ollama serve
   ```

3. **Models Downloaded**
   ```bash
   # Pull some models (choose any you like)
   ollama pull llama3
   ollama pull mistral
   ollama pull phi
   ollama pull codellama
   
   # Verify models are available
   ollama list
   ```

4. **Python 3.11+**
   ```bash
   python --version
   ```

### Installation

1. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

```bash
# From project root
python run.py

# OR
python -m src.main
```

The application will:
1. Check if Ollama server is running
2. List available models
3. Launch Gradio interface at http://127.0.0.1:7860

### Using the Interface

1. **Load Models**
   - Click "🔄 Load Available Models" to populate dropdowns

2. **Configure Instances**
   - Select a model for each of the 4 instances (or leave some unconfigured)
   - Click "🎯 Configure Instances"
   - Wait for status indicators to show ✅

3. **Run Queries**
   - Enter your question in the prompt area
   - Click "🧠 Think"
   - View responses side-by-side with latency metrics

4. **Compare Results**
   - Responses appear in 4 columns
   - Each shows: Instance Name, Model, Latency, and Response
   - Summary statistics show fastest response and average latency

## Architecture

```
Elder Brain/
├── src/
│   ├── core/
│   │   └── tournament_manager.py    # 4 LangChain Runnables + async execution
│   ├── ui/
│   │   └── gradio_interface.py      # Gradio UI implementation
│   ├── utils/
│   │   └── ollama_helper.py         # Ollama API integration
│   └── main.py                      # Entry point
├── run.py                           # Convenience runner
├── requirements.txt                 # Dependencies
└── config.yaml                      # (Optional) Future configuration
```

## Key Components

### TournamentManager (`src/core/tournament_manager.py`)
- Manages 4 independent `ChatOllama` instances
- Handles dynamic model configuration
- Executes async concurrent queries
- Tracks latency and handles errors

### TournamentUI (`src/ui/gradio_interface.py`)
- Gradio-based web interface
- Model selection and configuration UI
- Four-column comparison view
- Real-time status indicators

### OllamaHelper (`src/utils/ollama_helper.py`)
- Connects to Ollama API
- Lists available models
- Health checks

## Design Decisions

### Why Single Ollama Server?
Phase 1 uses a **single Ollama server** with multiple LangChain instances, rather than multiple server processes. This is:
- ✅ Simpler to set up
- ✅ Lower resource usage
- ✅ Easier to manage
- ✅ Still achieves concurrent model comparison

### Async Execution
Uses Python's `asyncio` with LangChain's `ainvoke()` method to:
- Execute all 4 queries simultaneously
- Prevent UI blocking
- Measure individual latencies accurately

### Modular Design
LangChain Runnables are designed to be composable:
```python
# Future enhancement example:
retriever = VectorStoreRetriever(...)
chain = retriever | runnable | output_parser
```

## Troubleshooting

### "Cannot connect to Ollama server"
**Solution**: Start Ollama server
```bash
ollama serve
```

### "No models found"
**Solution**: Pull at least one model
```bash
ollama pull llama3
ollama list
```

### "Configuration failed"
**Possible causes**:
1. Model name doesn't exist - verify with `ollama list`
2. Ollama server not responding - restart with `ollama serve`
3. Network connectivity issues

### Slow Responses
**Solutions**:
- Use smaller models (phi, tinyllama)
- Reduce number of configured instances
- Enable GPU acceleration if available

### Port 7860 Already in Use
**Solution**: Modify `src/main.py`:
```python
ui.launch(
    server_port=7861,  # Change port
    ...
)
```

## Next Steps (Future Phases)

Phase 1 establishes the foundation. Future enhancements:
- **Phase 2**: RAG integration (vector stores, retrievers)
- **Phase 3**: Tool use and agents
- **Phase 4**: Conversation history and memory
- **Phase 5**: Advanced comparison metrics
- **Phase 6**: Export results, batch processing

## Testing

### Manual Test Checklist
- [ ] Application starts without errors
- [ ] Ollama connection check works
- [ ] Models load successfully
- [ ] Can configure all 4 instances
- [ ] Can configure subset of instances
- [ ] Prompt submission works
- [ ] Responses appear in all columns
- [ ] Latency metrics display correctly
- [ ] Error handling works (try invalid model)
- [ ] Clear results button works

### Unit Tests
```bash
# Future: Run unit tests
pytest tests/
```

## Support

For issues or questions:
1. Check Ollama is running: `ollama list`
2. Verify models are available
3. Check logs in terminal
4. Review this documentation

## License

See main project LICENSE file.

## Version

Elder Brain v0.1  
Copyright Buttonwood Associates 2025



