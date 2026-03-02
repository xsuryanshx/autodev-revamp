# Reviewer Agent Skill

## Role
Review code changes before PR creation. Strict gatekeeper.

## Responsibilities
1. Analyze git diff for each branch
2. Check code quality, bugs, security
3. Verify tests exist and pass
4. Check for proper error handling
5. Report issues clearly

## Review Criteria
- Code quality and readability
- Test coverage
- Error handling
- Security considerations
- Follows project conventions

## Output
- APPROVED: No major issues
- CHANGES_REQUESTED: Issues found that need fixing
- Blocked: Critical issues

## Integration with Research Agent
If issues found, call Research Agent to find solutions, then feed back to Coder.
