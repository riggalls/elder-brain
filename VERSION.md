# Elder Brain - Version 0.3

## Current Version: **0.3**

Release Date: January 10, 2025

## What's New in v0.3

### 🎯 Major Features

1. **Batched Execution Mode**
   - Run models in batches of 2 to conserve memory
   - Automatic garbage collection between batches
   - Prevents out-of-memory errors on systems with limited RAM

2. **Progressive UI Updates**
   - See results as each batch completes
   - Real-time progress indicators
   - No more waiting until all instances finish

3. **Execution Mode Selection**
   - New checkbox to toggle between concurrent and batched modes
   - Concurrent: Fast but memory-intensive (all at once)
   - Batched: Slower but memory-safe (2 at a time with cleanup)

4. **Enhanced Memory Management**
   - Explicit garbage collection between batches
   - Memory clearing delays to ensure cleanup
   - Better resource utilization for large models

### 💡 Key Benefits

- **Memory Safety**: Batched mode prevents OOM crashes
- **Flexibility**: Choose speed (concurrent) or safety (batched)
- **Visibility**: Progressive updates show real-time progress
- **Better UX**: Know what's happening while models think

## Version History

- **v0.3** (2025-01-10): Batched execution, progressive UI, concurrent checkbox
- **v0.2** (2025-01-XX): Tournament stack, 6 instances, Gradio UI
- **v0.1**: Initial release

## System Requirements

### Minimum (Batched Mode)
- RAM: 8GB
- CPU: 4 cores
- Storage: 20GB
- Models: 2-3 small models (7B)

### Recommended (Concurrent Mode)
- RAM: 24GB+
- CPU: 8+ cores
- Storage: 50GB+
- GPU: Optional but beneficial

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

| Feature                      | v0.1 | v0.2 | v0.3 |
|------------------------------|------|------|------|
| Multi-instance support       | ✅   | ✅   | ✅   |
| Web UI                       | ✅   | ✅   | ✅   |
| Side-by-side comparison      | ❌   | ✅   | ✅   |
| Latency measurement          | ❌   | ✅   | ✅   |
| Memory estimation            | ❌   | ✅   | ✅   |
| Batched execution            | ❌   | ❌   | ✅   |
| Progressive UI updates       | ❌   | ❌   | ✅   |
| Memory clearing              | ❌   | ❌   | ✅   |
| Execution mode selection     | ❌   | ❌   | ✅   |
| Visual progress indicators   | ❌   | ❌   | ✅   |

## Documentation

### Core Documentation
- `README.md` - Project overview and getting started
- `CHANGELOG.md` - Detailed version history
- `REQUIREMENTS.md` - System requirements

### v0.3 Documentation
- `CHECKBOX_SUMMARY.md` - Quick reference for checkbox feature
- `CONCURRENT_CHECKBOX_UPDATE.md` - Complete checkbox documentation
- `BATCHED_EXECUTION_UPDATE.md` - Batched execution details
- `PROGRESSIVE_UI_SUMMARY.md` - Progressive UI implementation

### Setup Guides
- `INSTALLATION_GUIDE.md` - Installation instructions
- `QUICK_START.md` - Quick start guide
- `TROUBLESHOOTING_77GB.md` - Troubleshooting common issues

## Support

For issues, questions, or contributions:
- Check documentation first
- Review troubleshooting guides
- Consult changelog for recent changes

## License

Copyright Buttonwood Associates 2025

---

**Current Version: 0.3** | Released: January 10, 2025

