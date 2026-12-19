$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$env:SNESRECOMP_NATIVE_ANALYZER="$PWD/snesrecomp/recompiler-rs/target/debug/snesrecomp-analyze.exe"
$env:Path="$PWD\kits\w64devkit\bin;$PWD\kits\py\cmake\data\bin;$PWD\kits\py\ninja\data\bin;$PWD\kits\py\bin;$env:Path"
$env:PYTHONPATH="$PWD\kits\py"
$env:CMAKE_PREFIX_PATH="$PWD/kits/SDL3-3.4.22/x86_64-w64-mingw32"
$env:Path="$PWD\kits\py\cmake\data\bin;$env:Path"
$env:ZLIB_ROOT="$PWD/kits/z"
python snesrecomp/tools/v2_emit.py --rom rom/raiden.sfc --cfg-dir RaidenPC/config --out-dir RaidenTradSNESRecomp/src/gen --no-host-root-scan --instruction-blocks --region-paced --aot-resume --profile-manifest RaidenPC/config/fase1.json
if ($LASTEXITCODE) {throw 'Falha ao gerar C'}
cmake -S RaidenTradSNESRecomp -B build -G Ninja "-DSNESRECOMP_ROOT=$PWD/snesrecomp" -DCMAKE_BUILD_TYPE=Release '-DCMAKE_C_FLAGS_RELEASE=-O1 -DNDEBUG' *> config.log; Get-Content config.log -Tail 18
if ($LASTEXITCODE) {throw 'Falha no CMake'}
cmake --build build -j 8
if ($LASTEXITCODE) {throw 'Falha na compilacao'}

function Sync-GameBinary([string]$origem, [string]$pasta) {
    $destino=Join-Path $pasta (Split-Path $origem -Leaf)
    if ((Test-Path $destino) -and ((Get-FileHash $destino).Hash -eq (Get-FileHash $origem).Hash)) {return}
    Copy-Item -LiteralPath $origem -Destination $destino
}
Sync-GameBinary kits/z/bin/libzlib.dll build
Sync-GameBinary kits/SDL3-3.4.22/x86_64-w64-mingw32/bin/SDL3.dll build
if (Test-Path Arcade/arcade.glsl) {
    Sync-GameBinary build/RaidenTradSNESRecomp.exe Arcade
    Sync-GameBinary build/SDL3.dll Arcade
    Sync-GameBinary build/libzlib.dll Arcade
}
if (Test-Path HD/pack/lista.txt) {
    Sync-GameBinary build/RaidenTradSNESRecomp.exe HD
    Sync-GameBinary build/SDL3.dll HD
    Sync-GameBinary build/libzlib.dll HD
}
