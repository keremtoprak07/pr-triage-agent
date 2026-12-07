# Project: Automated PR & Code-Review Triage Agent
- Goal: Autonomous GitHub/GitLab issue triage, fix generation, test verification, and PR review agent.
- Security Rule: Never commit secrets or API keys. Scope agent tools strictly to Read, Grep, Glob, Edit, and test-runner Bash commands.
- Workflow: Always run the test suite before finalizing any code change.
