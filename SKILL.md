# AutoDev - Autonomous Coding Agent Harness

## What is AutoDev?
AutoDev is an autonomous coding agent harness that takes a GitHub issue and autonomously implements it with 0 human intervention.

## Core Principles
- **Claude Code First** - Primary coding agent
- **OpenCode Fallback** - If Claude Code fails
- **Skill-Based** - Each agent reads its SKILL.md for context
- **Strict Review** - No PR without approval
- **Iterate Until Pass** - Review → Fix → Review loop

## Workflow
1. Fetch GitHub issue
2. Create/update CLAUDE.md with project context
3. Decompose into features/subtasks
4. Run parallel Claude Code agents (with OpenCode fallback)
5. Review each branch
6. Create PR (only after approval)

## Commands
```bash
# Run AutoDev on an issue
python run_autodev.py --repo owner/repo --issue 123

# With upstream repo (fork workflow)
python run_autodev.py --repo user/fork --issue 123 --upstream-repo owner/repo
```

## Architecture
- `/agents/initiator` - Orchestrates flow
- `/agents/coder` - Claude Code + OpenCode fallback
- `/agents/reviewer` - Code review
- `/agents/researcher` - Web search
- `/core` - GitHub API, execution, PR management
