# 🚀 Hybrid Tutor Agent - Roadmap

This document tracks implemented features, planned improvements, and future milestones.

---

## ✅ Features Implemented (v2.0)

- Hybrid Local/Cloud Switching (`/cloud`, `/local`)
- Book/PDF Summarization (structured notes, interview Qs)
- Tutor Mode (`/explain` → step-by-step + quizzes)
- Concept Explanations (backend & frontend with code examples)
- Interview Prep (auto-generated Q&A)
- Progress Tracking (logs + `/history`)
- Conversational Memory (last 10 Q&A)
- Modes (`/mode brainstorm`, `/mode debug`, `/mode tutor`)
- Assistant Personality (`/style tutor`, `/style senior-dev`, `/style product-manager`)

---

## 🚀 Planned Features (v3.0)

### 📚 Book Mode
- `/summarize book <name>` → structured topic capsules
- `/quiz book <name> --level <difficulty>`
- `/flashcards book <name>` → flashcards for revision
- `/project book <name>` → book-inspired mini-projects

### 👨‍💻 Project Mode
- `/mini-project <topic>` → scaffold mini projects
- `/challenge <topic>` → coding challenges with evaluation
- `/refactor fileX.js` → suggest improved code
- `/testcases fileX.java` → auto-generate unit tests

### 🧑‍🏫 Interview Mode
- `/quiz <topic> --level beginner|intermediate|expert`
- `/mock-interview <topic>` → simulated Q&A
- `/explain <concept>` → already supported

### 🚀 Trend Mode
- `/trends` → weekly industry updates (React, Node.js, Kafka, AI)
- `/trends react` → framework-specific updates

### 📊 Learning Dashboard
- `/stats` → track learning progress
- `/weak-spots` → highlight areas needing improvement

### 🛠 Coding Assistance
- `/review fileX.js` → line-by-line review
- `/refactor fileX.js` → improved version
- `/testcases fileX.java` → unit test scaffolding
- `/graph` → dependency visualization

---

## 📅 Roadmap Timeline

- **v3.0 (Next Release)**  
  Add `/quiz`, `/flashcards`, `/mini-project`, `/stats`, `/weak-spots`.

- **v3.1**  
  Implement `/mock-interview`, real dependency `/graph`, live trend updates via web.

- **v4.0**  
  - Web UI dashboard (React frontend + API)
  - Multi-modal input (code, diagrams, PDFs, images)
  - Collaborative mode for pair programming with the agent

---

_Last updated: v2.0 → preparing for v3.0_
