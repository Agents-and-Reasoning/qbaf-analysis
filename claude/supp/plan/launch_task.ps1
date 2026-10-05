<#
.SYNOPSIS
  Wait, then start an interactive Claude Code session (in the Research root) with the
  prompt under a "## <Section>" heading of a plan task file (default: "## Session prompt").

.EXAMPLE
  .\nme-supp\plan\launch_task.ps1                                      # T3, 5 hours from now
  .\nme-supp\plan\launch_task.ps1 -Task T4_generalisations.md -Hours 2
  .\nme-supp\plan\launch_task.ps1 -Hours 0 -DryRun                     # just print the prompt
  .\nme-supp\plan\launch_task.ps1 -Task T6_review_prompts.md -Section 'Critic prompt' -Hours 0
  .\qbaf-nonmonotonic-effects\claude\supp\plan\launch_task.ps1 -Task L0_tooling.md -Hours 0 -Model sonnet

.NOTES
  Keeps Windows from idle-sleeping while it waits and while Claude runs (closing the lid may
  still suspend, depending on power settings). The prompt is re-read from the task file at
  launch time, so edits made while waiting are picked up. Ctrl+C cancels.
#>
param(
    [double]$Hours = 5,
    [string]$Task = 'T3_missing_results.md',
    [string]$Section = 'Session prompt',
    [string]$Model = '',   # e.g. 'sonnet'; empty = Claude Code's default model
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$repoRoot = 'C:\Users\kcyra\Desktop\git\Research'
$planFile = Join-Path $PSScriptRoot $Task
$name = [IO.Path]::GetFileNameWithoutExtension($Task) -replace '_', ' '
if ($Section -ne 'Session prompt') {   # e.g. 'T6 critic'
    $name = ($Task -replace '_.*', '') + ' ' + ($Section -replace '\s*prompt$', '').ToLower()
}

# Join the blockquote lines under "## <section>" into one prompt string.
function Get-SessionPrompt([string]$path, [string]$section) {
    $lines = @(Get-Content -LiteralPath $path -Encoding UTF8)
    $i = 0
    $heading = '^##\s+' + [regex]::Escape($section) + '\s*$'
    while ($i -lt $lines.Count -and $lines[$i] -notmatch $heading) { $i++ }
    if ($i -ge $lines.Count) { throw "No '## $section' heading in $path" }
    $i++
    while ($i -lt $lines.Count -and $lines[$i] -notmatch '^>') { $i++ }
    $parts = while ($i -lt $lines.Count -and $lines[$i] -match '^>\s?(.*)$') { $Matches[1].Trim(); $i++ }
    if (-not $parts) { throw "Empty prompt under '## $section' in $path" }
    ($parts -join ' ').Trim()
}

$prompt = Get-SessionPrompt $planFile $Section   # fail now, not in 5 hours
if ($DryRun) { Write-Host $prompt; return }

Add-Type -Namespace Win32 -Name Power -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);
'@
[void][Win32.Power]::SetThreadExecutionState(0x80000001u)   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED

try {
    $launchAt = (Get-Date).AddHours($Hours)
    Write-Host "Will launch Claude for '$name' at $($launchAt.ToString('yyyy-MM-dd HH:mm:ss')). Ctrl+C to cancel."
    while ((Get-Date) -lt $launchAt) {
        $left = $launchAt - (Get-Date)
        Write-Host -NoNewline ("`r  {0:hh\:mm\:ss} left " -f $left)
        Start-Sleep -Seconds ([int][math]::Ceiling([math]::Min(30, [math]::Max(1, $left.TotalSeconds))))
    }
    Write-Host "`nLaunching at $(Get-Date -Format 'HH:mm:ss')."

    Set-Location $repoRoot
    $prompt = Get-SessionPrompt $planFile $Section
    $cliArgs = @('--permission-mode', 'auto', '--name', $name)
    if ($Model) { $cliArgs += @('--model', $Model) }
    claude @cliArgs $prompt
}
finally {
    [void][Win32.Power]::SetThreadExecutionState(0x80000000u)   # back to normal sleep behaviour
}
