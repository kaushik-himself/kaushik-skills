---
name: stacked-mrs
description: Create, modify, or merge stacked GitLab MRs in butlerinc/butler. Covers git-spice, glab, fast landing of large stacks with GitLab merge trains, and parallel work across stack layers.
---

# Stacked MRs

## Overview

Stacked MRs let large features land in reviewable increments. Each branch targets the previous one. Use **git-spice** (`gs`) to manage rebasing and submission. Use **glab** to create/update MRs.

## Branch Naming Convention

```
feat/<feature-name>-mr1   → master
feat/<feature-name>-mr2   → feat/<feature-name>-mr1
feat/<feature-name>-mr3   → feat/<feature-name>-mr2
...
```

Optionally a base tracking branch with no number:
```
feat/<feature-name>        (unpublished, local only)
```

## MR Description Template

Every MR must have these three sections (from AGENTS.md):

```
## Description
- [bullet-point specific changes, explain WHAT/WHY]

## Testing Performed
uv run pytest -m <marker> <path>

## Linear Issue Link
EVE-XXXX
```

## Workflows

### 1. Creating a New Stack

```bash
# Initialize git-spice for the repo (once per repo)
gs repo init

# Start stack from master
git checkout master && git pull
git checkout -b feat/my-feature-mr1

# Work, commit...

# Create next layer
gs branch create feat/my-feature-mr2   # targets mr1 automatically

# Submit all MRs in one shot
gs stack submit
```

Or manually with glab (targets previous branch):
```bash
glab mr create -t "feat: [1/3] description" -d "..." -b feat/my-feature-mr1 --web
```

### 2. Amending an Earlier MR in the Stack

```bash
git checkout feat/my-feature-mr2   # earlier branch
# make fixes, commit

gs stack restack                    # rebases mr3, mr4, ... automatically
gs stack submit                     # force-pushes all, updates MRs
```

### 3. Merging the Stack

For large reviewed stacks, use the [merge train workflow](references/merge-trains.md) to run eligible layers' pipelines in parallel and land them in order on `master`. Keep the existing MRs and required checks. Queue layers together only when each carries its own reviewed change and can safely land if another entry drops out. Use the bottom-up workflow for layers that need a predecessor to land first.

For a small stack, record the child's original diff base and head, then merge the lowest eligible MR into `master` through GitLab and wait for it to land. Butler squash-merges, so the child can still contain the old parent commits. Restack the child to move only its own changes onto `master`. If any layers were already prepared or queued for the train, use the [scoped fallback](references/merge-trains.md#handle-hard-dependencies) for the waiting MR.

```bash
git switch feat/my-feature-mr2 && gs repo sync --restack
```

Check that git-spice now shows `master` as the child's base before running `gs stack submit`. If git-spice does not recognize the merged MR, use the [scoped fallback](references/merge-trains.md#handle-hard-dependencies) with the child's original reviewed diff. Verify that the published MR targets `master` and its diff contains only its own changes. Recheck approvals and CI for the published head. Repeat bottom-up.

### 4. Checking Stack State

```bash
gs log short      # visual tree of current stack
gs stack status   # sync state with remote
```

### 5. Parallel Agent Work Across Stack Layers

When I need to make independent changes to multiple layers simultaneously:
- Use `isolation: "worktree"` on each subagent
- Each agent works on its own branch layer in a separate worktree
- After agents complete: `gs stack restack` to reconnect

```
# Example: agents working on mr2 and mr3 simultaneously
Agent A → worktree on feat/my-feature-mr2
Agent B → worktree on feat/my-feature-mr3
# After both complete:
gs stack restack && gs stack submit
```

## glab Quick Reference

```bash
# Create MR targeting specific branch
glab mr create -t "title" -d "description" -b <target-branch> --web

# Update existing MR description
glab mr update <id> --description "new desc"

# Retarget MR to different base
glab mr update <id> --target-branch master

# View stack MRs
glab mr list --search "<feature-name>"
```

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Forgetting to restack after amending | Always run `gs stack restack` after any commit to a non-tip branch |
| Creating MR with wrong target | Use `glab mr update <id> --target-branch <correct-base>` |
| Force-pushing without retargeting | Retarget first, then `gs stack submit` |
| Linear Issue as full URL | Just use the identifier: `EVE-2109`, not a URL |

## GitLab MCP Integration

With the `gitlab` MCP server active, I can read/update MRs directly:
- Check MR status before retargeting
- Verify target branch assignments across the stack
- Read MR comments without leaving the session
