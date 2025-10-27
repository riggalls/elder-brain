# Elder Brain - Product Backlog

## 📋 Overview
This document tracks feature requests, enhancements, bug fixes, and technical debt for the Elder Brain project.

**Last Updated:** January 26, 2025  
**Current Version:** 0.3

---

## 🎯 Backlog Items

### 🔴 High Priority

#### Feature Requests
- [x] **Per-Instance System Prompts** ✅ COMPLETED
  - Allow users to configure a unique system prompt for each instance
  - Optional field that can be left empty for default behavior
  - Status: Implemented in v0.4
  - Completed: January 26, 2025

- [ ] **Response Judging/Ranking**
  - Use Instance 1 as a judge to evaluate responses from all models
  - Apply rubric: Accuracy, Conciseness, Relevance, Ease of Next Step
  - Display winner in Summary Statistics section
  - Status: Deferred (was in v0.5, rolled back to v0.3)
  - Estimated Effort: Medium (2-3 days)

#### UX Improvements
- [ ] **Visual Instance Differentiation**
  - Add alternating background colors for instance rows (1,3,5 vs 2,4,6)
  - Improve visual scanning and reduce configuration errors
  - Status: Attempted multiple times, needs better approach
  - Estimated Effort: Small (0.5-1 day)
  - Notes: Previous attempts using `gr.Group()` and custom CSS didn't work as expected

- [ ] **Enhanced Memory Guidance**
  - Expand memory status to show whether concurrent or batched mode is recommended
  - Multi-line display with clear recommendations
  - Status: Deferred (was in v0.5, rolled back to v0.3)
  - Estimated Effort: Small (0.5 day)

#### Configuration Improvements
- [ ] **Smart Default Model Selection**
  - Auto-populate Instance 1 and 2 with first two available models
  - Reduce repetitive manual selection on startup
  - Status: Deferred (was in v0.5, rolled back to v0.3)
  - Estimated Effort: Small (0.5 day)

### 🟡 Medium Priority

#### Features
- [ ] **Model Response Streaming**
  - Show responses as they're generated (token by token)
  - Improve perceived performance and user engagement
  - Estimated Effort: Large (3-5 days)

- [ ] **Conversation History**
  - Save and display previous prompts and responses
  - Allow users to revisit past queries
  - Estimated Effort: Medium (2-3 days)

- [ ] **Export Results**
  - Export comparison results to markdown, JSON, or CSV
  - Enable sharing and documentation of model comparisons
  - Estimated Effort: Small (1 day)

- [ ] **Model Performance Metrics**
  - Track and display average latency per model
  - Show success/failure rates
  - Estimated Effort: Medium (2 days)

#### UX Improvements
- [ ] **Keyboard Shortcuts**
  - Add shortcuts for common actions (Ctrl+Enter to Think, etc.)
  - Improve power user experience
  - Estimated Effort: Small (1 day)

- [ ] **Dark Mode Toggle**
  - Allow users to switch between light and dark themes
  - Estimated Effort: Small (1 day)

- [ ] **Collapsible Instance Configuration**
  - Allow hiding/showing instance configuration section
  - Reduce clutter when configuration is complete
  - Estimated Effort: Small (0.5 day)

### 🟢 Low Priority / Nice-to-Have

#### Features
- [ ] **Model Hot-Swapping**
  - Change model for an instance without full reconfiguration
  - Estimated Effort: Medium (2 days)

- [ ] **Custom Temperature per Instance**
  - Allow fine-tuning temperature for each instance
  - Estimated Effort: Small (1 day)

- [ ] **Prompt Templates**
  - Save and reuse common prompts
  - Estimated Effort: Medium (2 days)

- [ ] **Batch Query Mode**
  - Send multiple prompts at once and compare results
  - Estimated Effort: Large (3-4 days)

#### Documentation
- [ ] **Video Tutorial**
  - Create walkthrough video for new users
  - Estimated Effort: Medium (1-2 days)

- [ ] **API Documentation**
  - Document internal APIs for contributors
  - Estimated Effort: Medium (2 days)

---

## 🐛 Known Issues

### Critical
- None currently

### Major
- None currently

### Minor
- [ ] **Port Conflict Error Message**
  - When port 7860 is in use, error message could be more helpful
  - Suggest specific solutions (kill process, use different port)
  - Priority: Low
  - Estimated Effort: Small (0.5 day)

---

## 🔧 Technical Debt

### Code Quality
- [ ] **Add Unit Tests**
  - Test coverage for core tournament_manager functions
  - Test coverage for UI handlers
  - Priority: Medium
  - Estimated Effort: Large (3-5 days)

- [ ] **Refactor Memory Estimation Logic**
  - Consolidate memory calculation functions
  - Improve accuracy of estimates
  - Priority: Low
  - Estimated Effort: Medium (1-2 days)

### Performance
- [ ] **Optimize Model Loading**
  - Cache model list instead of fetching on every startup
  - Priority: Low
  - Estimated Effort: Small (0.5 day)

### Infrastructure
- [ ] **Add CI/CD Pipeline**
  - Automated testing on commits
  - Automated version tagging
  - Priority: Low
  - Estimated Effort: Medium (2-3 days)

---

## 📝 Completed Items (v0.3)

### Features
- ✅ Batched execution mode (2 instances at a time)
- ✅ Progressive UI updates (show results as batches complete)
- ✅ Concurrent vs. batched execution toggle
- ✅ Memory estimation and warnings
- ✅ Six independent tournament instances
- ✅ Side-by-side response comparison
- ✅ Latency measurement per instance
- ✅ Graceful error handling
- ✅ Skip instances with "--- None (Skip) ---" option

### UX
- ✅ Purple theme for consistent branding
- ✅ Clear status indicators for each instance
- ✅ Memory usage display
- ✅ Summary statistics section

---

## 🗂️ Version Planning

### v0.4 (Proposed)
- Per-instance system prompts
- Response judging/ranking
- Enhanced memory guidance
- Smart default selections
- Visual instance differentiation

### v0.5 (Proposed)
- Model response streaming
- Conversation history
- Export results functionality
- Performance metrics dashboard

### v1.0 (Proposed)
- All v0.4 and v0.5 features
- Comprehensive test coverage
- Full documentation
- Video tutorials
- Stable, production-ready release

---

## 📊 Backlog Statistics

**Total Items:** 23  
**High Priority:** 6  
**Medium Priority:** 10  
**Low Priority:** 7  

**By Category:**
- Features: 13
- UX Improvements: 6
- Technical Debt: 3
- Documentation: 1

---

## 🤝 Contributing

To add items to the backlog:
1. Create a detailed description of the feature/fix
2. Estimate effort (Small/Medium/Large)
3. Assign priority (High/Medium/Low)
4. Add relevant labels and context

---

**Elder Brain v0.3** | Copyright Buttonwood Associates 2025

