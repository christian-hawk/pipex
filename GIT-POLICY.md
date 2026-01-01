<!-- TOC --><a name="git-workflow-branching-strategy"></a>
# Git Workflow & Branching Strategy
<!-- TOC start (generated with https://github.com/derlin/bitdowntoc) -->

- [Git Workflow & Branching Strategy](#git-workflow-branching-strategy)
   * [Environments & Code Flow](#environments-code-flow)
   * [Branching Model](#branching-model)
      + [Allowed Branch Prefixes](#allowed-branch-prefixes)
      + [Branch Naming Convention](#branch-naming-convention)
      + [Branch Origins & Merge Targets](#branch-origins-merge-targets)
      + [Branch Lifecycle](#branch-lifecycle)
   * [Pull Request Process](#pull-request-process)
      + [Pull Request Scope & Description](#pull-request-scope-description)
   * [Code Review Guidelines](#code-review-guidelines)
   * [Commit Message Guidelines](#commit-message-guidelines)
      + [Commit Hygiene](#commit-hygiene)
      + [Signed Commits (Required)](#signed-commits-required)
   * [CI & Checks](#ci-checks)
   * [Releases & Versioning](#releases-versioning)
   * [Exceptions & Support](#exceptions-support)

<!-- TOC end -->



<!-- TOC --><a name="environments-code-flow"></a>
## Environments & Code Flow
Code moves linearly through environments:

```mermaid
graph LR
A[dev]  --> B[staging] --> C[main]
```
  

- dev: active development integration branch
- staging: release-candidate validation
- main (prod): production-ready code

Direct commits to dev, staging, or main are not allowed. All changes must go through pull requests.

 
---
<!-- TOC --><a name="branching-model"></a>
## Branching Model
<!-- TOC --><a name="allowed-branch-prefixes"></a>
### Allowed Branch Prefixes

  

Only the following branch prefixes are allowed:
- feat/ – new features
- bugfix/ – non-production bug fixes
- hotfix/ – production-critical fixes

  

Branches without one of these prefixes cannot be created.


  

<!-- TOC --><a name="branch-naming-convention"></a>
### Branch Naming Convention
All branches must follow this format:

   **prefix**/**ASANA-TICKET**-short-description

  

Examples:

- feat/1212385387429394-user-auth-flow
- bugfix/1212385387429394-fix-null-pointer
- hotfix/1212385387429394-prod-crash

  

This ensures traceability, readability, and policy enforcement.

<!-- TOC --><a name="branch-origins-merge-targets"></a>
### Branch Origins & Merge Targets


- feat/*: forked from dev, merged back into dev
- bugfix/*: forked from dev, merged back into dev
- hotfix/*: forked from main, merged back into main

  

After a hotfix is merged into main, it must be back-merged into dev to prevent drift.

  

Hotfix branches are intended for production-impacting issues and should generally be created by maintainers or on-call engineers.

  


  

<!-- TOC --><a name="branch-lifecycle"></a>
### Branch Lifecycle

Branches should be deleted after merge. Long-lived branches are discouraged.

  

---
  

<!-- TOC --><a name="pull-request-process"></a>
## Pull Request Process

  

All changes must be introduced via pull requests.
Requirements:
- At least one approval
- Approval must not be from the last person who committed
- Code Owners are always requested for review
- All conversations must be resolved
- All required checks must pass
- Approvals reset if the base branch is updated
- Merge commits only (no squash or rebase)

 
  

<!-- TOC --><a name="pull-request-scope-description"></a>
### Pull Request Scope & Description

 

- Keep PRs small and focused
- One feature or fix per PR

  

Each PR should include:
- Linked Asana ticket
- Summary of changes
- Testing notes
- Screenshots or recordings for UI changes (if applicable)
Draft PRs are encouraged for early feedback.

  

---
<!-- TOC --><a name="code-review-guidelines"></a>
## Code Review Guidelines

 
Reviewers should focus on:
- Correctness and edge cases
- Security implications
- Performance considerations
- Readability and maintainability
- Test coverage

  

Reviews should be constructive and respectful.
Blocking feedback is reserved for correctness, security, or stability issues.
Non-blocking feedback may be marked as suggestions or nits.

  

---

  

<!-- TOC --><a name="commit-message-guidelines"></a>
## Commit Message Guidelines

  

- Keep commit messages short and concise
- Use present tense

  

Good examples:
- Add validation for email input
- Fix race condition in billing sync

  

Avoid:
- WIP
- temp
- vague messages

  

Present tense aligns with how Git logs read and improves clarity.

  
  

<!-- TOC --><a name="commit-hygiene"></a>
### Commit Hygiene

  

- One logical change per commit
- Avoid mixing refactors, formatting, and features
- Commit history should tell a clear story

    

<!-- TOC --><a name="signed-commits-required"></a>
### Signed Commits (Required)

  

All commits must be signed to ensure verified authorship and auditability.
Setup guide:

https://docs.github.com/en/authentication/managing-commit-signature-verification/signing-commits

  
<!-- TOC --><a name="ci-checks"></a>
## CI & Checks
All PRs must pass required checks such as:

- Build
- Linting
- Tests
- Security or dependency scans (if configured)
  

Admin overrides are possible but strongly discouraged and should be documented in the PR.

  

---

  

<!-- TOC --><a name="releases-versioning"></a>
## Releases & Versioning

  

Production releases occur from main.
Tags, if used, should be created on main only.
Semantic versioning is recommended where applicable.

  


  

<!-- TOC --><a name="exceptions-support"></a>
## Exceptions & Support

 
If the workflow blocks urgent work, contact a maintainer or Code Owner and document any deviation clearly in the PR.