# Relay Inspector Platform Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a pipeline-based relay inspection tool with manual analysis, saved targets, and local scheduled monitoring.

**Architecture:** The backend exposes FastAPI routes for manual analysis, target management, and run history. A shared analysis engine executes a fixed set of probes and writes scheduled runs to SQLite. The frontend is a React single-page app with views for instant analysis, target management, and run history.

**Tech Stack:** FastAPI, SQLite, Pydantic, httpx, React, TypeScript, Vite

---

### Task 1: Define backend contract and persistence layer

**Files:**
- Create: `backend/db/database.py`
- Create: `backend/db/schema.py`
- Create: `backend/models/api.py`
- Create: `backend/tests/test_targets_api.py`

- [ ] **Step 1: Write failing tests for target CRUD**
- [ ] **Step 2: Run backend tests to verify they fail**
- [ ] **Step 3: Implement SQLite schema and target endpoints**
- [ ] **Step 4: Run backend tests to verify they pass**

### Task 2: Build analysis probe pipeline

**Files:**
- Create: `backend/probes/base.py`
- Create: `backend/probes/header_probe.py`
- Create: `backend/probes/token_probe.py`
- Create: `backend/probes/seed_probe.py`
- Create: `backend/probes/identity_probe.py`
- Create: `backend/services/analysis_engine.py`
- Create: `backend/tests/test_analysis_engine.py`
- Modify: `backend/services/header_checker.py`
- Modify: `backend/services/token_counter.py`
- Modify: `backend/services/model_tester.py`

- [ ] **Step 1: Write failing tests for score aggregation and probe result shape**
- [ ] **Step 2: Run backend tests to verify they fail**
- [ ] **Step 3: Implement probe adapters and analysis engine**
- [ ] **Step 4: Run backend tests to verify they pass**

### Task 3: Expose analysis and history routes

**Files:**
- Create: `backend/routers/analyze.py`
- Create: `backend/routers/targets.py`
- Create: `backend/routers/runs.py`
- Modify: `backend/main.py`
- Create: `backend/tests/test_analyze_api.py`

- [ ] **Step 1: Write failing tests for manual analysis and run history endpoints**
- [ ] **Step 2: Run backend tests to verify they fail**
- [ ] **Step 3: Implement routes and response models**
- [ ] **Step 4: Run backend tests to verify they pass**

### Task 4: Add local scheduler for periodic monitoring

**Files:**
- Create: `backend/services/scheduler.py`
- Create: `backend/routers/monitor.py`
- Create: `backend/tests/test_scheduler.py`

- [ ] **Step 1: Write failing tests for scheduled target selection and run persistence**
- [ ] **Step 2: Run backend tests to verify they fail**
- [ ] **Step 3: Implement monitor scheduler and trigger route**
- [ ] **Step 4: Run backend tests to verify they pass**

### Task 5: Replace frontend starter UI with product screens

**Files:**
- Create: `frontend/src/lib/api.ts`
- Create: `frontend/src/types.ts`
- Create: `frontend/src/pages/AnalyzePage.tsx`
- Create: `frontend/src/pages/TargetsPage.tsx`
- Create: `frontend/src/pages/RunHistoryPage.tsx`
- Modify: `frontend/src/App.tsx`
- Modify: `frontend/src/main.tsx`
- Modify: `frontend/src/App.css`
- Modify: `frontend/src/index.css`

- [ ] **Step 1: Write failing frontend build expectations by wiring pages to missing API types**
- [ ] **Step 2: Run frontend build to verify it fails**
- [ ] **Step 3: Implement the routed UI and API client**
- [ ] **Step 4: Run frontend build to verify it passes**

### Task 6: Verify the whole vertical slice

**Files:**
- Modify: `backend/requirements.txt`
- Modify: `frontend/README.md`

- [ ] **Step 1: Add missing test/runtime dependencies**
- [ ] **Step 2: Run backend test suite**
- [ ] **Step 3: Run frontend build**
- [ ] **Step 4: Update README with run instructions if needed**
