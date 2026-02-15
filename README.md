# Terminal-Bench-Eval

Crowdsourcing repository for Terminal-Bench tasks using Harbor's native format.

## Overview

This repository collects community-contributed benchmark tasks for evaluating AI agents on terminal-based challenges. Tasks are submitted via pull requests and validated using [Harbor](https://github.com/laude-institute/harbor).

**Key Features:**
- Harbor-native task format for compatibility with Terminal-Bench evaluation
- Automated PR validation with structure checks and oracle tests
- CLI tools for scaffolding and validating tasks
- Community-driven task collection

## Quick Start

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager
- [Harbor CLI](https://github.com/laude-institute/harbor) (optional, for running tests)

### Installation

```bash
git clone https://github.com/YOUR-ORG/terminal-bench-template.git
cd terminal-bench-template
uv sync
```

### Create a New Task

```bash
# Scaffold a new task with all required files
uv run python -m scripts.cli.create_task \
  --name my-task \
  --category software_engineering \
  --difficulty medium \
  --author yourname

# Available categories:
#   software_engineering, data_science, devops, security,
#   debugging, refactoring, testing, documentation, other

# Available difficulties:
#   easy, medium, hard, expert
```

### Validate Your Task

```bash
# Check task structure and required files
uv run python -m scripts.validation.validate_task ./tasks/YYYY-MM-DD-yourname-my-task
```

Push a commit to let the github workflows verify if the task is passing.

### Test with Harbor (Optional)

```bash
# Test that your reference solution works (oracle should PASS)
harbor run -p ./tasks/your-task -a oracle

# Test that Claude cannot solve it (Claude should FAIL for acceptance)
Pushing a commit or opening a PR will trigger CI with Claude trying to solve your task.

Alternatively, check manually:
harbor run -p ./tasks/your-task -a claude-code \
  -m anthropic/claude-sonnet-4-5-20250929 \
  --ek "ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY"
```

## Task Structure

Each task must contain these files:

```
tasks/YYYY-MM-DD-username-task-name/
├── task.toml              # Task metadata (author, difficulty, timeouts)
├── instruction.md         # Task prompt shown to AI agent
├── environment/
│   └── Dockerfile         # Docker environment for task execution
├── solution/
│   └── solve.sh           # Reference solution (must pass tests)
└── tests/
    ├── test.sh            # Test runner (writes reward.txt)
    └── test_outputs.py    # Pytest assertions
```

## Acceptance Criteria

For a task to be accepted into the benchmark:

| Check | Required Result | Why |
|-------|-----------------|-----|
| **Validation** | PASS | Task structure is correct |
| **Oracle (solve.sh)** | PASS (reward=1.0) | Proves task is solvable |
| **Claude Agent** | FAIL (reward=0.0) | Proves task is challenging |

Tasks that Claude can solve are too easy for the benchmark.

## Contributing

See [INSTRUCTIONS.md](INSTRUCTIONS.md) for detailed contribution guidelines.

## Repository Structure

```
terminal-bench/
├── tasks/                 # Submitted benchmark tasks
├── scripts/
│   ├── cli/              # Task creation CLI
│   └── validation/       # Task validation tools
├── .github/
│   └── workflows/        # PR validation automation
├── registry.json         # Harbor registry configuration
└── pyproject.toml        # Project configuration
```

## License

MIT
