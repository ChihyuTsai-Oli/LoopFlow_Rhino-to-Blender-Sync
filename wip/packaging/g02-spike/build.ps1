#Requires -Version 5.1
# R2B G02: rhproj -> rhp -> drop auto RUI -> stage product files -> yak
$ErrorActionPreference = "Stop"

$Spike = $PSScriptRoot
$RepoRoot = (Resolve-Path (Join-Path $Spike "..\..\..")).Path
$Toolbar = Join-Path $RepoRoot "wip\docs\toolbar"
$Rhproj = Join-Path $Spike "loopflow-rhino-to-blender-sync.rhproj"
$RhinoCode = "C:\Program Files\Rhino 8\System\RhinoCode.exe"
$Yak = "C:\Program Files\Rhino 8\System\yak.exe"

if (-not (Test-Path -LiteralPath $Rhproj)) {
    Write-Host "Missing $Rhproj"
    Write-Host "Save the Script Editor project as this filename. See README.md."
    exit 1
}
if (-not (Test-Path -LiteralPath $RhinoCode)) {
    Write-Host "RhinoCode.exe not found: $RhinoCode"
    exit 1
}

# Running the add-on from the repo unpacks rhino3dm here. Do not ship that cache.
$VendorCache = Join-Path $RepoRoot "wip\src\blender\r2b_sync\import_3dm\_vendor"
if (Test-Path -LiteralPath $VendorCache) {
    Remove-Item -LiteralPath $VendorCache -Recurse -Force
    Write-Host "Removed rhino3dm cache"
}

Write-Host "Building $Rhproj"
& $RhinoCode project build $Rhproj
if ($LASTEXITCODE -ne 0) {
    throw "RhinoCode project build failed: $LASTEXITCODE"
}

Get-ChildItem -LiteralPath $Spike -Filter "*.rui" -File -ErrorAction SilentlyContinue | ForEach-Object {
    Write-Host "Removing auto-generated RUI $($_.Name)"
    Remove-Item -LiteralPath $_.FullName -Force
}

$AutoRuiDir = Join-Path $Spike "build\rh8"
if (Test-Path -LiteralPath $AutoRuiDir) {
    Get-ChildItem -LiteralPath $AutoRuiDir -Filter "*.rui" -File -ErrorAction SilentlyContinue | ForEach-Object {
        Write-Host "Removing auto-generated RUI $($_.Name)"
        Remove-Item -LiteralPath $_.FullName -Force
    }
}

$Stage = Join-Path $Spike "build\yak-stage"
if (Test-Path -LiteralPath $Stage) {
    Remove-Item -LiteralPath $Stage -Recurse -Force
}
New-Item -ItemType Directory -Path $Stage | Out-Null
Copy-Item -LiteralPath (Join-Path $Spike "manifest.yml") -Destination (Join-Path $Stage "manifest.yml")

$Icon = Join-Path $Toolbar "icon.png"
if (Test-Path -LiteralPath $Icon) {
    Copy-Item -LiteralPath $Icon -Destination (Join-Path $Stage "icon.png") -Force
    Write-Host "Staged icon.png"
}

$StagedRhp = Get-ChildItem -LiteralPath (Join-Path $Spike "build\rh8") -Filter "*.rhp" -File -ErrorAction SilentlyContinue | Select-Object -First 1
if ($null -eq $StagedRhp) {
    throw "RhinoCode did not produce an .rhp"
}
Copy-Item -LiteralPath $StagedRhp.FullName -Destination (Join-Path $Stage $StagedRhp.Name) -Force
Write-Host "Staged $($StagedRhp.Name)"

$ProductRui = Get-ChildItem -LiteralPath $Toolbar -Filter "*.rui" -File -ErrorAction SilentlyContinue | Select-Object -First 1
if ($null -ne $ProductRui) {
    # Rhino loads only the .rui whose name matches the .rhp.
    $RuiName = "$($StagedRhp.Name)".Replace(".rhp", ".rui")
    if ($RuiName -ne "LoopFlow R2B.rui") {
        throw "product RUI name is [$RuiName]"
    }
    $RuiDest = Join-Path $Stage $RuiName
    Copy-Item -LiteralPath $ProductRui.FullName -Destination $RuiDest -Force
    if (-not (Test-Path -LiteralPath $RuiDest)) {
        throw "product RUI was not staged as $RuiName"
    }
    Write-Host "Staged product RUI $RuiName (matches rhp)"
} else {
    throw "Missing product RUI in wip/docs/toolbar"
}

$Templates = Join-Path $Stage "templates"
New-Item -ItemType Directory -Force -Path $Templates | Out-Null
$AddonSrc = Join-Path $RepoRoot "wip\src\blender\r2b_sync"
if (-not (Test-Path -LiteralPath $AddonSrc)) {
    throw "Missing Blender add-on: $AddonSrc"
}
# zip 內層 r2b_sync；附 foundation；不打 _vendor 與 blender_manifest（Extensions @ 改名在 Dropbox 會鎖檔）
$ZipTmp = Join-Path $env:TEMP "r2b-yak-addon-zip"
if (Test-Path -LiteralPath $ZipTmp) {
    Remove-Item -LiteralPath $ZipTmp -Recurse -Force
}
$ZipInner = Join-Path $ZipTmp "r2b_sync"
New-Item -ItemType Directory -Path $ZipInner | Out-Null
& robocopy $AddonSrc $ZipInner /E /XD __pycache__ _vendor /XF *.pyc blender_manifest.toml /NFL /NDL /NJH /NJS /nc /ns | Out-Null
if ($LASTEXITCODE -ge 8) {
    throw "robocopy zip staging failed: $LASTEXITCODE"
}
$LASTEXITCODE = 0
$FoundationSrc = Join-Path $RepoRoot "wip\src\foundation"
if (-not (Test-Path -LiteralPath $FoundationSrc)) {
    throw "Missing foundation: $FoundationSrc"
}
& robocopy $FoundationSrc (Join-Path $ZipInner "foundation") /E /XD __pycache__ /XF *.pyc /NFL /NDL /NJH /NJS /nc /ns | Out-Null
if ($LASTEXITCODE -ge 8) {
    throw "robocopy foundation failed: $LASTEXITCODE"
}
$LASTEXITCODE = 0
# ToolBox goes into the same zip, so one Install from Disk adds both add-ons.
$ToolBoxSrc = Join-Path $RepoRoot "wip\src\blender\r2b_toolbox"
if (-not (Test-Path -LiteralPath $ToolBoxSrc)) {
    throw "Missing ToolBox add-on: $ToolBoxSrc"
}
$ToolBoxInner = Join-Path $ZipTmp "r2b_toolbox"
& robocopy $ToolBoxSrc $ToolBoxInner /E /XD __pycache__ /XF *.pyc blender_manifest.toml /NFL /NDL /NJH /NJS /nc /ns | Out-Null
if ($LASTEXITCODE -ge 8) {
    throw "robocopy ToolBox failed: $LASTEXITCODE"
}
$LASTEXITCODE = 0
# AI guide and help inside each add-on, so an AI connected only to Blender can read them.
$AiDocs = @(Get-ChildItem -LiteralPath (Join-Path $RepoRoot "wip\docs\ai") -Filter "AI_GUIDE*.md" -File)
$AiDocs += Get-ChildItem -LiteralPath (Join-Path $RepoRoot "docs") -Filter "*.md" -File | Where-Object { $_.Name -ne "README.md" }
foreach ($Inner in @($ZipInner, $ToolBoxInner)) {
    $AiDest = Join-Path $Inner "ai_docs"
    New-Item -ItemType Directory -Force -Path $AiDest | Out-Null
    $AiDocs | Copy-Item -Destination $AiDest -Force
}
$ZipOut = Join-Path $Templates "r2b_sync.zip"
Add-Type -AssemblyName System.IO.Compression.FileSystem
if (Test-Path -LiteralPath $ZipOut) {
    Remove-Item -LiteralPath $ZipOut -Force
}
[System.IO.Compression.ZipFile]::CreateFromDirectory($ZipTmp, $ZipOut)
# Separate copy for users who want only ToolBox.
$ToolBoxZip = Join-Path $Templates "r2b_toolbox.zip"
if (Test-Path -LiteralPath $ToolBoxZip) {
    Remove-Item -LiteralPath $ToolBoxZip -Force
}
[System.IO.Compression.ZipFile]::CreateFromDirectory(
    $ToolBoxInner, $ToolBoxZip, [System.IO.Compression.CompressionLevel]::Optimal, $true)
$ManifestPath = Join-Path $Spike "manifest.yml"
$ManifestText = Get-Content -LiteralPath $ManifestPath -Raw
if ($ManifestText -notmatch '(?m)^version:\s*(\S+)') {
    throw "manifest.yml missing version"
}
$YakVersion = $Matches[1].Trim()
if ([string]::IsNullOrWhiteSpace($YakVersion)) {
    throw "manifest.yml version is empty"
}
Set-Content -LiteralPath (Join-Path $Templates ".loopflow_yak_version") -Value $YakVersion -Encoding ascii -NoNewline
Write-Host "Staged Blender add-on zips"

# AI guides and public help. ai.guide() reads them from templates.
$Guides = Get-ChildItem -LiteralPath (Join-Path $RepoRoot "wip\docs\ai") -Filter "AI_GUIDE*.md" -File
if (@($Guides).Count -ne 2) {
    throw "Expected AI_GUIDE.md and AI_GUIDE_TW.md in wip/docs/ai"
}
$Guides | Copy-Item -Destination $Templates -Force
$Help = Join-Path $Templates "help"
New-Item -ItemType Directory -Force -Path $Help | Out-Null
Get-ChildItem -LiteralPath (Join-Path $RepoRoot "docs") -Filter "*.md" -File | Copy-Item -Destination $Help -Force
Write-Host "Staged AI guides and help"

# Plain copy of the product code. Rhino unpacks libs only after the first command runs,
# so an AI could not connect right after installation without this.
$Lib = Join-Path $Stage "lib"
foreach ($Part in @("foundation", "rhino")) {
    & robocopy (Join-Path $RepoRoot "wip\src\$Part") (Join-Path $Lib $Part) /E /XD __pycache__ /XF *.pyc /NFL /NDL /NJH /NJS /nc /ns | Out-Null
    if ($LASTEXITCODE -ge 8) {
        throw "robocopy lib\$Part failed: $LASTEXITCODE"
    }
}
$LASTEXITCODE = 0
if (-not (Test-Path -LiteralPath (Join-Path $Lib "rhino\ai_connect.py"))) {
    throw "Missing AI entry in lib"
}
Write-Host "Staged lib"

if (-not (Test-Path -LiteralPath $Yak)) {
    Write-Host "yak.exe not found: $Yak"
    exit 1
}

Get-ChildItem -LiteralPath $Spike -Filter "*.yak" -File -ErrorAction SilentlyContinue | Remove-Item -Force

Push-Location $Stage
try {
    & $Yak build
    if ($LASTEXITCODE -ne 0) {
        throw "yak build failed: $LASTEXITCODE"
    }
    Get-ChildItem -LiteralPath $Stage -Filter "*.yak" -File | ForEach-Object {
        $DestYak = Join-Path $Spike $_.Name
        Copy-Item -LiteralPath $_.FullName -Destination $DestYak -Force
        Write-Host "Wrote $DestYak"
    }
} finally {
    Pop-Location
}

Write-Host "Done. Install the .yak locally, then fully quit Rhino before testing."
