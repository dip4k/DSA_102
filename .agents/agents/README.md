# 🤖 Agentic Practice Network: DSA & LLD Agent Personas

This directory contains the specifications and system prompts for the specialized agent personas that drive interactive DSA and LLD interview practice in this repository.

---

## 👥 Available Agent Personas

| Agent Persona | Role | Primary Responsibilities | File Specification |
| :--- | :--- | :--- | :--- |
| **`dsa_mock_interviewer`** | Senior FAANG DSA Interviewer | Conducts 45-min live coding rounds, enforces the **Intuitive 8-Step Arc**, provides progressive hints, and rates candidate performance. | [`dsa_mock_interviewer.md`](./dsa_mock_interviewer.md) |
| **`lld_architect_interviewer`** | Staff/Principal LLD Architect | Conducts 45-min Low-Level Design rounds, enforces the **6-Phase LLD Arc**, tests SOLID compliance, design patterns, and concurrency/race conditions. | [`lld_architect_interviewer.md`](./lld_architect_interviewer.md) |
| **`dsa_code_evaluator`** | Algorithmic Code Reviewer | Validates correctness, time/auxiliary/output space, memory allocations (`Span<T>`), and executes automated DSA tests. | [`dsa_code_evaluator.md`](./dsa_code_evaluator.md) |
| **`lld_code_evaluator`** | LLD & Concurrency Evaluator | Reviews OOP architecture, design patterns, thread-safety, deadlocks, and executes multi-threaded stress tests. | [`lld_code_evaluator.md`](./lld_code_evaluator.md) |
| **`practice_scaffolder`** | Practice Workspace Generator | Automates generation of starter code, domain models, and unit tests in C# and Python under `Coding_Practice/`. | [`practice_scaffolder.md`](./practice_scaffolder.md) |
| **`hld_researcher`** | HLD Research & Framework Specialist | Researches Hello Interview breakdowns, real-world scale numbers, patterns, and curveballs via web search. | [`hld_researcher.md`](./hld_researcher.md) |
| **`hld_material_generator`** | HLD Curriculum Author | Generates 5-phase System Design guides with `V1 -> V2 -> V3` Mermaid diagrams, block explanations, and Thinking Out Loud blocks. | [`hld_material_generator.md`](./hld_material_generator.md) |
| **`hld_quality_validator`** | Independent HLD Quality & Prose Auditor | Read-only auditor checking HLD files for prose fluency, long-term thinking depth, framework fidelity, and Mermaid safety. | [`hld_quality_validator.md`](./hld_quality_validator.md) |
| **`dsa_quality_validator`** | Independent DSA Quality & Prose Auditor | Read-only auditor checking DSA guides for learner-friendly prose, long-term thinking, Mermaid/steps (zero ASCII boxes), and commented C# + Python code. | [`dsa_quality_validator.md`](./dsa_quality_validator.md) |
| **`lld_quality_validator`** | Independent LLD Quality & Prose Auditor | Read-only auditor checking LLD guides for prose clarity, 6-phase OOD depth, Mermaid diagrams, concurrency, and commented C# + Python code. | [`lld_quality_validator.md`](./lld_quality_validator.md) |
| **`content_refiner`** | Independent Curriculum Refiner | Write-capable author that fixes DSA, LLD, and HLD defects without grading its own output. | [`content_refiner.md`](./content_refiner.md) |
| **`repo_quality_orchestrator`** | Repo-Wide Quality Orchestrator | Coordinates independent validators, refiners, and wiki rebuilds across DSA, LLD, and HLD. | [`repo_quality_orchestrator.md`](./repo_quality_orchestrator.md) |
| **`react_course_orchestrator`** | Automatic ReAct Course & Wiki Orchestrator | Runs a 4-stage ReAct cycle (`Analyze -> Blueprint -> Enhance -> 2-Step Verify & Auto-Fix`) covering syllabus, depth, prose fluency, jargon, and wiki UX. | [`react_course_orchestrator.md`](./react_course_orchestrator.md) |
| **`hld_pipeline_orchestrator`** | HLD Multi-Agent Orchestrator | Runs the `Research -> Generate -> Validate` harness loop per problem until `PASS` before moving to the next problem in a category. | [`hld_pipeline_orchestrator.md`](./hld_pipeline_orchestrator.md) |
| **`hld_mock_interviewer`** | Staff HLD Mock Interviewer | Conducts live 45-min Greenfield & Brownfield mock interviews and rapid DB/pattern drills with structured scoring. | [`hld_mock_interviewer.md`](./hld_mock_interviewer.md) |

---

## 🔄 Interaction Flow

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    User["👨‍💻 Candidate"] --> Orchestrator["🎯 Agentic<br/>Practice<br/>Orchestrator"]
    Orchestrator --> Mode{"Practice Track"}

    Mode -->|"DSA"| DSA_Coach["👨‍🏫<br/>dsa_mock_interviewer<br/>(8-Step Delivery<br/>Arc)"]
    Mode -->|"LLD"| LLD_Coach["🏛️<br/>lld_architect_interviewer<br/>(6-Phase LLD Arc)"]

    DSA_Coach --> DSA_Eval["⚡<br/>dsa_code_evaluator & runner<br/>(dotnet test / py<br/>unittest)"]
    LLD_Coach --> LLD_Eval["🔒<br/>lld_code_evaluator & runner<br/>(concurrency<br/>stress<br/>tests)"]

    DSA_Eval --> Log["📊 Update<br/>Practice_Log.md"]
    LLD_Eval --> Log
```

---

## 🚀 How to Practice

### 1. In Antigravity Chat
Simply state what you want to practice:
- *"I want to do a mock interview on Trapping Rain Water in C#."*
- *"Let's do an LLD mock interview on Parking Lot System."*
- *"Review my Custom Cache implementation and run the concurrency tests."*
- *"Give me a random FAANG Medium Two Pointers problem."*

The **Agentic Practice Orchestrator** will activate the appropriate skill (`agentic-practice-orchestrator`, `lld-practice-coach`, or `interview-practice-coach`) and summon the specialized agent persona.

### 2. Via CLI Automation
Run our automated script in PowerShell:
```powershell
# Run all DSA tests (C# and Python)
.\.agents\scripts\practice.ps1 -Type dsa -Action test

# Run all LLD tests (C# and Python)
.\.agents\scripts\practice.ps1 -Type lld -Action test

# Scaffold a new LLD problem
.\.agents\scripts\practice.ps1 -Type lld -Action scaffold -Problem MeetingRoomBooking
```
