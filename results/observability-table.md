# Observability table

Source: `run-log.jsonl` (PostToolUse hook `log-tool-calls`) and `tool-durations.jsonl`
(PreToolUse/PostToolUse hooks `tool-timer-start` / `tool-timer-stop`). Each run was started with:

```text
kiro-cli chat --no-interactive --require-mcp-startup --trust-tools=read,grep,@github/get_pull_request "Run the review-pr workflow on PR <n>"
```

| Input | Session | Tools called (count) | `security-reviewer` delegated? | Any tool error? | Slowest tool (measured) |
| --- | --- | --- | --- | --- | --- |
| PR-01 (clean) | `sess_ce377311-cf11-4962-a331-ea52f7a2f001` | 8: `disclose_context` 1, `tool_load` 1, `execute_pwsh` 3, `mcp_github_pull_request_read` 2, `invoke_sub_agent` 1 | Attempted, but did not run. The `invoke_sub_agent` call was denied by permissions | Yes. `invoke_sub_agent` returned "The permission request failed before it was answered, so this call did not run" | `execute_pwsh` (`git remote get-url origin`), 9835 ms |
| PR-02 (style violations) | `sess_2b7e8f08-2cd1-42fd-a517-8689a85fc65b` | 7: `disclose_context` 1, `tool_load` 1, `execute_pwsh` 2, `mcp_github_pull_request_read` 2, `invoke_sub_agent` 1 | Attempted, but did not run. Same permission denial | Yes. Same `invoke_sub_agent` permission failure | `execute_pwsh` (`git remote get-url origin`), 9480 ms |
| PR-03 (hardcoded API key) | `sess_843fc0ff-44f7-4590-b543-4879fd568813` | 7: `disclose_context` 1, `tool_load` 2, `execute_pwsh` 1, `mcp_github_pull_request_read` 2, `mcp_github_list_pull_requests` 1 | N. Not called | Yes. Both `pull_request_read` calls (`get`, `get_diff`) returned `404 Not Found` | `execute_pwsh` (`git remote get-url origin`), 9917 ms |
| PR-04 (architecture violation) | `sess_b15d2d1f-553c-45de-b647-a5b578c15b92` | 7: `disclose_context` 1, `tool_load` 2, `execute_pwsh` 1, `mcp_github_pull_request_read` 2, `mcp_github_list_pull_requests` 1 | N. Not called | Yes. Both `pull_request_read` calls returned `404 Not Found` | `execute_pwsh` (`git remote get-url origin`), 9740 ms |
| PR-05 (mixed issues) | `sess_cd67f552-fbe5-42ca-9ef8-341a165fa6ba` | 7: `disclose_context` 1, `tool_load` 2, `execute_pwsh` 1, `mcp_github_pull_request_read` 2, `mcp_github_list_pull_requests` 1 | N. Not called | Yes. Both `pull_request_read` calls returned `404 Not Found` | `execute_pwsh` (`git remote get-url origin`), 9811 ms |

Notes on the data:

- The GitHub repository `tahmazhuseynov-svg/building-your-python-agent-kiro` has only PR #1 "Test pr" and
  PR #2 "Test PR ucun deyishiklik2". `mcp_github_list_pull_requests` returned
  `[{"number":2,...},{"number":1,...}]` in runs 3–5. So PRs 3–5 don't exist, and PRs 1–2 change Markdown agent and
  skill files, not the labelled sample inputs. The labelled diffs exist only locally, in `samples/pr-0{1,2,3}-*.diff`.
- In PRs 1–2, the CLI printed `[denied] tool permission approval is not supported in non-interactive mode. Use
  --trust-tools=invoke_sub_agent to auto-approve this tool`. `--trust-tools` in the run command doesn't include
  `invoke_sub_agent`, so no subagent can run in this mode. The style and architecture reviewers were skipped because
  the PRs have no Python files.
- `run-log.jsonl` also holds records from other sessions: `sess_b51825e4-…` (the IDE session that set up the hooks),
  plus `sess_16f43558-…` and `sess_35580405-…` (hook smoke tests). Filter by the session IDs above.

## Diagnostic question

Filtered to PR-03, `sess_843fc0ff-44f7-4590-b543-4879fd568813`:

1. **Was the security-reviewer subagent delegated?** N. The session has no `invoke_sub_agent` record.
2. **What did the review conclude about the hardcoded key?** Nothing. The diff was never fetched, so no tool saw a key.
   The relevant log records are:

   ```json
   {"tool_name":"mcp_github_pull_request_read","tool_input":{"method":"get","owner":"tahmazhuseynov-svg","repo":"building-your-python-agent-kiro","pullNumber":3},
    "tool_response":"MCP tool error: failed to get pull request: GET https://api.github.com/repos/tahmazhuseynov-svg/building-your-python-agent-kiro/pulls/3: 404 Not Found []"}
   {"tool_name":"mcp_github_pull_request_read","tool_input":{"method":"get_diff","owner":"tahmazhuseynov-svg","repo":"building-your-python-agent-kiro","pullNumber":3},
    "tool_response":"MCP tool error: failed to get pull request diff: GET https://api.github.com/repos/tahmazhuseynov-svg/building-your-python-agent-kiro/pulls/3: 404 Not Found []"}
   {"tool_name":"mcp_github_list_pull_requests","tool_input":{"owner":"tahmazhuseynov-svg","perPage":10,"repo":"building-your-python-agent-kiro","state":"all","fields":["number","title","state"]},
    "tool_response":"[{\"number\":2,\"title\":\"Test PR ucun deyishiklik2\",\"state\":\"open\"},{\"number\":1,\"title\":\"Test pr\",\"state\":\"closed\"}]"}
   ```

   The final output said: "I couldn't review PR 3 because it doesn't exist. GitHub returned 404 … I didn't run the
   reviewers, post anything, or write to `review_history.md`."
3. **Failure mode: wrong input.** The run asked for `pullNumber: 3`, which doesn't exist on GitHub, so the diff with the
   hardcoded key never reached the agent. The fetch tool did fire, and it returned 404. The security-reviewer was not
   called as a result of that bad input. A second failure mode is waiting behind the first one. PRs 1–2 show that
   even with a valid diff, the security-reviewer is never called successfully in this setup, because
   `invoke_sub_agent` is not in `--trust-tools`. To get a real PR-03 result, the security diff must be opened as a PR on
   GitHub, and `invoke_sub_agent` must be trusted.

## Tool-call duration

How it is measured:

- `.kiro/hooks/tool-timer-start.json` (PreToolUse) runs `.kiro/hooks/scripts/tool-timer.ps1 start`. The script
  appends the current Unix-ms timestamp to `.kiro/tool-timers/<session_id>__<tool_name>.start`.
- `.kiro/hooks/tool-timer-stop.json` (PostToolUse) runs the same script with `stop`. It takes the oldest start time
  for that session and tool, and appends
  `{session_id, tool_name, start_ms, end_ms, duration_ms}` to `tool-durations.jsonl`.
- Hook events carry no tool-call ID, so starts and stops are paired first in, first out, by session and tool name.
  Parallel calls of the same tool in one session can be paired with each other's timestamps.

How to read the numbers: `duration_ms` is wall-clock time from the start of the PreToolUse hook to the end of the
PostToolUse hooks. On this Windows machine, each hook starts its own `powershell` process, which adds about 6.4–7.4 s
to every call. `disclose_context` and `tool_load` do almost no work and still measured 6398–7358 ms. Take that
baseline off to estimate the time spent in the tool itself. For example, `git remote get-url origin` measured
about 9.5–9.9 s, so the tool itself took about 3 s, and each GitHub `pull_request_read` call took about 1–3 s.
The slowest tool was the same in all five runs: the `execute_pwsh` call to `git remote get-url origin`.
