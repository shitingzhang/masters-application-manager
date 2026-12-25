$ErrorActionPreference = 'Stop'

$skill = 'masters-application-manager'
$repo = 'https://github.com/shitingzhang/masters-application-manager.git'
$repoPattern = '^(https://github\.com/|git@github\.com:|ssh://git@github\.com/)shitingzhang/masters-application-manager(\.git)?/?$'

if (-not (Get-Command git -CommandType Application -ErrorAction SilentlyContinue)) {
    throw 'Git is required. Install Git and try again.'
}

$homeDirectory = $HOME
if (-not $homeDirectory) {
    $homeDirectory = $env:USERPROFILE
}
if (-not $homeDirectory) {
    throw 'Cannot determine the home directory.'
}

$targets = foreach ($client in 'agents', 'claude', 'qwen') {
    Join-Path (Join-Path (Join-Path $homeDirectory ".$client") 'skills') $skill
}
foreach ($target in $targets) {
    $parent = Split-Path -Parent $target
    [void][IO.Directory]::CreateDirectory($parent)

    $item = Get-Item -LiteralPath $target -Force -ErrorAction SilentlyContinue
    $isLink = $item -and ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)
    if ($item -and $item.PSIsContainer -and -not $isLink -and (Test-Path -LiteralPath (Join-Path $target '.git'))) {
        $isExpectedCheckout = & {
            # Probing a broken checkout can write to stderr on Windows PowerShell.
            $ErrorActionPreference = 'Continue'
            $PSNativeCommandUseErrorActionPreference = $false
            $workTree = & git -C $target rev-parse --is-inside-work-tree 2>$null
            if ($LASTEXITCODE -ne 0 -or $workTree -cne 'true') {
                return $false
            }
            $origin = & git -C $target config --local --get remote.origin.url 2>$null
            return ($LASTEXITCODE -eq 0 -and $origin -cmatch $repoPattern)
        }
        if ($isExpectedCheckout) {
            Write-Host "Updating $target"
            & git -C $target pull --ff-only
            if ($LASTEXITCODE -ne 0) {
                throw "Git pull failed for $target (exit code $LASTEXITCODE)."
            }
            continue
        }
    }

    if ($item -and ($isLink -or -not $item.PSIsContainer -or (Get-ChildItem -LiteralPath $target -Force | Select-Object -First 1))) {
        $stamp = [DateTime]::UtcNow.ToString("yyyyMMdd'T'HHmmss'Z'")
        $backup = "$target.$stamp.bak"
        $suffix = 0
        while (Get-Item -LiteralPath $backup -Force -ErrorAction SilentlyContinue) {
            $suffix++
            $backup = "$target.$stamp.$suffix.bak"
        }
        Rename-Item -LiteralPath $target -NewName (Split-Path -Leaf $backup)
        Write-Host "Backed up $target to $backup"
    }

    Write-Host "Installing to $target"
    & git clone -- $repo $target
    if ($LASTEXITCODE -ne 0) {
        throw "Git clone failed for $target (exit code $LASTEXITCODE)."
    }
}

$failures = foreach ($target in $targets) {
    $manifest = Join-Path $target 'SKILL.md'
    if (Test-Path -LiteralPath $manifest -PathType Leaf) {
        $contents = Get-Content -LiteralPath $manifest -Raw -Encoding UTF8
        if ($contents -cmatch '(?ms)\A---[ \t]*\r?\n(?<frontmatter>.*?)^---[ \t]*\r?$') {
            $names = [regex]::Matches($Matches['frontmatter'], '(?m)^name[ \t]*:[ \t]*(?<value>[^\r\n]*?)[ \t]*\r?$')
            if ($names.Count -eq 1 -and $names[0].Groups['value'].Value -ceq $skill) {
                continue
            }
        }
    }
    "$manifest must have name: $skill in its opening frontmatter."
}
if ($failures) {
    throw ($failures -join [Environment]::NewLine)
}

Write-Host 'Installed and verified:'
foreach ($target in $targets) {
    Write-Host "  $target"
}
