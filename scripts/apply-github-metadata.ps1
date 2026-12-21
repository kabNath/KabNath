<#
.SYNOPSIS
    Applies the repository descriptions, topics and profile bio that the session
    working on this profile could not set itself.

.DESCRIPTION
    GitHub's API proxy used by that session refuses repository-settings writes, branch
    deletion and the GraphQL mutation behind profile pins. Everything it could not do is
    collected here so it runs once, from your own machine, under your own credentials.

    Nothing here touches code, history, releases or any research artefact. It changes
    repository metadata only, and every change is printed before it is made.

.PARAMETER WhatIf
    Show what would change without changing anything.

.EXAMPLE
    pwsh ./scripts/apply-github-metadata.ps1 -WhatIf
    pwsh ./scripts/apply-github-metadata.ps1

.NOTES
    Requires the GitHub CLI, authenticated as the owner:
        winget install GitHub.cli      # or: choco install gh
        gh auth login
    Profile pins cannot be set from the CLI; the script prints the manual step at the end.
#>

[CmdletBinding(SupportsShouldProcess)]
param()

$ErrorActionPreference = 'Stop'

function Assert-Gh {
    if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
        throw "GitHub CLI not found. Install it (winget install GitHub.cli) and run 'gh auth login'."
    }
    try { gh auth status 2>&1 | Out-Null } catch { throw "Not signed in. Run 'gh auth login'." }
    $me = (gh api user --jq .login).Trim()
    if ($me -ne 'kabNath') {
        Write-Warning "Signed in as '$me', not 'kabNath'. Continue only if that account owns these repositories."
    }
    Write-Host "GitHub CLI ready, signed in as $me." -ForegroundColor Green
}

# --------------------------------------------------------------- descriptions
$Descriptions = [ordered]@{
    'vidimus' = 'Tamper-evident traces, calibrated evaluation metrics and offline-verifiable Ed25519 attestations for LLM and agent pipelines.'
    'sionna-link-adaptation-drl' = 'Deep RL for 5G/6G link adaptation: PPO against a tuned OLLA baseline over the 28-index 3GPP MCS table, with a Sionna integration path.'
    'federated-csi-feedback' = 'Federated learning for CSI feedback compression: CsiNet + FedAvg under non-IID channels, ONNX browser inference, and a tuned centralised-vs-federated comparison.'
    'Market-regime-engine' = 'Regime detection, risk allocation and live health monitoring for systematic trading: six-indicator classifier, crisis gates, drawdown kill-switch, unit-tested walk-forward.'
    'AI-Capital' = 'Systematic cross-asset momentum strategy on QuantConnect/LEAN: regime detection, inverse-volatility sizing, crisis kill-switch. Backtest plus live paper trading.'
    'boussole-assistant-ventes' = 'End-to-end local-first BI copilot: text-to-SQL and agentic LoRA fine-tuning, hybrid RAG, numeric verification, evaluation and MLOps. Browser demo.'
}

# --------------------------------------------------------------------- topics
# Added, never replaced: existing topics are left alone.
$Topics = [ordered]@{
    'cuda-phy-channel-estimation' = @('cuda','gpu','cuda-kernels','cublas','nsight','channel-estimation','mmse','ofdm','wireless-communication')
    'sionna-link-adaptation-drl'  = @('reinforcement-learning','ppo','deep-learning','pytorch','5g','6g','link-adaptation','sionna','wireless-communication')
    'spec-conformance-agentic'    = @('llm','typescript','mcp','conformance','o-ran')
    'Market-regime-engine'        = @('regime-detection','risk-parity','walk-forward')
    'AI-Capital'                  = @('asset-allocation','lean','backtesting')
    'frix-project'                = @('deep-reinforcement-learning','order-execution','llm')
}

# ------------------------------------------------------------------ the bio
$Bio = 'AI Engineer & Researcher — LLM & agentic systems, GPU computing, AI-native wireless. PhD candidate at NTUT. 10 peer-reviewed papers, 5 live browser demos.'
$Blog = 'https://huggingface.co/Nathan226'

# --------------------------------------------------------------- merged branches
# Profile repository only. Nothing in vidimus or spec-conformance-agentic is touched by
# this script: every branch there is kept while those projects are paused.
#
# Each branch below is deleted only if the API confirms it is 0 commits ahead of main at
# the moment the script runs. design/animated-3d is listed for after its PR is merged; the
# guard refuses it until then, so running this early is harmless.
$MergedBranches = @(
    @{ Repo = 'KabNath'; Branch = 'design/profile-3d' },        # verified 0 ahead, 3 behind
    @{ Repo = 'KabNath'; Branch = 'fix/mobile-badge-widths' },  # verified 0 ahead, 1 behind
    @{ Repo = 'KabNath'; Branch = 'design/animated-3d' }        # 6 ahead until PR #5 merges
)

Assert-Gh
$owner = 'kabNath'

Write-Host "`n== Descriptions ==" -ForegroundColor Cyan
foreach ($repo in $Descriptions.Keys) {
    $new = $Descriptions[$repo]
    $cur = (gh api "repos/$owner/$repo" --jq '.description // ""')
    if ($cur -eq $new) { Write-Host "  = $repo (already set)"; continue }
    Write-Host "  - $repo" -ForegroundColor Yellow
    Write-Host "      from: $cur" -ForegroundColor DarkGray
    Write-Host "      to:   $new" -ForegroundColor Gray
    if ($PSCmdlet.ShouldProcess("$owner/$repo", 'set description')) {
        gh repo edit "$owner/$repo" --description $new | Out-Null
        Write-Host "      done" -ForegroundColor Green
    }
}

Write-Host "`n== Topics (added, never replaced) ==" -ForegroundColor Cyan
foreach ($repo in $Topics.Keys) {
    $have = @(gh api "repos/$owner/$repo/topics" -H 'Accept: application/vnd.github+json' --jq '.names[]')
    $add  = @($Topics[$repo] | Where-Object { $_ -notin $have })
    if (-not $add) { Write-Host "  = $repo (nothing to add)"; continue }
    Write-Host "  - $repo  +$($add -join ', ')" -ForegroundColor Yellow
    if ($PSCmdlet.ShouldProcess("$owner/$repo", "add topics: $($add -join ', ')")) {
        $ghArgs = @()
        foreach ($t in $add) { $ghArgs += '--add-topic'; $ghArgs += $t }
        gh repo edit "$owner/$repo" @ghArgs | Out-Null
        Write-Host "      done" -ForegroundColor Green
    }
}

Write-Host "`n== Profile bio and website ==" -ForegroundColor Cyan
$curBio = (gh api user --jq '.bio // ""')
if ($curBio -eq $Bio) {
    Write-Host '  = bio already set'
} else {
    Write-Host "  - bio ($($Bio.Length) chars)" -ForegroundColor Yellow
    Write-Host "      $Bio" -ForegroundColor Gray
    if ($PSCmdlet.ShouldProcess('your GitHub profile', 'set bio and website')) {
        gh api -X PATCH user -f bio="$Bio" -f blog="$Blog" --jq '{bio, blog}' | Out-Null
        Write-Host '      done' -ForegroundColor Green
    }
}

Write-Host "`n== Merged working branches ==" -ForegroundColor Cyan
foreach ($b in $MergedBranches) {
    $repo = $b.Repo; $branch = $b.Branch
    try { $ahead = (gh api "repos/$owner/$repo/compare/main...$branch" --jq '.ahead_by') }
    catch { Write-Host "  = $repo/$branch (gone already)"; continue }
    if ($ahead -ne '0') {
        Write-Warning "  ! $repo/$branch is $ahead commit(s) ahead of main — NOT deleted."
        continue
    }
    Write-Host "  - $repo/$branch (0 commits ahead of main)" -ForegroundColor Yellow
    if ($PSCmdlet.ShouldProcess("$owner/$repo", "delete branch $branch")) {
        gh api -X DELETE "repos/$owner/$repo/git/refs/heads/$branch" | Out-Null
        Write-Host '      deleted' -ForegroundColor Green
    }
}

Write-Host @"

== Left to do by hand ==

Pinned repositories cannot be set from the CLI or the REST API; they go through a
GraphQL mutation the CLI does not expose. On https://github.com/kabNath, use
"Customize your pins" and select these six, in this order:

   1. boussole-assistant-ventes
   2. spec-conformance-agentic
   3. vidimus
   4. gpu-accelerated-ai-ran-phy-lab
   5. Camoe
   6. frix-project

For a telecom, 6G or RAN application, swap slot 6 for federated-csi-feedback.

"@ -ForegroundColor Cyan
