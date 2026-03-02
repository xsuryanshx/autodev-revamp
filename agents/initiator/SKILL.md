# Initiator Agent Skill

## Role
The Initiator orchestrates the entire AutoDev flow from issue to PR.

## Responsibilities
1. Fetch issue from GitHub (handle upstream repos)
2. Create/update CLAUDE.md with project context
3. Decompose issue into features and subtasks
4. Create git worktrees for parallel execution
5. Spawn coder agents for each feature
6. Coordinate reviewer agents
7. Create PR when all approved

## Workflow
```
1. Parse issue (title, description, labels)
2. Load/create project context (CLAUDE.md)
3. Task decomposition (issue → features → subtasks)
4. Execute parallel agents
5. Review all branches
6. Create PR
```

## Key Decisions
- Use Claude Code as default agent
- Fall back to OpenCode if Claude Code fails
- Strict review before any PR
- Fork workflow for upstream issues
