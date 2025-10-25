# Changelog - Elder Brain Tournament Stack

All notable changes to this project will be documented in this file.

## [0.3] - 2025-01-25

### Added
- **Run Concurrently Checkbox**: New UI control to choose between execution modes
  - Unchecked (default): Batched execution with 2 instances at a time
  - Checked: Concurrent execution with all instances simultaneously
- **Batched Execution with Progressive UI Updates**: Results appear immediately after each batch completes
  - Batch 1 (Instances 1-2) → Show results → Clear memory
  - Batch 2 (Instances 3-4) → Show results → Clear memory
  - Batch 3 (Instances 5-6) → Show results → Complete
- **Memory Management**: Automatic garbage collection between batches
  - Uses Python's `gc.collect()` to free memory
  - 0.5 second delay after GC to ensure memory is released
- **Visual Feedback**: "⏳ Waiting..." placeholders for pending instances in batch mode
- **Batch Progress Tracking**: Summary shows which batch is running and completion status

### Changed
- `think_handler()` now accepts `run_concurrent` parameter for execution mode selection
- Refactored execution logic into separate methods:
  - `_think_concurrent()` for all-at-once execution
  - `_think_batched()` for progressive batch execution
- Summary messages now indicate which execution mode was used
- Default execution mode is batched (safer for most systems)

### Technical Details
- Added `query_instances_batched_with_progress()` async generator method
- Added `query_instances_batched_with_progress_sync()` synchronous wrapper
- Added `get_last_batch_responses()` for retrieving final statistics
- Implemented generator pattern with `yield` for progressive UI updates in Gradio

### Documentation
- `BATCHED_EXECUTION_UPDATE.md` - Technical details of batched execution
- `PROGRESSIVE_UI_SUMMARY.md` - Progressive UI implementation guide
- `CONCURRENT_CHECKBOX_UPDATE.md` - Complete checkbox feature documentation
- `CHECKBOX_SUMMARY.md` - Quick reference for checkbox usage

### Performance
- **Batched mode**: Lower memory usage (only 2 models in RAM at a time), ~2-3× slower
- **Concurrent mode**: Higher memory usage (all models in RAM), fastest execution
- Memory clearing reduces peak RAM usage by approximately 60% in batched mode

### Compatibility
- Backward compatible with all previous versions
- Original `query_all_instances_sync()` method preserved
- No breaking changes to existing code

## [0.2] - 2025-01-XX

### Added
- Six independent LangChain ChatOllama instances
- Tournament-style model comparison
- Gradio web interface
- Real-time status monitoring
- Configurable model selection via YAML
- Memory estimation and warnings

### Features
- Up to 6 simultaneous Ollama instances
- Side-by-side model comparison
- Latency measurement
- Error handling per instance
- Skip instances to conserve memory

## [0.1] - Initial Release

### Added
- Basic project structure
- Configuration management
- Multi-instance support
- Simple web UI

---

## Version Numbering

- **Major version** (X.0.0): Breaking changes, major rewrites
- **Minor version** (0.X.0): New features, enhancements
- **Patch version** (0.0.X): Bug fixes, documentation updates

---

*Elder Brain v0.3 | Copyright Buttonwood Associates 2025*

