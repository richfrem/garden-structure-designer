# Installing Garden Structure Designer (Project-Scoped APM)

Install `garden-structure-designer` at **project scope** using [Microsoft APM](https://microsoft.github.io/apm/). Do **not** install this domain plugin globally (`--global`), so non-garden repositories stay free of context bloat and routing collisions.

## Prerequisites

- **APM CLI**: `0.40.1+` (`apm --version`)
- **Python**: `3.11+` (`pip install -r plugins/garden-structure-designer/requirements-core.txt`)
- **Node.js & `npx`**: `18+` (for `npx -y sculta-3d` Stage 3.5 pre-flight and `npx -y md-to-pdf` Stage 7 compilation)
- **Rust / Cargo** *(optional)*: `1.75+` for building `cadcraft-cli` from `vendor/cadcraft`

## Project-Scoped Installation

### 1. From This Repository (Local Development)

Inside this repository root, install the local plugin at project scope:

```bash
# Preview target directories before writing
apm targets

# Install local plugin at project scope (pinned inside apm.yml / apm.lock.yaml)
apm install ./plugins/garden-structure-designer
```

### 2. From GitHub in Another Consuming Project

Always pin to a release tag or commit SHA (never an unpinned branch):

```bash
# Initialize project apm.yml if not already present
apm init -y

# Install pinned release at project scope (never --global)
apm install richfrem/garden-structure-designer/plugins/garden-structure-designer#<tag-or-commit-sha>
```

For CI or reproducible installs, commit `apm.yml` and `apm.lock.yaml` together and run:

```bash
apm install --frozen
```

## Consumer `.gitignore` Hygiene

Consuming repositories should ignore APM-deployed harness directories so only `apm.yml` and `apm.lock.yaml` are committed:

```gitignore
.agents/
.claude/skills/
.claude/agents/
.codex/
.github/agents/
apm_modules/
```

## Verifying the Installation

```bash
apm list
apm audit --ci
python3 plugins/garden-structure-designer/.apm/skills/orchestrating-garden-designs/scripts/orchestrating_garden_designs.py --check-session
```
