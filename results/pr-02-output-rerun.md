# PR-02 output (re-run with disclose_context trusted)

- Input: `samples/pr-02-style.diff`
- Command: `kiro-cli chat --no-interactive --trust-tools=read,grep,invoke_sub_agent,disclose_context "/review-pr 2"`
- Session: `sess_14701cc0-67cc-4212-b40f-338ff77de864`
- Post prompt: answered no (non-interactive run; nothing was posted)

---

## src/notifications_manager.py

Source: local sample `samples/pr-02-style.diff`. I did not fetch it from GitHub.

- [MEDIUM] `pendingNotifications = []` is a mutable class attribute (line 8). `ScheduleNotification` appends to it in place (line 17), so all instances share one list. A fix is to create the list in `__init__`. This is a behavior bug and not a named team rule.
- [MEDIUM] `RequestPermission` has no type hints on `completion` and no return annotation (line 10). Rule: app-conventions 2, Type hints.
- [MEDIUM] `ScheduleNotification` has no type hints on `Title`, `Body`, `Date` or its return (line 15). Rule: app-conventions 2, Type hints.
- [MEDIUM] `CancelAll` has no `-> None` return annotation (line 20). Rule: app-conventions 2, Type hints.
- [MEDIUM] `GetPending` has no type hints on `completion` and no return annotation (line 24). Rule: app-conventions 2, Type hints.
- [MEDIUM] `update_badge` has no type hints on `count` and no return annotation (line 27). Rule: app-conventions 2, Type hints.
- [LOW] `RequestPermission` calls the global `ui_prompt_for_permission()`, which is neither imported nor injected (line 11). Rule: ADR-004 "Inject dependencies via constructors" (Accepted).
- [LOW] `Instance = None` is a class-level singleton slot (line 4). Rule: ADR-004 "Inject dependencies via constructors" (Accepted).
- [LOW] Class `notifications_manager` is not PascalCase (line 2). Rule: app-conventions 1, Naming.
- [LOW] The public class has no docstring. The `#` comment on line 1 does not count (line 2). Rule: app-conventions 3, Docstrings.
- [LOW] Methods `RequestPermission`, `ScheduleNotification`, `CancelAll` and `GetPending` are not snake_case (lines 10, 15, 20, 24). Rule: app-conventions 1, Naming.
- [LOW] Parameters `Title`, `Body` and `Date` are not snake_case (line 15). Rule: app-conventions 1, Naming.
- [LOW] Attributes `Instance`, `Granted` and `pendingNotifications` are not snake_case (lines 4, 6, 8). `self.Granted` is also used on line 12. Rule: app-conventions 1, Naming.

Security: no findings. ADR-001, ADR-002 and ADR-003 do not apply to this diff.

## Summary

- Findings: HIGH: 0, MEDIUM: 6, LOW: 7
- Top finding: the shared mutable `pendingNotifications` list (line 8) and missing type hints on every public method.
- Readiness: no HIGH issues. The MEDIUM findings should be fixed before merge. A human reviewer must still approve.

I appended this review to `review_history.md`.

Post this review as a comment on PR #2? Reply **yes** or **post** to publish.

This session is non-interactive, so I have not posted anything. This is a local sample diff, so there is no GitHub PR to comment on.
