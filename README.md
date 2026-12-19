# Raiden Trad HD — Recomp & Remaster

[English](#english) · [Português](#português)

## English

Raiden Trad HD is a fan-made recompilation and remaster of Raiden Trad (SNES, USA) for Windows x64. It features Classic HD and Remaster modes, controller support, menus in ten languages, stage selection, side panels with live stats, and graphics analysis tools.

### [Download for Windows x64](https://github.com/gonferzika/Raiden-Trad-HD/releases/latest)

Download the Windows ZIP under **Assets**, extract the entire folder, and run **Iniciar.exe**. On first launch, select your own **Raiden Trad (USA)** SNES ROM in `.sfc`, `.smc`, or `.zip` format. **The ROM is not included.** The launcher verifies the file, saves a local copy in `Jogo/raiden.sfc`, and prepares all eight stages. On subsequent launches, the game starts automatically.

The ZIP includes graphics, libraries, translations, and a [controls guide in Portuguese](Definitiva/Guia.txt). You need Windows 10 or 11 x64, .NET Framework 4.8, and an OpenGL graphics driver. No development tools are required to play.

### Building the base game

1. Install Git, Python 3.11 or later, Rust with Cargo, CMake, Ninja, and MinGW-w64 on Windows x64. See the [SNESRecomp instructions](https://github.com/RetroPortingToolKit/snesrecomp/tree/35aee4540e1d7bbe46c28a902c8e2cd68eb59b18) for framework dependencies.
2. Run `python preparar.py` once from the project root. It downloads the pinned revision and its submodules, applies `runner.patch`, and copies the headers from `overlay/`.
3. Run `cargo build --manifest-path snesrecomp/recompiler-rs/Cargo.toml` to build the analyzer in debug mode.
4. Place the 1 MiB US ROM in `rom/raiden.sfc`. Check its SHA-256 against [rom_identity.txt](RaidenTradSNESRecomp/rom_identity.txt).
5. Adjust the paths in [Recompilar.ps1](Recompilar.ps1) for your system. The script expects SDL3 in `kits/SDL3-3.4.22/x86_64-w64-mingw32`, zlib in `kits/z`, and utilities in `kits/py` and `kits/w64devkit`.
6. In PowerShell, run `./Recompilar.ps1`, then `./build/RaidenTradSNESRecomp.exe --rom rom/raiden.sfc`.

### Project layout

- [Runtime and rendering](overlay/snesrecomp/runner/src/desktop) cover controls, HUD, effects, and stage logic.
- [HD](HD) contains graphics tools for all eight stages.
- [Definitiva](Definitiva) contains the launcher, translations, and tests. With the local assets available, run `publicar.py` to build the ROM-free ZIP and `teste_release.py` to verify it. Keep the personal package built by `pacote.py` out of releases because it **includes the ROM**.
- [Performance](Definitiva/Desempenho.md) reports measurements from 24 scenes. The tests require local save states.

### Credits and licenses

This unofficial fan project uses [SNESRecomp](https://github.com/RetroPortingToolKit/snesrecomp). See the PolyForm Noncommercial 1.0.0 terms for the [framework](overlay/snesrecomp/LICENSE) and [base project](RaidenTradSNESRecomp/LICENSE). The game and its assets belong to their respective rights holders.

---

## Português

Projeto independente de recompilação para Windows x64 e remasterização de Raiden Trad (SNES, USA). O código inclui os modos Clássico HD e Remaster, suporte a controles, menus em dez idiomas, seleção de fases, indicadores laterais e ferramentas de análise gráfica.

### [Baixar o remaster para Windows x64](https://github.com/gonferzika/Raiden-Trad-HD/releases/latest)

Baixe o ZIP para Windows em **Assets**, extraia a pasta inteira e abra **Iniciar.exe**. Na primeira execução, selecione sua ROM de **Raiden Trad (USA)** para SNES em formato .sfc, .smc ou .zip. A ROM não acompanha o download. O launcher verifica a versão, guarda uma cópia em `Jogo/raiden.sfc` e prepara as oito fases localmente. Nas próximas execuções, o jogo abre direto.

O pacote inclui gráficos, bibliotecas, traduções e [guia de controles](Definitiva/Guia.txt). Requer Windows 10 ou 11 x64 com .NET Framework 4.8 e driver com OpenGL. Não é preciso instalar ferramentas de desenvolvimento.

### Compilação base

1. No Windows x64, instale Git, Python 3.11 ou superior, Rust com Cargo, CMake, Ninja e MinGW-w64. Consulte as [instruções do SNESRecomp](https://github.com/RetroPortingToolKit/snesrecomp/tree/35aee4540e1d7bbe46c28a902c8e2cd68eb59b18) para as dependências do framework.
2. Na raiz do projeto, execute `python preparar.py` uma vez. Ele baixa a revisão usada pelo projeto com seus submódulos, aplica `runner.patch` e copia os cabeçalhos de `overlay/`.
3. Execute `cargo build --manifest-path snesrecomp/recompiler-rs/Cargo.toml` para gerar o analisador em modo debug.
4. Coloque a ROM americana de 1 MiB em `rom/raiden.sfc`. Compare o SHA-256 com [rom_identity.txt](RaidenTradSNESRecomp/rom_identity.txt).
5. Ajuste os caminhos de [Recompilar.ps1](Recompilar.ps1) ao ambiente local. O script usa SDL3 em `kits/SDL3-3.4.22/x86_64-w64-mingw32`, zlib em `kits/z` e procura utilitários em `kits/py` e `kits/w64devkit`.
6. No PowerShell, execute `./Recompilar.ps1`. Em seguida, use `./build/RaidenTradSNESRecomp.exe --rom rom/raiden.sfc`.

### Organização

- [Runtime e renderização](overlay/snesrecomp/runner/src/desktop) incluem controles, HUD, efeitos e lógica das fases.
- [HD](HD) contém as ferramentas gráficas das oito fases.
- [Definitiva](Definitiva) reúne o launcher, as traduções e os testes. Com os recursos locais, use `publicar.py` para gerar o ZIP sem ROM e `teste_release.py` para verificá-lo. O script `pacote.py` gera uma cópia pessoal **com ROM** que deve ficar fora das releases.
- [Desempenho](Definitiva/Desempenho.md) registra medições de 24 cenas. Os testes dependem de estados salvos no laboratório local.

### Créditos e licenças

Este projeto usa [SNESRecomp](https://github.com/RetroPortingToolKit/snesrecomp). Consulte os termos PolyForm Noncommercial 1.0.0 do [framework](overlay/snesrecomp/LICENSE) e do [projeto base](RaidenTradSNESRecomp/LICENSE). Os direitos sobre o jogo e seus recursos pertencem aos respectivos titulares. Projeto de fãs sem vínculo oficial.

