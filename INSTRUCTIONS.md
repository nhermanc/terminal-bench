# Contributing to Terminal-Bench

This guide walks you through creating and submitting benchmark tasks for Terminal-Bench.

## Overview

Terminal-Bench collects challenging terminal-based tasks that can be solved by human experts but cannot be solved by current AI agents (specifically Claude Sonnet 4.5). Your contribution helps measure AI progress on real-world terminal tasks.

## Prerequisites

1. **Python 3.11+** installed
2. **uv** package manager: `curl -LsSf https://astral.sh/uv/install.sh | sh`
3. **Harbor CLI** (optional but recommended): See [Harbor installation](https://github.com/laude-institute/harbor)

## Step 1: Set Up Your Environment

```bash
# Clone the repository
git clone https://github.com/YOUR-ORG/terminal-bench.git
cd terminal-bench

# Install dependencies
uv sync

# Create a new branch for your task
git checkout -b add-task-my-task-name
```

## Step 2: Create Your Task

Use the CLI tool to scaffold your task:

```bash
uv run python -m scripts.cli.create_task \
  --name my-task-name \
  --category software_engineering \
  --difficulty hard \
  --author your-github-username \
  --author-email your@email.com \
  --description "Brief description of what the task tests"
```

### Available Options

**Categories:**
- `software_engineering` - Code writing, debugging, refactoring
- `data_science` - Data processing, analysis, ML tasks
- `devops` - Infrastructure, deployment, CI/CD
- `security` - Security analysis, vulnerability assessment
- `debugging` - Finding and fixing bugs
- `refactoring` - Code improvement and modernization
- `testing` - Test writing and verification
- `documentation` - Technical writing tasks
- `other` - Tasks that don't fit above categories

**Difficulties:**
- `easy` - 15-60 minutes for an expert
- `medium` - 30-120 minutes for an expert
- `hard` - 60-240 minutes for an expert
- `expert` - 120-480 minutes for an expert

## Step 3: Define Your Task

After scaffolding, you'll have these files to edit:

### 3.1 Edit `instruction.md`

This is the prompt shown to the AI agent. Write clear, unambiguous instructions:

```markdown
# Task Title

[Clear description of what needs to be done]

## Requirements

1. [Specific requirement 1]
2. [Specific requirement 2]
3. [More requirements...]

## Expected Output

[Describe what success looks like]

## Constraints

- [Any limitations or restrictions]
```

**Tips for good instructions:**
- Be specific and unambiguous
- Include all information needed to complete the task
- Specify exact file paths and formats
- Don't give hints that make the task too easy

### 3.2 Edit `environment/Dockerfile`

Set up the execution environment:

```dockerfile
FROM python:3.12-slim-bookworm

# Install dependencies your task needs
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Add any files your task needs
# COPY data/ /app/data/

CMD ["/bin/bash"]
```

**Important:** Use specific version tags (e.g., `python:3.12-slim-bookworm`), not `:latest`.

### 3.3 Implement `solution/solve.sh`

Write the reference solution that proves your task is solvable:

```bash
#!/bin/bash
set -e

# Your reference solution here
# This MUST pass all tests in test_outputs.py

echo "Starting solution..."

# Example: Create required output
python3 << 'EOF'
# Python code here
EOF

echo "Solution complete."
```

**The oracle solution must:**
- Complete the task as specified in `instruction.md`
- Pass all tests in `test_outputs.py`
- Be a legitimate solution (no test manipulation)

### 3.4 Write `tests/test_outputs.py`

Create pytest assertions to verify task completion:

```python
"""Tests for my-task."""

from pathlib import Path


def test_output_file_exists():
    """Verify the expected output file was created."""
    output = Path("/app/output.txt")
    assert output.exists(), "Output file not created"


def test_output_content():
    """Verify the output content is correct."""
    content = Path("/app/output.txt").read_text()
    assert "expected value" in content, "Output missing expected content"


def test_no_errors():
    """Verify no error files were created."""
    errors = Path("/app/errors.log")
    if errors.exists():
        assert errors.stat().st_size == 0, f"Errors found: {errors.read_text()}"
```

**Test guidelines:**
- Test actual completion, not just file existence
- Include multiple assertions for thoroughness
- Provide helpful error messages
- Don't make tests bypassable

### 3.5 Review `tests/test.sh`

The default test runner should work for most cases. Modify only if you need special setup:

```bash
#!/bin/bash
set -e

# Install uv
curl -LsSf https://astral.sh/uv/0.9.5/install.sh | sh
source $HOME/.local/bin/env

# Run pytest
uvx -p 3.12 -w pytest==8.4.1 -w pytest-json-ctrf==0.3.5 \
  pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA

# Write reward
if [ $? -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
```

## Step 4: Validate Your Task

```bash
# Check task structure
uv run python -m scripts.validation.validate_task ./tasks/YYYY-MM-DD-yourname-my-task

# Expected output: "Task validation PASSED"
```

Fix any errors before proceeding.

## Step 5: Test Locally (Recommended)

If you have Harbor installed:

```bash
# Test oracle - MUST PASS
harbor run -p ./tasks/YYYY-MM-DD-yourname-my-task -a oracle
# Expected: reward = 1.0

# Test Claude - SHOULD FAIL (for task to be accepted)
Pushing a commit or opening a PR will trigger CI with Claude trying to solve your task.

Alternatively, check manually:
harbor run -p ./tasks/YYYY-MM-DD-yourname-my-task -a claude-code \
  -m anthropic/claude-sonnet-4-5-20250929 \
  --ek "ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY"
# Expected: reward = 0.0
```

## Step 6: Submit Your PR

```bash
# Commit your task
git add tasks/YYYY-MM-DD-yourname-my-task/
git commit -m "Add task: my-task-name"

# Push and create PR
git push -u origin add-task-my-task-name
gh pr create --title "Add task: my-task-name" --body "$(cat << 'EOF'
## Task Description
[Brief description of what this task tests]

## Category
software_engineering

## Difficulty
hard

## Checklist
- [ ] `instruction.md` is clear and unambiguous
- [ ] `solve.sh` completes the task correctly
- [ ] `test_outputs.py` has meaningful assertions
- [ ] Validation passes locally
- [ ] Oracle passes (if tested with Harbor)
- [ ] Claude fails (if tested with Harbor)
EOF
)"
```

## Contributor Workflow Diagram

```mermaid
flowchart TB
    subgraph create [Task Creation]
        A[Run create_task CLI] --> B[Edit instruction.md]
        B --> C[Configure Dockerfile]
        C --> D[Implement solve.sh]
        D --> E[Write test_outputs.py]
    end

    subgraph local [Local Testing]
        E --> F[Run validator]
        F --> G{Validation passes?}
        G -->|No| B
        G -->|Yes| H[Test oracle locally]
        H --> I{Oracle passes?}
        I -->|No| D
        I -->|Yes| J[Test Claude locally]
        J --> K{Claude fails?}
        K -->|No - too easy| B
        K -->|Yes| L[Ready for PR]
    end

    subgraph ci [CI Pipeline]
        L --> M[Submit PR]
        M --> N{CI Validation}
        N -->|Fail| O[Fix issues]
        O --> M
        N -->|Pass| P{Oracle test}
        P -->|Fail| O
        P -->|Pass| Q{Claude test}
        Q -->|Claude solves| R[Reject - too easy]
        Q -->|Claude fails| S[Accept & Merge]
    end
```

## Tips for Creating Good Tasks

### What Makes a Good Task

- **Requires reasoning**: Not just pattern matching or lookup
- **Domain expertise**: Tests real skills experts have
- **Verifiable output**: Clear success/failure criteria
- **Isolated environment**: Self-contained, no external dependencies

### Common Mistakes to Avoid

1. **Too vague instructions** - AI will guess wrong, unfair test
2. **Trivial tasks** - Claude will solve them easily
3. **Impossible tasks** - Even your oracle won't work
4. **External dependencies** - API calls, internet access break isolation
5. **Non-deterministic tests** - Flaky tests waste everyone's time

### Task Ideas by Category

**Software Engineering:**
- Implement a complex algorithm with edge cases
- Debug a subtle concurrency issue
- Optimize code under specific constraints

**DevOps:**
- Write complex shell scripts with error handling
- Configure multi-service Docker setups
- Parse and transform log files

**Security:**
- Identify vulnerabilities in code snippets
- Write secure implementations of common patterns
- Analyze malware behavior (in sandbox)

## Getting Help

- Open an issue for questions
- Check existing tasks in `tasks/` for examples
- Reference the `hello-world` task as a template

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
