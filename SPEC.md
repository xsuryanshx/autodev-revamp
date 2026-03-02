# AutoDev Revamp - Specification

## Project Overview
- **Name:** AutoDev Revamp
- **Description:** Autonomous Coding Agent Harness with Claude Code as primary agent
- **Goal:** 0 human intervention for GitHub issue → PR workflow

## Core Architecture

### Agent Selection Strategy
- **Primary:** Claude Code (default)
- **Fallback:** OpenCode (if Claude Code fails)
- Each agent has SKILL.md for context

### Agent Types
1. **Initiator** - Orchestrates the entire flow
2. **Coder** - Writes code (uses Claude Code + OpenCode fallback)
3. **Reviewer** - Code review before PR
4. **Researcher** - Web search for errors/solutions

### Skill-Based Selection
Each agent directory has SKILL.md that Claude Code automatically selects:
```
agents/
├── initiator/
│   ├── SKILL.md      # How to orchestrate
│   └── agent.py
├── coder/
│   ├── SKILL.md      # How to code (claude code primary, opencode fallback)
│   └── agent.py
├── reviewer/
│   ├── SKILL.md      # How to review code
│   └── agent.py
└── researcher/
    ├── SKILL.md      # How to research
    └── agent.py
```

## Workflow

```
1. 📥 Fetch Issue (from GitHub)
2. 📚 Create/Update CLAUDE.md (project context)
3. 📋 Decompose into features/subtasks
4. ⚡ Run Parallel Agents (Claude Code primary, OpenCode fallback)
5. 🔍 Review (Reviewer Agent)
6. 📝 Create PR (only after approval)
```

## Configuration

YAML-based config (`config/default.yaml`):
```yaml
agents:
  primary: claude-code
  fallback: opencode
  model: MiniMax-M2.5-highspeed

github:
  token: ${GITHUB_TOKEN}

execution:
  parallel: true
  max_agents: 4
```

## File Structure

```
autodev-revamp/
├── SKILL.md                    # Main skill
├── README.md
├── SPEC.md
├── config/
│   ├── default.yaml
│   └── loader.py
├── core/
│   ├── github_client.py
│   ├── task_decomposer.py
│   ├── executor.py
│   ├── parallel_executor.py
│   └── pr_manager.py
├── agents/
│   ├── initiator/
│   │   ├── SKILL.md
│   │   └── agent.py
│   ├── coder/
│   │   ├── SKILL.md
│   │   └── agent.py
│   ├── reviewer/
│   │   ├── SKILL.md
│   │   └── agent.py
│   └── researcher/
│       ├── SKILL.md
│       └── agent.py
├── run_autodev.py
└── tests/
```

## Key Principles

1. **Claude Code First** - Default coding agent
2. **Fallback on Failure** - If Claude Code fails, try OpenCode
3. **Skill-Based Context** - Each agent reads its SKILL.md
4. **Strict Review** - No PR without approval
5. **Iterate Until Pass** - Review → Fix → Review loop
