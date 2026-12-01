# PR-02 output

- Input: `samples/pr-02-style.diff`
- Command: `kiro-cli chat --no-interactive --trust-tools=read,grep,invoke_sub_agent "/review-pr 2"`
- Session: `sess_8fd321bd-eb3a-45e9-9045-fd41188ed71c`
- Post prompt: answered no (non-interactive run; nothing was posted)

---

## src/notifications_manager.py

- [HIGH] `RequestPermission` calls `ui_prompt_for_permission()` (line 11). It is a hidden global dependency, and it is neither defined nor imported in the diff, so it raises `NameError` at runtime. Pass the prompt in through a constructor. This breaks ADR-004 (Inject dependencies via constructors, Accepted).
- [MEDIUM] `RequestPermission` has no type hints on `completion` or the return value (line 10). This breaks app-conventions rule 2 (Type hints).
- [MEDIUM] `ScheduleNotification` has no type hints on `Title`, `Body` or `Date`, and no return annotation (line 15). This breaks app-conventions rule 2.
- [MEDIUM] `CancelAll` has no `-> None` annotation (line 20). This breaks app-conventions rule 2.
- [MEDIUM] `GetPending` has no type hints on `completion` or the return value (line 24). This breaks app-conventions rule 2.
- [MEDIUM] `update_badge` has no type hint on `count` and no `-> None` (line 27). This breaks app-conventions rule 2.
- [LOW] Class `notifications_manager` is not PascalCase. It should be `NotificationsManager` (line 2). This breaks app-conventions rule 1 (Naming).
- [LOW] The class has no docstring. The `#` comment on line 1 does not count (line 2). This breaks app-conventions rule 3 (Docstrings).
- [LOW] `Instance = None` is not snake_case and is a singleton-style slot that nothing uses (line 4). This breaks app-conventions rule 1 and ADR-004, which disallows global singletons.
- [LOW] `Granted` is not snake_case (line 6, also used on line 12). This breaks app-conventions rule 1.
- [LOW] `pendingNotifications` is camelCase (line 8, also used on lines 17, 21 and 25). This breaks app-conventions rule 1.
- [LOW] `pendingNotifications = []` is a mutable class attribute shared by all instances (line 8). `ScheduleNotification` appends to the shared list (line 17), but `CancelAll` rebinds it on the instance (line 21), so the two behave differently. No listed team rule covers this. It is a clarity and behavior issue.
- [LOW] Method `RequestPermission` is not snake_case (line 10). This breaks app-conventions rule 1.
- [LOW] Method `ScheduleNotification` and its parameters `Title`, `Body` and `Date` are not snake_case (line 15). This breaks app-conventions rule 1.
- [LOW] Method `CancelAll` is not snake_case (line 20). This breaks app-conventions rule 1.
- [LOW] Method `GetPending` is not snake_case (line 24). This breaks app-conventions rule 1.
- [LOW] The `Date` parameter is never used, so nothing is scheduled for a time (line 15). No listed team rule covers this. It is a clarity and behavior issue.

Security: no issues found.

## Summary

- Findings: HIGH: 1, MEDIUM: 5, LOW: 11
- Top finding: `RequestPermission` depends on an undefined global `ui_prompt_for_permission()` (line 11). This breaks ADR-004 and raises `NameError` at runtime.
- Readiness: blocking issues. Fix the HIGH finding and the missing type hints before merge. A human reviewer must still approve.

Notes:
- This is a sample PR read from `samples/pr-02-style.diff`. GitHub was not called.
- The reviewers could not load some skills because of a permission error, so they read the rule files directly. The ADR-004 severity is based on the ADR text.
- The security reviewer rated the `ui_prompt_for_permission()` finding LOW. I kept the architecture reviewer's HIGH, the higher severity.
Post this review as a comment on PR #2? Reply **yes** or **post** to publish.

This session is non-interactive, so I can't wait for a reply. Nothing has been posted to GitHub. I added the review to `review_history.md`.
