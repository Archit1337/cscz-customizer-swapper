# Counter-Strike: Condition Zero Customizer & CS 1.6 Resource Swapper

A lightweight, all-in-one Python script to customize and optimize *Counter-Strike: Condition Zero* (CS:CZ). It allows you to swap resources from CS 1.6, unlock the entire Career Mode campaign, smooth out mouse aim, silence annoying weapon scroll click sounds, and unlock your frame rate limits.

**This tool only changes CS:CZ.** Every option writes to the CS:CZ (`czero`) folder only. CS 1.6 is left as the vanilla game: the swapper only *reads* its files to copy them into CS:CZ, and nothing in the CS 1.6 (`cstrike`) folder is ever changed.

---

## Features

### 1. CS 1.6 Resource Swapper
Imports classic, clean CS 1.6 models, sounds, sprites, and portraits to Condition Zero.
*   **Tactical Shield Swap:** Replaces the CZ tactical shield model, animations, and draw sounds with the classic CS 1.6 ones.
*   **Weapons & Skins:** Import original weapon models and player skins.
*   **Sprites & Portraits:** Replaces the detailed CZ HUD portraits/sprites with classic CS 1.6 versions.

### 2. 100% Career Mode (Tour of Duty) Unlocker
*   Adds a career profile named **sugi** with all 18 Tour of Duty maps secured on all 4 difficulty levels (Easy, Normal, Hard, Expert).
*   Awards all career mode medals.
*   Builds the profile from your own game's `CareerGame*.vdf` map lists, in the exact save format the game checks, so it shows up under **New Game > Career**.
*   If **sugi** already exists it is left as is, so progress and hired teammates are kept. A profile named **AllMissionsDone** from an earlier version is renamed to **sugi** (progress kept), so you end up with one profile.
*   Leaves your other profiles, key binds, volume, and player name untouched.
*   Removes the broken `SaveGame_Pro` profile and the unused `cl_levellocks` setting left by earlier versions of this script.

### 3. Silent Weapon Selection Scroll Click Sounds
*   Dynamically generates silent `.wav` overrides for the UI menu scrolling sound effects (`wpn_select.wav`, `wpn_moveselect.wav`, etc.).
*   Keeps the realistic gun cocking and deploy animations but completely silences the annoying menu clicking when scrolling through weapons and grenades.

### 4. FPS Unlock
*   Unlocks the GoldSrc engine's default 100 FPS cap in CS:CZ (`fps_override "1"`, `fps_max "999"`, `gl_vsync "0"` in `userconfig.cfg`).

### 5. Smooth Mouse Aim
*   Turns on raw input (`m_rawinput 1`) and turns off mouse filter (`m_filter 0`) and mouse acceleration (`m_customaccel 0`).
*   These go in CS:CZ's `config.cfg`, so you can still change them from the in-game **Options > Mouse** menu and your changes are kept.
*   If raw input was off, your sensitivity is rescaled to match your Windows pointer speed, so aim feels the same as before, just smoother.
*   Turns off controller input (`joystick "0"`) in `userconfig.cfg`. The game's `controller.cfg` turns it back on at every start, and a connected or virtual controller can cause aim drift. Delete that line if you play with a gamepad.
*   Quit the game before running the script: the game rewrites `config.cfg` when it closes.

### 6. Server Protection
*   Sets `cl_filterstuffcmd "1"` in CS:CZ's `userconfig.cfg`, so servers you join can't change your protected settings (FPS, sensitivity, network rates, key binds).

---

## Prerequisites
1.  **Python:** Make sure Python 3.x is installed (available at [python.org](https://www.python.org/)).
2.  **Game Installed:** Counter-Strike: Condition Zero must be installed on your computer via Steam.

---

## How to Run the Script

Open your terminal or PowerShell in the directory where `swap_models.py` is saved and run one of the following:

### 1. Interactive Menu Mode
```bash
python swap_models.py
```
This launches a CLI menu prompting you to select options for resource swapping, campaign unlocking, or backing up/restoring default assets.

### 2. Complete Unlock & Customization
```bash
python swap_models.py --unlock
```
Deploys the 100% completed **sugi** career profile, smooths mouse aim, turns off controller input, blocks servers from changing your settings, silences the weapon scroll clicks, and unlocks the frame rate in CS:CZ.

### 3. Swap All Assets (CS 1.6 -> CZ)
```bash
python swap_models.py --swap all
```
Copies all models, skins, sounds, and UI graphics from CS 1.6 into CS:CZ. CS 1.6 itself is not changed.

---

## Safe GitHub Hosting Info
Making your repository **Public** on GitHub is the standard way to share and backup code. 
*   **Security:** Anyone can see, download, or copy (fork) your files.
*   **Read-Only for Others:** Only **you** (the repository owner) have permission to upload changes directly to the repository. No one else can edit or overwrite your files without your explicit review and approval (via Pull Requests).
