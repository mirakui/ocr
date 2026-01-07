<!--
Sync Impact Report
==================
Version change: 0.0.0 (template) → 1.0.0 (initial ratification)
Modified principles: N/A (initial creation)
Added sections:
  - Core Principles (5 principles)
  - Technical Standards
  - Development Workflow
  - Governance
Removed sections: N/A
Templates requiring updates:
  - .specify/templates/plan-template.md: ✅ Already aligned (Constitution Check section exists)
  - .specify/templates/spec-template.md: ✅ Already aligned (user stories, requirements structure)
  - .specify/templates/tasks-template.md: ✅ Already aligned (TDD note, phase structure)
Follow-up TODOs: None
-->

# PDF to Markdown CLI Constitution

## Core Principles

### I. Test-First Development (NON-NEGOTIABLE)

Test-Driven Development (TDD) in the t_wada style is mandatory for all feature implementation.

**MUST requirements:**
- Tests MUST be written before implementation code
- Tests MUST fail before implementation begins (Red phase)
- Implementation MUST make tests pass with minimal code (Green phase)
- Code MUST be refactored only after tests pass (Refactor phase)
- All tests, linter, formatter, and build MUST pass before work is considered complete

**Rationale:** TDD ensures design emerges from requirements, catches regressions early, and produces maintainable code with confidence.

### II. CLI Interface Protocol

All functionality MUST be exposed through a clean command-line interface.

**MUST requirements:**
- Input via command-line arguments and stdin
- Output via stdout (results) and stderr (errors/logs)
- Exit codes MUST follow conventions: 0 = success, 1 = user error, 2 = system error
- Help text (`--help`) MUST be self-documenting and sufficient for first-time users
- Version information (`--version`) MUST be available

**Rationale:** Text-based I/O ensures scriptability, composability with other tools, and debuggability.

### III. Graceful Degradation

The system MUST handle failures gracefully and provide actionable feedback.

**MUST requirements:**
- External API failures MUST trigger retry with exponential backoff (default: 3 attempts)
- Partial failures MUST NOT abort entire operations when continuation is meaningful
- Failed components MUST be clearly marked in output (e.g., `<!-- Page N: Conversion failed -->`)
- Error messages MUST explain what went wrong and suggest remediation when possible

**Rationale:** Real-world systems encounter failures; graceful handling maximizes value delivered even in adverse conditions.

### IV. Simplicity & YAGNI

Start simple and add complexity only when proven necessary.

**MUST requirements:**
- Features MUST NOT be added speculatively ("You Aren't Gonna Need It")
- Dependencies MUST be justified with clear rationale and alternatives considered
- Code MUST be deleted rather than commented out or hidden behind flags
- Configuration options MUST have sensible defaults; advanced options are secondary

**SHOULD guidelines:**
- Prefer standard library over external dependencies when comparable
- Prefer composition over inheritance
- Prefer explicit over implicit behavior

**Rationale:** Complexity is the primary cost of software; every addition must earn its place.

### V. File Preservation

Files MUST NOT be deleted directly; they MUST be moved to designated archive locations.

**MUST requirements:**
- Unnecessary files MUST be moved to `.cctmp/trash/` (not deleted)
- Scratch/debug scripts MUST be placed in `.cctmp/scratch/`
- Research and review documents MUST be placed in `.cctmp/docs/`
- Git history MUST NOT be rewritten on shared branches

**Rationale:** Preserves context and enables recovery; prevents accidental data loss.

## Technical Standards

**Language**: Python 3.11+
**Package Management**: uv (preferred) or pip
**Testing**: pytest with coverage targets
**Formatting**: Consistent style enforced by formatter (e.g., black, ruff)
**Type Checking**: Type hints encouraged; mypy/pyright for validation
**Dependencies**: Minimal, justified, permissively licensed (MIT, Apache-2.0, BSD preferred)

## Development Workflow

### Git Commit Standards

- Commit messages MUST follow Conventional Commits format
- Commit messages MUST be in English
- If original prompt was in Japanese, include original text in commit body
- Each commit SHOULD represent a logical, atomic change

### Quality Gates

Before considering work complete:

1. [ ] All tests pass (`pytest`)
2. [ ] Linter passes (no errors)
3. [ ] Formatter applied (no changes needed)
4. [ ] Build succeeds (if applicable)
5. [ ] Manual smoke test of primary use case

### Code Review Focus Areas

- Constitution principle compliance
- Test coverage for new functionality
- Error handling completeness
- Documentation clarity

## Governance

This constitution supersedes all other development practices within this project.

**Amendment Process:**
1. Propose change with rationale
2. Document impact on existing code/practices
3. Update constitution with new version number
4. Update dependent templates if affected
5. Communicate changes to all contributors

**Compliance:**
- All code changes MUST be verified against constitution principles
- Complexity violations MUST be justified in plan.md Complexity Tracking section
- Non-compliance MUST be flagged during code review

**Version**: 1.0.0 | **Ratified**: 2026-01-07 | **Last Amended**: 2026-01-07
