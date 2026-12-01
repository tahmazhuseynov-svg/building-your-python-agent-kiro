# Test session 3

<!--
src/notifications_manager.py
[HIGH] The class declares a singleton slot, Instance = None (line 4). This breaks ADR-004 (Inject dependencies via constructors, Accepted). The architecture reviewer rated it LOW because the diff never assigns Instance. I kept the higher rating from the other reviewer.
[MEDIUM] RequestPermission calls ui_prompt_for_permission(), which is neither imported nor defined, so it raises NameError unless it is a hidden global (line 11). It is also a hidden dependency, which breaks ADR-004 (Inject dependencies via constructors, Accepted).
[MEDIUM] pendingNotifications = [] is a mutable class attribute shared by all instances. ScheduleNotification appends to it in place (lines 8, 17), so notifications leak between instances. Create the list in __init__.
[MEDIUM] ScheduleNotification accepts Date but never uses it, so nothing is scheduled (line 15).
[MEDIUM] No method has type hints on its parameters or return type (lines 10, 15, 20, 24, 27). This breaks app-conventions rule 2 (Type hints).
[LOW] The class name notifications_manager is not PascalCase (line 2). This breaks app-conventions rule 1 (Naming).
[LOW] The public class has no docstring (line 2). The # comment on line 1 does not count. This breaks app-conventions rule 3 (Docstrings).
[LOW] These names are not snake_case (app-conventions rule 1, Naming):
Attributes Instance, Granted and pendingNotifications (lines 4, 6, 8, 12, 17, 21, 25).
Methods RequestPermission, ScheduleNotification, CancelAll and GetPending (lines 10, 15, 20, 24).
Parameters Title, Body and Date (line 15).
Summary
Findings: HIGH: 1, MEDIUM: 4, LOW: 3
Top finding: the singleton slot Instance = None (line 4) breaks ADR-004.
Readiness: blocking issues are the singleton slot, the undefined ui_prompt_for_permission, the shared mutable list, the unused Date parameter and the missing type hints. A human reviewer must still approve.
Security found no issues. I added the entry for this review to review_history.md.

Post this review as a comment on PR #2? Reply yes or post to publish.
-->

