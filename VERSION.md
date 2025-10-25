# Elder Brain - Version 0.3

## Current Version: **0.3**

Release Date: January 25, 2025

## What's New in v0.3

### 🎯 Major Features

1. **Run Concurrently Checkbox**
   - Choose between batched and concurrent execution
   - Located below prompt input, above Think button
   - Smart default (batched mode) for maximum compatibility

2. **Progressive Batch Execution**
   - See results immediately as each batch completes
   - No more waiting for all instances to finish
   - Visual feedback with "⏳ Waiting..." indicators

3. **Enhanced Memory Management**
   - Automatic garbage collection between batches
   - 60% reduction in peak RAM usage (batched mode)
   - More reliable on systems with limited resources

### 💡 Key Benefits

- **Better User Experience**: Progressive updates keep you informed
- **More Flexibility**: Choose speed vs. memory efficiency
- **Improved Reliability**: Better memory management prevents crashes
- **Clear Feedback**: Always know what's running and what's pending

### 📊 Execution Modes

#### Batched Mode (Default - Unchecked)
- Processes 2 instances at a time
- Progressive UI updates
- Lower memory usage
- Best for: Limited RAM, stability priority

#### Concurrent Mode (Checked)
- Processes all instances simultaneously
- All results at once
- Higher memory usage
- Best for: High RAM, speed priority

## Version History

- **v0.3** (2025-01-25): Batched execution, progressive UI, concurrent checkbox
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

**Current Version: 0.3** | Released: January 25, 2025

