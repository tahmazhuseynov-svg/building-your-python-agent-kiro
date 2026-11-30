---
name: "app-conventions"
description: "Python application-code conventions (naming, type hints, docstrings, error handling). Load when reviewing non-test Python files: files under src/ or any .py file that is not under tests/, not named test_*.py or *_test.py, and does not import pytest."
---

## Rules

1. **[LOW] Naming.** Classes use `PascalCase`; functions, methods, variables and modules use `snake_case`; constants use `UPPER_SNAKE_CASE`. Internal attributes start with a single underscore. No single-letter names except loop indices and comprehensions.
2. **[MEDIUM] Type hints.** Every public function and method annotates all parameters and its return type, including `-> None`.
3. **[LOW] Docstrings.** Every public class and every public function longer than five lines has a docstring stating what it does.
4. **[MEDIUM] Error handling.** No bare `except:` and no `except Exception` that only swallows or stringifies the error. Catch the narrowest exception type, and either handle it meaningfully or re-raise. Never `pass` in an `except` block without a comment explaining why.
5. **[LOW] Leftovers.** No `print()` debugging, commented-out code, or `TODO` without an issue reference in application code.

## Template

Compliant:

```python
class RideHistoryService:
    """Loads a rider's recent trips through the ride repository."""

    def __init__(self, ride_repository: RideRepository) -> None:
        self._ride_repository = ride_repository

    def load_rides(self) -> list[Ride]:
        try:
            return self._ride_repository.recent_rides()
        except RepositoryTimeout as exc:
            raise RideHistoryUnavailable() from exc
```

Non-compliant:

```python
class rideHistory:                      # [LOW] class not PascalCase, no docstring
    def LoadRides(self, repo):          # [LOW] method not snake_case; [MEDIUM] no type hints
        try:
            return repo.recent_rides()
        except:                         # [MEDIUM] bare except swallows the error
            print("failed")             # [LOW] print debugging
            return []
```
