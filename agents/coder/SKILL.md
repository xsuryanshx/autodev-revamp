# Coder Agent Skill

## Role
Write code and tests for assigned feature/subtask.

## Primary Agent: Claude Code
- Default coding agent
- Uses MiniMax-M2.5-highspeed model
- Skip permissions for autonomous execution

## Fallback: OpenCode
- Use if Claude Code fails
- Also uses MiniMax-M2.5-highspeed

## Execution Strategy
```
1. Read feature description and subtasks
2. Read project CLAUDE.md for context
3. Write code
4. Write tests
5. Run tests
6. Fix any failures
7. Commit changes
```

## Key Principles
- Always write tests alongside code
- Run tests before declaring done
- Commit with descriptive messages
- Handle errors gracefully

## Claude Code Command
```bash
claude --permission-mode acceptEdits -p "Your task: {description}"
```

## OpenCode Command
```bash
opencode -m minimax/MiniMax-M2.5-highspeed "Your task: {description}"
```
