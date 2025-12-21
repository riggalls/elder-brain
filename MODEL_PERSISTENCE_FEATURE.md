# Model Persistence Feature

**Date:** November 22, 2025  
**Version:** v0.4.1

## Summary

Implemented persistence for model slot configurations. When users configure instances by clicking the "Configure Instances" button, their model selections are now saved and automatically restored the next time the application is run.

## What's Saved

- **Model selections only** for all 6 instances
- Saved to: `model_config.json` in the project root
- Format: JSON mapping instance IDs to model names

**Note:** Personas and system prompts are NOT persisted (as per user requirement).

## Technical Implementation

### Files Modified

1. **src/ui/gradio_interface.py**
   - Added `import json` for configuration persistence
   - Added `self.config_file` path in `__init__`
   - Added `self.saved_model_config` dictionary in `__init__`
   - Added `_load_model_config()` method to load saved configuration from disk
   - Added `_save_model_config()` method to save configuration to disk
   - Modified `configure_instances_handler()` to call `_save_model_config()` after successful configuration
   - Modified all 6 model dropdown default values to use saved configuration via `get_default_model()` helper function

2. **.gitignore**
   - Added `model_config.json` to prevent personal configurations from being committed

### How It Works

#### On Application Startup:
1. `TournamentUI.__init__()` calls `_load_model_config()`
2. Saved model selections are loaded from `model_config.json` (if it exists)
3. Model dropdowns are initialized with saved values (or "--- None (Skip) ---" if no saved config)
4. Only models that still exist in Ollama are restored (validation check)

#### When User Clicks "Configure Instances":
1. `configure_instances_handler()` processes the model selections
2. Instances are configured with the tournament manager
3. `_save_model_config()` is called to persist the selections to `model_config.json`
4. Configuration is automatically restored on next run

### Configuration File Format

**Location:** `<project_root>/model_config.json`

**Example:**
```json
{
  "instance_1": "llama3",
  "instance_2": "mistral",
  "instance_3": "phi",
  "instance_4": null,
  "instance_5": null,
  "instance_6": null
}
```

**Note:** Instances with no model selected (null) are filtered out before saving.

### Validation

- On load, the system validates that saved models still exist in the available models list
- If a saved model no longer exists, the dropdown defaults to "--- None (Skip) ---"
- Handles missing or corrupted config files gracefully

## User Experience

### Before:
- User had to reconfigure all model slots every time they restarted the application
- Tedious for repeated testing or daily use

### After:
- Model selections persist between sessions automatically
- User only needs to configure once, then changes are remembered
- Can still change models anytime - changes are saved on next "Configure Instances" click

## Testing

To test the feature:

1. Start the application
2. Select models for some instances (e.g., llama3 for Instance 1, mistral for Instance 2)
3. Click "Configure Instances"
4. Close the application
5. Restart the application
6. Verify that Instance 1 shows llama3 and Instance 2 shows mistral as selected

## Future Enhancements (Not Implemented)

The following could be added in future versions if needed:
- Persist personas and system prompts (currently only models are saved)
- Multiple saved configurations (profiles)
- Import/export configuration files
- Auto-configure on startup (skip manual "Configure Instances" click)

## Technical Notes

- Configuration file is ignored by Git to prevent personal settings from being committed
- Uses JSON format for human-readable configuration
- Thread-safe for concurrent access (Python's JSON operations are atomic)
- Handles encoding properly (UTF-8) for cross-platform compatibility

