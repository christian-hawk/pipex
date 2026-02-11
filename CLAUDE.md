# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This is the tai-evexia repository, currently in initial setup phase. The repository follows strict Git workflow and branching policies enforced through GitHub Actions.

## Git Workflow & Branching Strategy

### Branch Structure
- **dev**: Active development integration branch
- **staging**: Release-candidate validation
- **main**: Production-ready code

### Branch Naming Convention
All branches MUST follow this format:
```
prefix/ASANA-TICKET-short-description
```

**Required prefixes:**
- `feat/` – New features (fork from dev, merge to dev)
- `bugfix/` – Non-production bug fixes (fork from dev, merge to dev)  
- `hotfix/` – Production-critical fixes (fork from main, merge to main)

Examples:
- `feat/1212385387429394-user-auth-flow`
- `bugfix/1212385387429394-fix-null-pointer`
- `hotfix/1212385387429394-prod-crash`

### Pull Request Requirements
- At least one approval required
- Approval cannot be from the last committer
- Code Owner (@injedm) is automatically requested for review
- All conversations must be resolved
- All required checks must pass
- Merge commits only (no squash or rebase)

### Commit Guidelines
- Use present tense ("Add feature" not "Added feature")
- Keep messages short and concise
- One logical change per commit
- All commits MUST be signed (GPG/SSH)

### GitHub Actions
The repository has automated branch policy enforcement via `.github/workflows/branch-policy.yml`:
- `bugfix/*` branches can only target `dev`
- `hotfix/*` branches can only target `main`

## Development Notes

As this is a new repository without existing code, when implementing features:
1. Follow the Git branching strategy strictly
2. Create feature branches from `dev` using the required naming convention
3. Ensure all commits are signed
4. Include Asana ticket references in branch names and PR descriptions

## Important Reminders

- No direct commits to dev, staging, or main branches
- All changes must go through pull requests
- Hotfix branches should only be used for production-critical issues
- After merging hotfixes to main, they must be back-merged to dev to prevent drift