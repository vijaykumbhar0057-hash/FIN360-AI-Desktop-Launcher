$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$target = Join-Path $root 'OPEN_FIN360_V5.bat'
$icon = Join-Path $root 'FIN360_AI.ico'
if (!(Test-Path -LiteralPath $target -PathType Leaf)) { throw 'Existing v5 launcher not found. Install v5 first.' }
if (!(Test-Path -LiteralPath $icon -PathType Leaf)) { throw 'Icon file missing. Extract the patch again.' }
$desktop = [Environment]::GetFolderPath('DesktopDirectory')
if (!$desktop -or !(Test-Path -LiteralPath $desktop -PathType Container)) { throw 'Windows Desktop folder unavailable.' }
$shell = New-Object -ComObject WScript.Shell
$updated = 0
foreach ($file in (Get-ChildItem -LiteralPath $desktop -Filter '*.lnk' -File)) {
    $shortcut = $shell.CreateShortcut($file.FullName)
    if ($shortcut.TargetPath -ieq $target) {
        $shortcut.IconLocation = "$icon,0"
        $shortcut.Save()
        $updated++
        Write-Host "Updated: $($file.Name)"
    }
}
if ($updated -eq 0) {
    $link = Join-Path $desktop 'FIN360 AI - Launcher v5.lnk'
    if (Test-Path -LiteralPath $link) { throw 'Existing shortcut points elsewhere; retained. Rename it and retry.' }
    $shortcut = $shell.CreateShortcut($link)
    $shortcut.TargetPath = $target
    $shortcut.WorkingDirectory = $root
    $shortcut.IconLocation = "$icon,0"
    $shortcut.Description = 'FIN360 AI Desktop Launcher v5'
    $shortcut.WindowStyle = 7
    $shortcut.Save()
    Write-Host 'Created: FIN360 AI - Launcher v5.lnk'
}
Write-Host 'SUCCESS: FIN360 AI icon installed. Press Windows+D and F5.'
