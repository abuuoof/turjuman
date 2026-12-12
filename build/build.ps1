# Builds Turjuman.exe and the installer. Runs INSIDE Windows Sandbox (needs internet once for PyInstaller + Inno Setup).
param([string]$Version = '1.0.0', [switch]$SkipInstaller)
$ErrorActionPreference = 'Continue'
$proj = 'C:\Users\WDAGUtilityAccount\Desktop\Files\Turjuman'
$tr   = 'C:\Users\WDAGUtilityAccount\Desktop\Files\Translator'
$work = 'C:\tj'                         # local disk of the sandbox = fast
$log  = "$proj\build\build.log"
function L($t) { Add-Content $log ((Get-Date -Format 'HH:mm:ss') + ' ' + $t) }
Set-Content $log 'start'
New-Item -ItemType Directory -Force $work, "$proj\release" | Out-Null
$py = "$tr\runtime\python\python.exe"

L 'icon'
& $py "$proj\build\make_icon.py" 2>&1 | ForEach-Object { L $_ }

if (-not (Test-Path "$work\venv\Scripts\python.exe")) {
    L 'venv'
    & $py -m venv "$work\venv" 2>&1 | ForEach-Object { L $_ }
}
$vpy = "$work\venv\Scripts\python.exe"
& $vpy -m pip install --no-index --find-links "$tr\wheels" numpy pillow mss pytesseract ctranslate2 sentencepiece certifi 2>&1 | Select-Object -Last 1 | ForEach-Object { L $_ }
& $vpy -m pip install pyinstaller 2>&1 | Select-Object -Last 1 | ForEach-Object { L $_ }

L 'pyinstaller'
Set-Location $work
Remove-Item "$work\dist", "$work\work" -Recurse -Force -ErrorAction SilentlyContinue
& $vpy -m PyInstaller --noconfirm --clean --windowed --name Turjuman --icon "$proj\assets\icon.ico" `
    --distpath "$work\dist" --workpath "$work\work" --specpath "$work" `
    --collect-all ctranslate2 --collect-data certifi --hidden-import certifi --exclude-module argostranslate --exclude-module torch `
    "$proj\src\turjuman.pyw" 2>&1 | Select-Object -Last 3 | ForEach-Object { L $_ }
$dist = "$work\dist\Turjuman"
if (-not (Test-Path "$dist\Turjuman.exe")) { L 'FAILED: no exe'; exit 1 }

L 'resources'
robocopy "$tr\nllb" "$dist\nllb" config.json model.bin shared_vocabulary.txt sentencepiece.bpe.model /NFL /NDL /NJH /NJS /NP | Out-Null
$ts = "$tr\runtime\tesseract"
New-Item -ItemType Directory -Force "$dist\tesseract\tessdata\configs" | Out-Null
Copy-Item "$ts\*.exe", "$ts\*.dll" "$dist\tesseract" -Force
Remove-Item "$dist\tesseract\unins*.exe", "$dist\tesseract\*-uninstall*.exe" -Force -ErrorAction SilentlyContinue
Copy-Item "$ts\tessdata\eng.traineddata", "$ts\tessdata\osd.traineddata" "$dist\tesseract\tessdata" -Force
Copy-Item "$ts\tessdata\configs\*" "$dist\tesseract\tessdata\configs" -Force
New-Item -ItemType Directory -Force "$dist\assets" | Out-Null
Copy-Item "$proj\assets\icon.ico", "$proj\assets\logo.png", "$proj\assets\glossary.json" "$dist\assets" -Force
Copy-Item "$proj\LICENSE.md", "$proj\NOTICE.md" $dist -Force
foreach ($d in 'msvcp140.dll', 'msvcp140_1.dll', 'msvcp140_2.dll', 'vcruntime140.dll', 'vcruntime140_1.dll', 'concrt140.dll', 'vcomp140.dll') {
    if (Test-Path "C:\Windows\System32\$d") {
        foreach ($t in $dist, "$dist\tesseract") { if (-not (Test-Path "$t\$d")) { Copy-Item "C:\Windows\System32\$d" $t } }
    }
}
L ("dist MB: " + [int]((Get-ChildItem $dist -Recurse -File | Measure-Object Length -Sum).Sum / 1MB))
if ($SkipInstaller) { L 'done (no installer)'; exit 0 }

L 'inno setup'
$iscc = "$work\inno\ISCC.exe"
if (-not (Test-Path $iscc)) {
    Invoke-WebRequest 'https://github.com/jrsoftware/issrc/releases/download/is-6_7_4/innosetup-6.7.4.exe' -OutFile "$work\is.exe" -UseBasicParsing
    Start-Process "$work\is.exe" -Wait -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP- /CURRENTUSER /DIR=`"$work\inno`""
}
if (-not (Test-Path $iscc)) { L 'FAILED: inno not installed'; exit 1 }
$langs = 'Name: "english"; MessagesFile: "compiler:Default.isl"'
$ar = "$work\inno\Languages\Arabic.isl"
if (-not (Test-Path $ar)) {
    foreach ($u in 'https://raw.githubusercontent.com/jrsoftware/issrc/is-6_7_4/Files/Languages/Unofficial/Arabic.isl',
                   'https://raw.githubusercontent.com/jrsoftware/issrc/main/Files/Languages/Unofficial/Arabic.isl') {
        if (Test-Path $ar) { break }
        try { Invoke-WebRequest $u -OutFile $ar -UseBasicParsing } catch { Remove-Item $ar -ErrorAction SilentlyContinue }
    }
}
if (Test-Path $ar) { $langs = 'Name: "arabic"; MessagesFile: "compiler:Languages\Arabic.isl"' + "`r`n" + $langs }
$iss = [IO.File]::ReadAllText("$proj\build\installer.iss", [Text.Encoding]::UTF8)
$iss = $iss.Replace('{{VERSION}}', $Version).Replace('{{OUTDIR}}', "$proj\release").Replace('{{PROJ}}', $proj).Replace('{{DIST}}', $dist).Replace('{{LANGS}}', $langs)
[IO.File]::WriteAllText("$work\installer.iss", $iss, (New-Object Text.UTF8Encoding($true)))
& $iscc "$work\installer.iss" 2>&1 | Select-Object -Last 4 | ForEach-Object { L $_ }
L 'done'
