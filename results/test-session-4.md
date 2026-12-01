# Test session 4

<!--
Review of 
pr-03-security.diff
, which I used as a local sample instead of fetching from GitHub. Line numbers are counted from the diff text and may be off by a line or two.

src/api_client.py
[HIGH] The production API key is hardcoded in API_KEY (line 6) and sent as the Bearer token in get and post. — Security check: hardcoded secrets. ADR-002 (Load configuration from the environment).
[HIGH] The admin credentials are hardcoded in ADMIN_USER (line 9) and ADMIN_PASS (line 10). fetch_admin_stats uses them for basic auth (line 27). — Security check: hardcoded secrets. ADR-002 (Load configuration from the environment).
[MEDIUM] The caller-supplied user_id goes into the query params (line 17) with no validation of format or length. — Security check: unvalidated user input.
[LOW] BASE_URL (line 5) and the internal admin stats URL (line 26) are hardcoded config values. — ADR-002 (Load configuration from the environment).
[LOW] The diff removes the class docstring from ApiClient (line 4). — app-conventions rule 3: Docstrings.
[LOW] The public method get has no docstring (line 12). — app-conventions rule 3: Docstrings.
src/login_service.py
[HIGH] debug_log_in (lines 20-21) is a debug entrypoint that signs in as an admin with no caller credentials. — Security check: debug code in production.
[HIGH] debug_log_in hardcodes an admin password in the sign_in call (line 21). — Security check: hardcoded secrets. ADR-002 (Load configuration from the environment).
[HIGH] log_in replaces an empty password with a hardcoded QA password (line 12). An empty password therefore authenticates as the QA account. — Security check: hardcoded secrets. ADR-002 (Load configuration from the environment).
[LOW] log_in falls back to a hardcoded QA email (line 11). — ADR-002 (Load configuration from the environment).
Summary
Findings: HIGH: 5, MEDIUM: 1, LOW: 4
Top finding: the production API key and admin credentials are hardcoded in 
api_client.py
.
Readiness: blocking issues. Remove all hardcoded credentials, delete debug_log_in, remove the QA fallback in log_in, and validate user_id. Rotate any credentials that were exposed. A human reviewer must still approve.
ADR-003 (Repository pattern) has status Superseded and no successor ADR exists. I raised no finding against it. LoginService still goes through _auth_repository.

I appended an entry to review_history.md.

Post this review as a comment on PR #3? Reply yes or post to publish.
-->

