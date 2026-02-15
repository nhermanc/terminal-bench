## Task Submission

**Task Name:** <!-- e.g., my-task-name -->

**Category:** <!-- software_engineering, data_science, devops, security, debugging, refactoring, testing, documentation, other -->

**Difficulty:** <!-- easy, medium, hard, expert -->

## Description

<!-- Brief description of what this task tests and why it's challenging -->

## Acceptance Checklist

Please ensure all items are checked before submitting:

### Task Structure
- [ ] Task directory follows naming convention: `YYYY-MM-DD-username-task-name`
- [ ] All 6 required files are present:
  - [ ] `task.toml` with valid Harbor schema
  - [ ] `instruction.md` with clear, unambiguous instructions
  - [ ] `environment/Dockerfile` with specific version tags (no `:latest`)
  - [ ] `solution/solve.sh` with working reference solution
  - [ ] `tests/test.sh` that writes to `/logs/verifier/reward.txt`
  - [ ] `tests/test_outputs.py` with meaningful test functions

### Local Validation
- [ ] `uv run python -m scripts.validation.validate_task ./tasks/my-task` passes
- [ ] No placeholder text (TODO, [Describe...]) remains in files

### Testing
- [ ] Oracle (`harbor run -p ./tasks/my-task -a oracle`) returns reward=1.0
- [ ] Claude agent test was run (should fail for acceptance)

### Quality
- [ ] Instructions are clear enough that a human expert can complete the task
- [ ] Tests verify actual task completion, not just file existence
- [ ] Task requires reasoning/expertise, not just pattern matching
- [ ] Environment is self-contained (no external API calls or internet required)

## Test Results (if available)

<!-- Paste oracle/claude test results here if you ran them locally -->

```
Oracle result:
Claude result:
```

## Additional Notes

<!-- Any additional context, edge cases, or notes for reviewers -->
