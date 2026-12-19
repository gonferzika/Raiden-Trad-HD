# Raiden Trad HD — Recomp & Remaster

[English](#english) · [Português](#português)

## English

**Raiden Trad HD** brings the SNES vertical shooter to PC in a fan-made recompilation and remaster. Fly solo or team up with a friend on the same PC to take on all eight stages. Choose the original pixel art in Classic HD or switch to Remaster for redrawn ships, scenery and explosions.

### [Download for Windows x64](https://github.com/gonferzika/Raiden-Trad-HD/releases/download/v1.0.2/Raiden-Trad-HD-v1.0.2-Windows-x64.zip)

Download the Windows ZIP using the link above, extract the entire folder, and run **Iniciar.exe**. On first launch, select your own **Raiden Trad (USA)** SNES ROM in `.sfc`, `.smc`, or `.zip` format. **The ROM is not included.** The launcher accepts a 1 MiB image with or without a 512-byte copier header. The launcher verifies the file, saves a local copy in `Jogo/raiden.sfc`, and prepares all eight stages. On subsequent launches, the game starts automatically.

The ZIP includes graphics, libraries, translations, and a [controls guide in Portuguese](Definitiva/Guia.txt). You need Windows 10 or 11 x64, .NET Framework 4.8, and an OpenGL graphics driver. No development tools are required to play.

**Fixed in v1.0.2** — Stage 7 in Remaster now connects all 80 pipe elbows in the correct direction. The update also fixes T-junctions and four-way crossings and restores the second pipe in paired runs. We checked 736 pipe sections against the original map.

**Added in v1.0.1** — The side panels show the original SNES power-up icons for the red cannon, blue laser, straight missiles (M) and homing missiles (H). The level bars remain beside each icon.

### What changed from the SNES version?

The game still uses the original eight stages, weapons, bosses and two-player gameplay. The PC version adds two visual modes, optional audio processing and the features below. You can mix visual and audio modes freely.

| Feature | What you get on PC |
| --- | --- |
| Remaster | Redrawn player ships, enemies, ground turrets, bosses and scenery across all eight stages. New shots, missiles, explosions and expanding bomb shockwave. |
| Classic HD | Enlarged SNES pixels, including the intro and score display. Choose original audio alongside this mode for the closest match to the cartridge. |
| Stage 6 | Remaster speeds up the quiet stretches at the start and before the boss. Classic HD keeps the original pace. |
| Menus and text | Redesigned menus, score display, stage results and ending text with retro gradient lettering. The original SNES options remain accessible. |
| Display | Choose 8:7 or 16:9. Both preserve the entire 8:7 playfield. Widescreen adds side panels without stretching the game or revealing extra enemies. Classic HD uses decorative sides. |
| Resolution | Fullscreen at desktop resolution or a window at 720p, 900p, 1080p, 1440p or 2160p. Internal composition is 1024 × 896 or 1600 × 900 with panels. |
| Audio | Switch between the original SNES mix and a processed version with EQ, sharper attacks, wider stereo and peak limiting. The music and sound effects come from the original game. |
| Languages | Portuguese (default), English, Simplified Chinese, Hindi, Spanish, Arabic, French, Bengali, Indonesian and Urdu. The setting covers menus, messages and the ending. Logos and proper names retain their original design. |

#### Live stats in Remaster + 16:9

![Bomb shockwave hitting the stage 2 boss with original power-up icons in the right panel](docs/stage-2-boss.png)

- **Left panel in solo play** shows score, lives, bombs, medals and stage. **Right panel** shows kills, damage per second (DPS), and icons and level bars for the main weapon and missiles. Gray means unequipped.
- **Kills** count destroyed targets in the current stage. Destructible boss parts may count separately. **DPS** totals health removed from targets over the last 60 game frames. Loading a save or changing stages resets these counters.
- **Local two-player mode** shows each player's equipment and resources on their side. Kills and DPS are shared team totals.

#### Controls, cheats and saves

| Action | How to use it |
| --- | --- |
| Move, shoot, bomb | Arrow keys, **Z**, **A** on the keyboard. |
| Open settings | **Home** or **Select + Start** pauses gameplay. To switch from Portuguese, choose **Idioma** and press left or right. |
| Confirm or go back in HD menus | Green **A** or **Start** to confirm, red **B** to cancel. On the keyboard use **Enter** and **Esc**. |
| Save or load | **Shift + F1–F10** saves to one of ten slots. **F1–F10** loads that slot. Back up the `Jogo/saves` folder before updating. |
| Display and sound | **Alt + Enter** toggles fullscreen. **Shift + P** pauses. Numpad **+** and **−** adjust volume. |
| Watch the bot | Open `Assistir-Bot.cmd` for a scripted demonstration with its own three-life setting. |

**Controller setup.** Connect up to two compatible gamepads, joysticks or arcade adapters over USB or Bluetooth. Detection depends on the Windows driver and SDL. Connect during play, swap P1 and P2, or use keyboard and controller together. Remap buttons, axes and hat switches, set the dead zone from 10% to 90%, or restore defaults. Profiles are saved by device model and port. Edit `Jogo/keybinds.ini` with the game closed for keyboard bindings. Video, audio and language choices persist between sessions.

**Cheats.** Under **Controls and cheats**, enable infinite lives, infinite bombs or automatic fire independently for each player. Infinite resources keep at least three lives or bombs available. Automatic fire shoots without holding a button. Cheats start off each time you launch. Turning them off leaves any resources already granted, including those captured in a save.

**Stage select.** Pick stage 1–8 and confirm twice. **Save first.** This replaces the current run with a single-player starting point with three lives and three bombs. Score and equipment come from that stage's snapshot. Existing save slots are untouched.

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

**Raiden Trad HD** traz para o PC o clássico jogo de tiro vertical do Super Nintendo, recompilado e remasterizado por fãs. Pilote sua nave sozinho ou em dupla no mesmo computador e enfrente as oito fases. Escolha o Clássico em HD para reviver os gráficos originais ou o Remaster para jogar com naves, cenários e explosões redesenhados.

### [Baixar o remaster para Windows x64](https://github.com/gonferzika/Raiden-Trad-HD/releases/download/v1.0.2/Raiden-Trad-HD-v1.0.2-Windows-x64.zip)

Baixe o ZIP para Windows pelo link acima, extraia a pasta inteira e abra **Iniciar.exe**. Na primeira execução, selecione sua ROM de **Raiden Trad (USA)** para SNES em formato .sfc, .smc ou .zip. **A ROM não acompanha o download.** O launcher aceita uma imagem de 1 MiB com ou sem cabeçalho de 512 bytes. O launcher verifica a versão, guarda uma cópia em `Jogo/raiden.sfc` e prepara as oito fases localmente. Nas próximas execuções, o jogo abre direto.

O pacote inclui gráficos, bibliotecas, traduções e [guia de controles](Definitiva/Guia.txt). Requer Windows 10 ou 11 x64 com .NET Framework 4.8 e driver com OpenGL. Não é preciso instalar ferramentas de desenvolvimento.

**Correções da versão 1.0.2** — No Remaster, as 80 curvas dos canos da fase 7 agora apontam para o lado certo. Também corrigimos as conexões em T e os cruzamentos e restauramos o segundo tubo nos trechos duplos. Conferimos 736 peças com o mapa original.

**Novidade da versão 1.0.1** — Os painéis laterais mostram os ícones originais dos power-ups do SNES para o canhão vermelho, o laser azul, os mísseis retos (M) e os teleguiados (H). As barras de nível continuam ao lado dos ícones.

### O que mudou em relação ao SNES?

O jogo mantém as oito fases, as armas, os chefes e o modo para dois jogadores do original. A versão para PC acrescenta dois modos visuais e processamento de áudio opcional. Você pode combinar qualquer modo visual com qualquer opção de áudio.

| Recurso | O que a versão para PC oferece |
| --- | --- |
| Remaster | Novas artes para as naves dos jogadores, inimigos, canhões de solo, chefes e cenários das oito fases. Disparos, mísseis, explosões e a onda de choque da bomba foram redesenhados. |
| Clássico em HD | Amplia os pixels do SNES, inclusive na abertura e no placar. Combine com o áudio original para chegar mais perto da experiência do cartucho. |
| Fase 6 | O Remaster acelera os trechos vazios no início e na aproximação do chefe. O Clássico em HD mantém o ritmo original. |
| Menus e textos | Menus, placar e resultados de fase redesenhados. A mensagem final usa letras retrô com degradê. As opções originais do SNES continuam acessíveis. |
| Formato | Escolha 8:7 ou 16:9. Ambos preservam a área de combate inteira em 8:7. O formato panorâmico acrescenta painéis laterais sem esticar a imagem nem revelar inimigos extras. No Clássico em HD, as laterais são decorativas. |
| Resolução | Tela cheia na resolução da área de trabalho ou janela em 720p, 900p, 1080p, 1440p ou 2160p. A composição interna é de 1024 × 896 ou 1600 × 900 com os painéis. |
| Áudio | Alterne entre a mixagem original do SNES e a remasterizada, com equalização, realce dos ataques, maior abertura estéreo e limitação de picos. As músicas e os efeitos sonoros vêm do jogo original. |
| Idiomas | Português (padrão), inglês, chinês simplificado, hindi, espanhol, árabe, francês, bengali, indonésio e urdu. A seleção vale para menus, mensagens e encerramento. Logotipos e nomes próprios mantêm a apresentação original. |

#### Estatísticas ao vivo no Remaster em 16:9

![Onda de choque atingindo o chefe da fase 2 com os ícones originais dos power-ups no painel direito](docs/stage-2-boss.png)

- **Em modo solo**, o painel esquerdo mostra pontos, vidas, bombas, medalhas e fase. O direito mostra abates, dano por segundo (DPS), ícones e barras de nível da arma principal e dos mísseis. O cinza indica que o equipamento está ausente.
- **Abates** contam os alvos destruídos na fase atual. Partes destrutíveis de chefes podem contar separadamente. **DPS** soma a vida retirada dos alvos nos últimos 60 quadros de jogo. Carregar uma partida ou trocar de fase zera os dois contadores.
- **Em dupla local**, cada lado mostra o equipamento e os recursos de um jogador. Abates e DPS são totais da equipe.

#### Controles, cheats e salvamento

| Ação | Como usar |
| --- | --- |
| Mover, atirar e lançar bomba | Setas, **Z** e **A** no teclado, respectivamente. |
| Abrir configurações | **Home** ou **Select + Start** suspende a partida. Para mudar o idioma, escolha **Idioma** e pressione esquerda ou direita. |
| Confirmar ou voltar nos menus HD | **A** verde ou **Start** confirma. **B** vermelho cancela. No teclado, use **Enter** e **Esc**. |
| Salvar ou carregar | **Shift + F1 a F10** salva em um dos dez espaços. **F1 a F10** carrega o espaço correspondente. Faça uma cópia da pasta `Jogo/saves` antes de atualizar. |
| Tela e som | **Alt + Enter** alterna a tela cheia. **Shift + P** pausa. **+** e **−** do teclado numérico ajustam o volume. |
| Assistir ao bot | Abra `Assistir-Bot.cmd` para ver uma demonstração automática com roteiro próprio de três vidas. |

**Configuração dos controles.** Conecte até dois controles, joysticks ou adaptadores de arcade compatíveis por USB ou Bluetooth. O reconhecimento depende do driver do Windows e da SDL. É possível conectar durante a partida, inverter P1 e P2 e combinar teclado com controle. Remapeie botões, eixos e direcional POV, ajuste a zona morta de 10% a 90% ou restaure o padrão. Os perfis ficam salvos por modelo e porta. Para mudar as teclas, edite `Jogo/keybinds.ini` com o jogo fechado. As preferências de vídeo, áudio e idioma ficam salvas entre sessões.

**Cheats.** Em **Controles e cheats**, ative vidas infinitas, bombas infinitas ou tiro automático separadamente para cada jogador. Vidas e bombas infinitas mantêm uma reserva mínima de três. O tiro automático dispara sem segurar o botão. As ajudas começam desligadas a cada execução. Desativá-las mantém os recursos já recebidos, inclusive os registrados ao salvar.

**Seleção de fase.** Escolha uma fase de 1 a 8 e confirme duas vezes. **Salve antes de trocar.** O seletor substitui a partida atual por uma entrada individual com três vidas e três bombas. Pontuação e equipamentos vêm da cena de entrada da fase. Os salvamentos anteriores permanecem intactos.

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

