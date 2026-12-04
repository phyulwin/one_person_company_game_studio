# herdr-inventory.ps1
# Read the existing Herdr sessions without changing panes or agent state.
$ErrorActionPreference = 'Stop'
$projectDirectory = 'C:\Users\646ca\Downloads\CPP\one_person_company_game_studio'
$herdrExecutable = 'C:\Users\646ca\.herdr\packages\standalone\releases\0.9.5-x86_64-pc-windows-msvc\herdr.exe'
try {
    # Save each inventory separately so the coordinator can resolve worker IDs.
    & $herdrExecutable workspace list 2>&1 | Out-File -LiteralPath "$projectDirectory\tasks\herdr-workspaces.json" -Encoding utf8
    & $herdrExecutable pane list 2>&1 | Out-File -LiteralPath "$projectDirectory\tasks\herdr-panes.json" -Encoding utf8
    & $herdrExecutable agent list 2>&1 | Out-File -LiteralPath "$projectDirectory\tasks\herdr-agents.json" -Encoding utf8
} catch {
    # Preserve any elevation or connection failure for coordinator review.
    $_ | Out-File -LiteralPath "$projectDirectory\tasks\herdr-inventory-error.txt" -Encoding utf8
    exit 1
}
