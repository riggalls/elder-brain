# Elder Brain - Version 0.5

## Current Version: **0.5**

Release Date: December 21, 2025

## What's New in v0.5

### 🎯 Major Features

1. **Feedback-Driven Second Round**
   - Automatically reruns all six models with summarization feedback.
   - Presents clearly labeled Round 2 outputs below initial responses.

2. **Executive Final Summary (Round 2 Synthesis)**
   - Generates a production-ready single summary from Round 2 responses.
   - Uses the provided executive synthesis system prompt with retry-once resilience.

3. **History & Export**
   - Session history stores Round 2 and final summary artifacts.
   - Saved Markdown includes the final summary for external use.

### 💡 Key Benefits

- **Intelligent Automation**: System automatically chooses best execution mode
- **Memory Safety**: Multiple layers of protection prevent OOM errors
- **Persona Flexibility**: Easy to add custom personas without code changes
- **Resource Optimization**: Works efficiently on systems with limited RAM/VRAM
- **Better Diagnostics**: Clear console logging shows decision-making process

## Version History
- **v0.5** (2025-12-21): Feedback-driven round 2, final synthesis summary, session export updates
- **v0.4** (2025-11-16): Personas, automatic execution, RAM protection, memory management
- **v0.3** (2025-01-10): Batched execution, progressive UI, concurrent checkbox
- **v0.2** (2025-01-XX): Tournament stack, 6 instances, Gradio UI
- **v0.1**: Initial release

## System Requirements

### Minimum
- **RAM**: 16GB (allows 1-2 small models)
- **CPU**: 4 cores
- **Storage**: 20GB
- **GPU**: Optional (will use sequential mode without GPU)

### Recommended
- **RAM**: 32GB+ (allows parallel execution of multiple models)
- **CPU**: 8+ cores
- **Storage**: 50GB+
- **GPU**: NVIDIA with 24GB+ VRAM (for parallel mode)

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Start the application
python run.py

# Access web interface
# http://127.0.0.1:7860
```

## Feature Comparison by Version

| Feature                          | v0.1 | v0.2 | v0.3 | v0.4 | v0.5 |
|----------------------------------|------|------|------|------|------|
| Multi-instance support           | ✅   | ✅   | ✅   | ✅   | ✅   |
| Web UI                           | ✅   | ✅   | ✅   | ✅   | ✅   |
| Side-by-side comparison          | ❌   | ✅   | ✅   | ✅   | ✅   |
| Latency measurement              | ❌   | ✅   | ✅   | ✅   | ✅   |
| Memory estimation                | ❌   | ✅   | ✅   | ✅   | ✅   |
| Batched execution                | ❌   | ❌   | ✅   | ✅   | ✅   |
| Progressive UI updates           | ❌   | ❌   | ✅   | ✅   | ✅   |
| Memory clearing                  | ❌   | ❌   | ✅   | ✅   | ✅   |
| Manual execution mode            | ❌   | ❌   | ✅   | ❌   | ❌   |
| **Dynamic personas**             | ❌   | ❌   | ❌   | ✅   | ✅   |
| **Automatic execution mode**     | ❌   | ❌   | ❌   | ✅   | ✅   |
| **VRAM detection**               | ❌   | ❌   | ❌   | ✅   | ✅   |
| **RAM protection**               | ❌   | ❌   | ❌   | ✅   | ✅   |
| **Ollama memory control**        | ❌   | ❌   | ❌   | ✅   | ✅   |
| **Accurate memory estimates**    | ❌   | ❌   | ❌   | ✅   | ✅   |
| **Feedback-driven Round 2**      | ❌   | ❌   | ❌   | ❌   | ✅   |
| **Executive final summary**      | ❌   | ❌   | ❌   | ❌   | ✅   |

## Documentation

### Core Documentation
- `README.md` - Project overview and getting started
- `CHANGELOG.md` - Detailed version history
- `REQUIREMENTS.md` - System requirements

### v0.4 Documentation
- `V0.4_RELEASE_NOTES.md` - Complete v0.4 release notes
- `PERSONA_IMPLEMENTATION_SUMMARY.md` - Persona system details
- `AUTOMATIC_EXECUTION_MODE_SUMMARY.md` - Auto execution documentation
- `RAM_PROTECTION_FIX.md` - RAM protection implementation
- `OLLAMA_MEMORY_MANAGEMENT_FIX.md` - Memory management details
- `CRITICAL_BUG_FIX.md` - Memory estimation bug fix
- `SEQUENTIAL_MODE_MEMORY_FIX.md` - Sequential unloading fix

### Setup Guides
- `INSTALLATION_GUIDE.md` - Installation instructions
- `QUICK_START.md` - Quick start guide
- `START_HERE.md` - Getting started guide

## Breaking Changes

### v0.3 → v0.4
- **Removed**: Manual "Run Concurrently" checkbox (now automatic)
- **New Required Folder**: `Personas/` folder (created automatically if missing)
- **Behavior Change**: Execution mode is now determined automatically based on system resources

## Support

For issues, questions, or contributions:
- Check documentation first
- Review troubleshooting guides
- Consult changelog for recent changes

## License

Copyright Buttonwood Associates 2025

---

**Current Version: 0.4** | Released: November 16, 2025
