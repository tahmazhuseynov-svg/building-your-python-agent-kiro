# Tool-call timer used by tool-timer-start.json (PreToolUse) and tool-timer-stop.json (PostToolUse).
# Hook events carry no tool-call id, so a start is paired with its stop by session_id + tool_name,
# first in, first out. Output: one JSON line per tool call in tool-durations.jsonl.
param([Parameter(Mandatory)][ValidateSet('start', 'stop')][string]$Mode)

$ErrorActionPreference = 'Stop'
$now = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
try {
    $evt = [Console]::In.ReadToEnd() | ConvertFrom-Json
    $stateDir = Join-Path $evt.cwd '.kiro/tool-timers'
    New-Item -ItemType Directory -Force -Path $stateDir | Out-Null
    $safeTool = $evt.tool_name -replace '[^A-Za-z0-9_.-]', '_'
    $queue = Join-Path $stateDir "$($evt.session_id)__$safeTool.start"

    if ($Mode -eq 'start') {
        [IO.File]::AppendAllText($queue, "$now`n")
        exit 0
    }

    $startMs = $null
    if (Test-Path $queue) {
        $lines = @(Get-Content $queue | Where-Object { $_ })
        if ($lines.Count -gt 0) {
            $startMs = [long]$lines[0]
            $rest = $lines | Select-Object -Skip 1
            if ($rest) { Set-Content $queue $rest } else { Remove-Item $queue }
        }
    }
    $record = [ordered]@{
        session_id  = $evt.session_id
        tool_name   = $evt.tool_name
        start_ms    = $startMs
        end_ms      = $now
        duration_ms = if ($null -ne $startMs) { $now - $startMs } else { $null }
    }
    $line = ($record | ConvertTo-Json -Compress) + [Environment]::NewLine
    [IO.File]::AppendAllText((Join-Path $evt.cwd 'tool-durations.jsonl'), $line)
}
catch {
    # Never block or fail the tool call because timing broke.
    [Console]::Error.WriteLine("tool-timer: $($_.Exception.Message)")
}
exit 0
