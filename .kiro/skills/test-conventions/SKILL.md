---
name: "test-conventions"
description: "Python test-code conventions (test naming, fixtures, isolation). Load only when reviewing test code: files under tests/, files named test_*.py or *_test.py, or files that import pytest."
---

## Rules

1. **[LOW] Naming.** Test files are named `test_<module>.py`. Test functions are named `test_<unit>_<behavior>`, so the name says what is being checked, for example `test_load_rides_returns_recent_rides_from_repository`.
2. **[LOW] Structure.** Each test follows arrange / act / assert, separated by blank lines, and checks one behavior.
3. **[MEDIUM] Fixtures.** Setup shared by two or more tests goes in a `pytest` fixture (in the test file or `conftest.py`), not copied between tests. Fixtures do not depend on test execution order.
4. **[MEDIUM] Isolation.** Tests do not make real network, database, or file-system calls, and do not read real environment secrets. Dependencies are passed in as mocks or fakes through the constructor (see ADR-004); do not monkeypatch module globals. Tests do not share mutable state.
5. **[MEDIUM] Assertions.** Every test asserts something. No `assert True`, no tests that only check that no exception was raised unless that is the stated behavior.

## Template

Compliant:

```python
from unittest.mock import Mock

from src.ride_history_service import RideHistoryService


def test_load_rides_returns_recent_rides_from_repository() -> None:
    ride_repository = Mock()
    ride_repository.recent_rides.return_value = ["ride-1", "ride-2"]
    service = RideHistoryService(ride_repository)

    rides = service.load_rides()

    assert rides == ["ride-1", "ride-2"]
```

Non-compliant:

```python
import src.ride_history_service as module


def test1():                                        # [LOW] name doesn't describe behavior
    module.api_client = RealApiClient()             # [MEDIUM] monkeypatches a global; real network call
    rides = module.RideHistoryService().load_rides()
    print(rides)                                    # [MEDIUM] no assertion
```
