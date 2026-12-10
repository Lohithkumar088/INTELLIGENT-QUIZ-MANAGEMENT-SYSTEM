# Test strategy

## Layers

1. **Unit/service:** answer comparison, score percentage boundaries, empty quiz score, offline question fallback.
2. **View integration:** Django client requests with ORM rows, session state, redirects, templates, and saved model effects.
3. **Security-focused:** login requirements, CSRF/method enforcement, ownership checks, input validation, duplicate submission handling, and private dashboard scoping.
4. **Operational:** Django system checks, migration consistency, Ruff, Bandit, and `pip-audit`.

## Test data and isolation

Every `TestCase` uses per-test database isolation and creates synthetic rows. Tests do not use real accounts or provider credentials. Provider calls are avoided or patched. There are no arbitrary sleeps or live paid API calls.

## Assertions

Assertions check rendered content/redirect destinations, session state, record counts and values, response status, feedback ownership, score, and completion behavior. Where a test is named for rejection, it checks the invalid state is not persisted or exposed.

## Coverage goals and limitations

The endpoint target is one or more tests per app-owned route pattern. That route-level count does not imply every method, branch, data boundary, concurrency case, or template path is covered. The requested 90% business-logic coverage is treated as a target; actual percentage and uncovered modules are reported in [TEST_REPORT.md](TEST_REPORT.md) and [FINAL_VALIDATION_REPORT.md](../FINAL_VALIDATION_REPORT.md).

Concurrency, large data loads, browser accessibility, and real deployment/provider calls are not covered by this unit/integration suite.
