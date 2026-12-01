---
name: "review-pr"
description: "Run the full PR review workflow on one pull request: fetch it, run style, security and architecture reviewers, consolidate findings, and post only after confirmation. Invoke with /review-pr <PR number>."
---

## Steps

1. **Fetch the PR.** If a local sample `samples/pr-0<n>-*.diff` exists for `$ARGUMENTS` (for example `samples/pr-01-clean.diff` for `1`), read the diff from that file instead of GitHub, and use the file name as the title. Treat it as a sample PR and do not call GitHub to fetch it. Otherwise, use the GitHub MCP server (`pull_request_read`, methods `get` and `get_diff`) to fetch PR `$ARGUMENTS` from the current repository (`git remote get-url origin`). Note the title, state, and changed files. If the GitHub tools are unavailable, stop and say so. Do not guess at the diff.
2. **Delegate.** Pass the full diff as the task prompt to each sub-agent, in parallel:
   - `style-reviewer` (app-conventions for non-test files, test-conventions for test files)
   - `security-reviewer`
   - `architecture-reviewer`
3. **Consolidate.** Merge the three results into the `AGENTS.md` output format:
   - One `## <path>` section per file, in diff order.
   - Within each file, order findings HIGH, MEDIUM, LOW. Merge duplicates and keep the higher severity and all cited rules.
   - Drop any finding that does not point to a line in the diff.
   - End with `## Summary`: counts per severity, top finding, readiness.
4. **Present** the consolidated review to the user, then ask exactly:
   "Post this review as a comment on PR #<n>? Reply **yes** or **post** to publish."
5. **Gate.** Post with `add_issue_comment` only if the reply is `yes` or `post`. Any other reply means do not post. Never approve, request changes, merge, or close the PR.
6. **Record.** After the review is presented, append one entry to `review_history.md`:

```
- Date: <year-month-day>
- PR: #<number> <title>
- Top finding: <short description>
- Severity: <highest severity, or None>
```
