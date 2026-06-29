import os
import shutil
import sys
from pathlib import Path
from datetime import datetime

# Default Steam paths for CS 1.6 / CZ
DEFAULT_HL_PATH = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Half-Life")

# Categories of resources we can swap
CATEGORIES = {
    "models": "Weapon, Player, and Hostage models",
    "sounds": "Weapon, Radio, Hostage, Player, and Item sound effects",
    "sprites": "HUD elements, Radar, Crosshairs, and Weapon icons",
    "portraits": "VGUI class selection portraits and buy menu weapon pictures"
}

def get_hl_path(custom_path=None):
    """Resolve and validate the Half-Life directory path."""
    if custom_path:
        path = Path(custom_path)
    else:
        path = DEFAULT_HL_PATH
    
    if not path.exists():
        return None
    
    cstrike_dir = path / "cstrike"
    czero_dir = path / "czero"
    
    if not cstrike_dir.exists() or not czero_dir.exists():
        return None
        
    return path

def create_backup(hl_path, selected_categories):
    """Create a unified backup of the czero folders being modified."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = hl_path / "czero" / f"backup_{timestamp}"
    
    print(f"[*] Creating backup of original CS:CZ files to {backup_dir.name}...")
    
    backup_created = False
    try:
        # Create backup directory structure
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Backup models if selected
        if "models" in selected_categories:
            cz_models = hl_path / "czero" / "models"
            if cz_models.exists():
                shutil.copytree(cz_models, backup_dir / "models")
                backup_created = True
                
        # Backup sounds if selected
        if "sounds" in selected_categories:
            cz_sound = hl_path / "czero" / "sound"
            if cz_sound.exists():
                shutil.copytree(cz_sound, backup_dir / "sound")
                backup_created = True

        # Backup sprites if selected
        if "sprites" in selected_categories:
            cz_sprites = hl_path / "czero" / "sprites"
            if cz_sprites.exists():
                shutil.copytree(cz_sprites, backup_dir / "sprites")
                backup_created = True

        # Backup portraits/gfx if selected
        if "portraits" in selected_categories:
            cz_gfx_vgui = hl_path / "czero" / "gfx" / "vgui"
            if cz_gfx_vgui.exists():
                backup_gfx = backup_dir / "gfx" / "vgui"
                backup_gfx.mkdir(parents=True, exist_ok=True)
                shutil.copytree(cz_gfx_vgui, backup_gfx, dirs_exist_ok=True)
                backup_created = True
                
            cz_gfx_skins = hl_path / "czero" / "gfx" / "thumbnails" / "skins"
            if cz_gfx_skins.exists():
                backup_skins = backup_dir / "gfx" / "thumbnails" / "skins"
                backup_skins.mkdir(parents=True, exist_ok=True)
                shutil.copytree(cz_gfx_skins, backup_skins, dirs_exist_ok=True)
                backup_created = True
                
        if backup_created:
            print(f"[+] Backup completed successfully: {backup_dir.name}")
            return backup_dir
        else:
            print("[-] No items found to back up.")
            # Remove empty directory if nothing was backed up
            if backup_dir.exists() and not any(backup_dir.iterdir()):
                backup_dir.rmdir()
            return None
    except Exception as e:
        print(f"[-] Failed to create backup: {e}")
        # Clean up partial backup
        if backup_dir.exists():
            shutil.rmtree(backup_dir, ignore_errors=True)
        return None

def list_backups(hl_path):
    """List available backups in czero."""
    czero_dir = hl_path / "czero"
    backups = sorted(
        [d for d in czero_dir.iterdir() if d.is_dir() and d.name.startswith("backup_")],
        key=lambda d: d.name,
        reverse=True
    )
    return backups

def restore_backup(hl_path, backup_dir_name=None):
    """Restore czero resources from a backup folder."""
    czero_dir = hl_path / "czero"
    
    backups = list_backups(hl_path)
    if not backups:
        print("[-] No backups found in czero/ directory.")
        return False
        
    if backup_dir_name:
        selected_backup = czero_dir / backup_dir_name
        if not selected_backup.exists():
            print(f"[-] Specified backup directory {backup_dir_name} does not exist.")
            return False
    else:
        selected_backup = backups[0]
        
    print(f"[*] Restoring CS:CZ resources from {selected_backup.name}...")
    try:
        # Restore models
        backup_models = selected_backup / "models"
        if backup_models.exists():
            target_models = czero_dir / "models"
            if target_models.exists():
                shutil.rmtree(target_models)
            shutil.copytree(backup_models, target_models)
            print("    Restored models folder.")
            
        # Restore sounds
        backup_sound = selected_backup / "sound"
        if backup_sound.exists():
            target_sound = czero_dir / "sound"
            if target_sound.exists():
                shutil.rmtree(target_sound)
            shutil.copytree(backup_sound, target_sound)
            print("    Restored sound folder.")

        # Restore sprites
        backup_sprites = selected_backup / "sprites"
        if backup_sprites.exists():
            target_sprites = czero_dir / "sprites"
            if target_sprites.exists():
                shutil.rmtree(target_sprites)
            shutil.copytree(backup_sprites, target_sprites)
            print("    Restored sprites folder.")

        # Restore portraits (gfx/vgui)
        backup_gfx_vgui = selected_backup / "gfx" / "vgui"
        if backup_gfx_vgui.exists():
            target_gfx_vgui = czero_dir / "gfx" / "vgui"
            if target_gfx_vgui.exists():
                shutil.rmtree(target_gfx_vgui)
            shutil.copytree(backup_gfx_vgui, target_gfx_vgui)
            print("    Restored gfx/vgui folder.")
            
        backup_gfx_skins = selected_backup / "gfx" / "thumbnails" / "skins"
        if backup_gfx_skins.exists():
            target_gfx_skins = czero_dir / "gfx" / "thumbnails" / "skins"
            if target_gfx_skins.exists():
                shutil.rmtree(target_gfx_skins)
            shutil.copytree(backup_gfx_skins, target_gfx_skins)
            print("    Restored gfx/thumbnails/skins folder.")

        print("[+] Restore completed successfully!")
        return True
    except Exception as e:
        print(f"[-] Restore failed: {e}")
        return False

def copy_models(hl_path, dry_run=False):
    """Copy CS 1.6 models to CS:CZ."""
    cstrike_models = hl_path / "cstrike" / "models"
    czero_models = hl_path / "czero" / "models"
    
    if not cstrike_models.exists():
        print(f"[-] cstrike/models not found at: {cstrike_models}")
        return False
        
    print("[*] Copying weapon and miscellaneous models...")
    cstrike_mdl_files = [f for f in cstrike_models.glob("*.mdl") if f.is_file()]
    copied_count = 0
    for file in cstrike_mdl_files:
        name = file.name
        target_file = czero_models / name
        is_weapon = name.startswith(('v_', 'p_', 'w_'))
        is_hostage = name.startswith('hostage')
        
        if is_weapon and not is_hostage:
            if not dry_run:
                shutil.copy2(file, target_file)
            copied_count += 1
            if name == "v_glock18.mdl":
                lowres_target = czero_models / "v_glock18lowres.mdl"
                if not dry_run:
                    shutil.copy2(file, lowres_target)
                copied_count += 1
            if name == "w_c4.mdl":
                wbomb_target = czero_models / "w_bomb.mdl"
                if not dry_run:
                    shutil.copy2(file, wbomb_target)
                copied_count += 1
    print(f"[+] Swapped {copied_count} weapon/prop model files.")

    # Player models
    print("[*] Copying player models...")
    cstrike_player_dir = cstrike_models / "player"
    czero_player_dir = czero_models / "player"
    
    if cstrike_player_dir.exists() and czero_player_dir.exists():
        player_dirs = [d for d in cstrike_player_dir.iterdir() if d.is_dir()]
        cz_mappings = {
            "spetsnaz": "gign",
            "militia": "guerilla"
        }
        for p_dir in player_dirs:
            target_p_dir = czero_player_dir / p_dir.name
            if not dry_run:
                if target_p_dir.exists():
                    shutil.rmtree(target_p_dir)
                shutil.copytree(p_dir, target_p_dir)
            
        for cz_model, cs_source in cz_mappings.items():
            source_p_dir = cstrike_player_dir / cs_source
            target_p_dir = czero_player_dir / cz_model
            if source_p_dir.exists():
                if not dry_run:
                    if target_p_dir.exists():
                        shutil.rmtree(target_p_dir)
                    target_p_dir.mkdir(parents=True, exist_ok=True)
                    source_mdl = source_p_dir / f"{cs_source}.mdl"
                    target_mdl = target_p_dir / f"{cz_model}.mdl"
                    if source_mdl.exists():
                        shutil.copy2(source_mdl, target_mdl)
                print(f"[+] Mapped CZ player '{cz_model}' using CS 1.6 '{cs_source}' model.")
    else:
        print("[-] Player model directories not found. Skipping player copy.")

    # Shield models
    print("[*] Copying shield models...")
    cstrike_shield_dir = cstrike_models / "shield"
    czero_shield_dir = czero_models / "shield"
    
    if cstrike_shield_dir.exists():
        if not dry_run:
            if czero_shield_dir.exists():
                shutil.rmtree(czero_shield_dir)
            shutil.copytree(cstrike_shield_dir, czero_shield_dir)
        print("[+] Swapped shield models.")
    else:
        print("[-] Shield model directory not found. Skipping shield copy.")

    # Hostage models
    print("[*] Copying and mapping hostage models...")
    hostage_base = cstrike_models / "hostage.mdl"
    if hostage_base.exists():
        hostage_subfiles = [cstrike_models / f"hostage{i:02d}.mdl" for i in range(1, 9)]
        hostage_subfiles = [f for f in hostage_subfiles if f.exists()]
        cz_hostage_letters = ["A", "B", "C", "D"]
        for letter in cz_hostage_letters:
            target_hostage_base = czero_models / f"hostage{letter}.mdl"
            if not dry_run:
                shutil.copy2(hostage_base, target_hostage_base)
            for subfile in hostage_subfiles:
                sub_num = subfile.name[-6:-4]
                target_subfile = czero_models / f"hostage{letter}{sub_num}.mdl"
                if not dry_run:
                    shutil.copy2(subfile, target_subfile)
            print(f"[+] Mapped CZ hostage '{letter}' using CS 1.6 'hostage' and sequence files.")
    else:
        print("[-] CS 1.6 hostage.mdl not found. Skipping hostage mapping.")
    return True

def copy_sounds(hl_path, dry_run=False):
    """Copy all CS 1.6 sound files recursively to CS:CZ and copy Valve fallback sounds to override custom CZ sounds."""
    cstrike_sound = hl_path / "cstrike" / "sound"
    czero_sound = hl_path / "czero" / "sound"
    valve_sound = hl_path / "valve" / "sound"
    
    if not cstrike_sound.exists():
        print(f"[-] cstrike/sound not found at: {cstrike_sound}")
        return False
        
    print("[*] Copying all CS 1.6 sound files recursively...")
    src_files = [f for f in cstrike_sound.rglob("*") if f.is_file()]
    copied_count = 0
    for file in src_files:
        relative_path = file.relative_to(cstrike_sound)
        target_file = czero_sound / relative_path
        
        if not dry_run:
            target_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file, target_file)
        copied_count += 1
        
    print(f"[+] Copied {copied_count} sound files to czero/sound.")
    
    # Special mapping: map CS 1.6's items/tr_kevlar.wav to CZ's items/kevlar.wav
    tr_kevlar_src = cstrike_sound / "items" / "tr_kevlar.wav"
    kevlar_dest = czero_sound / "items" / "kevlar.wav"
    if tr_kevlar_src.exists():
        if not dry_run:
            shutil.copy2(tr_kevlar_src, kevlar_dest)
        print("[+] Mapped tr_kevlar.wav to czero/sound/items/kevlar.wav for 1.6 buy sound.")

    # Valve/HL1 fallback sounds that CS 1.6 uses but CS:CZ overrides with custom/HD versions
    valve_fallbacks = [
        "common/wpn_select.wav",
        "items/9mmclip1.wav",
        "items/9mmclip2.wav",
        "items/ammopickup1.wav",
        "items/ammopickup2.wav",
        "items/clipinsert1.wav",
        "items/cliprelease1.wav",
        "items/flashlight1.wav",
        "items/guncock1.wav",
        "items/gunpickup2.wav",
        "player/pl_shell2.wav",
        "player/pl_shell3.wav",
        "ui/buttonclick.wav",
        "ui/buttonclickrelease.wav",
        "ui/buttonrollover.wav",
        "weapons/debris1.wav",
        "weapons/debris2.wav",
        "weapons/debris3.wav",
        "weapons/explode3.wav",
        "weapons/explode4.wav",
        "weapons/explode5.wav",
        "weapons/sshell1.wav",
        "weapons/sshell2.wav",
        "weapons/sshell3.wav"
    ]
    
    if valve_sound.exists():
        print("[*] Overriding CS:CZ custom sounds with Valve/Half-Life 1 classic fallbacks...")
        valve_copied = 0
        for rel_path_str in valve_fallbacks:
            src_file = valve_sound / rel_path_str
            dest_file = czero_sound / rel_path_str
            if src_file.exists():
                if not dry_run:
                    dest_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_file, dest_file)
                valve_copied += 1
        print(f"[+] Overwrote {valve_copied} custom CS:CZ sounds with classic Valve versions.")
    else:
        print("[-] valve/sound folder not found. Skipping fallback sound copy.")
        
    return True

def copy_sprites(hl_path, dry_run=False):
    """Copy CS 1.6 sprites to CS:CZ."""
    cstrike_sprites = hl_path / "cstrike" / "sprites"
    czero_sprites = hl_path / "czero" / "sprites"
    
    if not cstrike_sprites.exists():
        print(f"[-] cstrike/sprites not found at: {cstrike_sprites}")
        return False
        
    print("[*] Copying HUD sprites and icon configurations...")
    # Get all sprite files recursively
    src_files = [f for f in cstrike_sprites.rglob("*") if f.is_file()]
    copied_count = 0
    for file in src_files:
        relative_path = file.relative_to(cstrike_sprites)
        target_file = czero_sprites / relative_path
        
        if not dry_run:
            target_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file, target_file)
        copied_count += 1
    print(f"[+] Copied {copied_count} sprite / HUD configuration files.")
    return True

def resize_uncompressed_tga(src_path, dest_path, target_width=96, target_height=96, target_bpp=24):
    """Resizes and crops a CS 1.6 playermodel selection TGA to a zoomed 96x96 @ 24bpp close-up with standard bottom-left orientation."""
    try:
        import struct
        import os
        with open(src_path, 'rb') as f:
            header = bytearray(f.read(18))
            if len(header) < 18:
                return False
            id_length = header[0]
            color_map_type = header[1]
            image_type = header[2]
            
            # We only support uncompressed true-color (type 2)
            if image_type != 2:
                return False
                
            width, height, bpp = struct.unpack('<HHB', header[12:17])
            
            # Skip ID and color map if present
            f.read(id_length)
            if color_map_type != 0:
                color_map_length = struct.unpack('<H', header[5:7])[0]
                color_map_entry_size = header[7]
                f.read(color_map_length * (color_map_entry_size // 8))
                
            # Read pixel data
            bytes_per_pixel = bpp // 8
            pixel_data = f.read(width * height * bytes_per_pixel)
            
        if len(pixel_data) < width * height * bytes_per_pixel:
            return False
            
        # 1. Find bounding box of non-black/non-transparent pixels to locate the model
        min_x, max_x = width, 0
        min_y, max_y = height, 0
        for y in range(height):
            for x in range(width):
                src_idx = (y * width + x) * bytes_per_pixel
                b, g, r = pixel_data[src_idx:src_idx+3]
                a = pixel_data[src_idx+3] if bytes_per_pixel == 4 else 255
                if (r > 15 or g > 15 or b > 15) and a > 15:
                    if x < min_x: min_x = x
                    if x > max_x: max_x = x
                    if y < min_y: min_y = y
                    if y > max_y: max_y = y
                    
        # Fallback to full width/height if model is not detected
        if min_x >= max_x or min_y >= max_y:
            min_x, max_x = 0, width
            min_y, max_y = 0, height
            
        center_x = (min_x + max_x) // 2
        
        # Crop square centered horizontally at center_x and vertically at upper body (towards max_y)
        # 120x120 is the ideal crop size to zoom in on head/chest for 196px height images
        crop_size = 120
        x_start = center_x - crop_size // 2
        y_start = max_y - crop_size
        
        # Clamp to image boundaries
        if x_start < 0: x_start = 0
        if y_start < 0: y_start = 0
        if x_start + crop_size > width: x_start = width - crop_size
        if y_start + crop_size > height: y_start = height - crop_size
        
        # 2. Scale cropped area using nearest neighbor
        # Bottom-left destination y maps directly to bottom-left source y since both use standard orientation
        new_pixel_data = bytearray()
        for y in range(target_height):
            src_y = y_start + int(y * crop_size / target_height)
            for x in range(target_width):
                src_x = x_start + int(x * crop_size / target_width)
                src_idx = (src_y * width + src_x) * bytes_per_pixel
                
                b = pixel_data[src_idx]
                g = pixel_data[src_idx+1]
                r = pixel_data[src_idx+2]
                
                new_pixel_data.append(b)
                new_pixel_data.append(g)
                new_pixel_data.append(r)
                
                if target_bpp == 32:
                    a = pixel_data[src_idx+3] if bytes_per_pixel == 4 else 255
                    new_pixel_data.append(a)
                    
        new_header = bytearray(18)
        new_header[2] = 2 # Uncompressed true-color
        struct.pack_into('<HHB', new_header, 12, target_width, target_height, target_bpp)
        new_header[17] = 0 # Bottom-left orientation (standard), 0 attribute bits
        
        if os.path.exists(dest_path):
            os.remove(dest_path)
            
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        with open(dest_path, 'wb') as f:
            f.write(new_header)
            f.write(new_pixel_data)
        return True
    except Exception as e:
        print(f"[-] Error resizing TGA {src_path.name}: {e}")
        return False

def copy_portraits(hl_path, dry_run=False):
    """Copy VGUI playermodel face portraits and buy menu weapon TGAs."""
    cstrike_vgui = hl_path / "cstrike" / "gfx" / "vgui"
    czero_vgui = hl_path / "czero" / "gfx" / "vgui"
    czero_skins = hl_path / "czero" / "gfx" / "thumbnails" / "skins"
    
    if not cstrike_vgui.exists():
        print(f"[-] cstrike/gfx/vgui not found at: {cstrike_vgui}")
        return False
        
    print("[*] Copying VGUI portraits and weapon buy menu graphics...")
    tga_files = [f for f in cstrike_vgui.glob("*.tga") if f.is_file()]
    
    copied_vgui_count = 0
    for file in tga_files:
        name = file.name
        target_file = czero_vgui / name
        
        if not dry_run:
            shutil.copy2(file, target_file)
        copied_vgui_count += 1
        
    # Map CZ-exclusive portraits: spetsnaz.tga and militia.tga
    mappings = {
        "spetsnaz.tga": "gign.tga",
        "militia.tga": "guerilla.tga"
    }
    
    for dest, src in mappings.items():
        src_file = cstrike_vgui / src
        dest_file = czero_vgui / dest
        
        if src_file.exists():
            if not dry_run:
                shutil.copy2(src_file, dest_file)
            print(f"[+] Mapped VGUI portrait '{dest}' from CS 1.6 '{src}' graphic.")
            copied_vgui_count += 1
            
    print(f"[+] Swapped {copied_vgui_count} VGUI menu graphic (TGA) files.")
    
    # Copy and map to Career Mode skins thumbnails (resizing to 96x96 @ 24bpp)
    if czero_skins.exists():
        print("[*] Resizing and copying Career Mode / Tour of Duty skin thumbnails...")
        skin_names = [
            "arctic.tga", "gign.tga", "gsg9.tga", "guerilla.tga",
            "leet.tga", "sas.tga", "terror.tga", "urban.tga",
            "ct_random.tga", "t_random.tga"
        ]
        
        copied_skins_count = 0
        for name in skin_names:
            src_file = cstrike_vgui / name
            dest_file = czero_skins / name
            if src_file.exists():
                if not dry_run:
                    resize_uncompressed_tga(src_file, dest_file, 96, 96, 24)
                copied_skins_count += 1
                
        # Map CZ-exclusive career skins
        for dest, src in mappings.items():
            src_file = cstrike_vgui / src
            dest_file = czero_skins / dest
            if src_file.exists():
                if not dry_run:
                    resize_uncompressed_tga(src_file, dest_file, 96, 96, 24)
                copied_skins_count += 1
                print(f"[+] Mapped and resized career thumbnail '{dest}' from CS 1.6 '{src}' graphic.")
                
        print(f"[+] Swapped {copied_skins_count} Career Mode teammate thumbnail files.")
    else:
        print("[-] czero/gfx/thumbnails/skins folder not found. Skipping teammate thumbnail copy.")
        
    return True

def run_swapper(hl_path, selected_categories, dry_run=False):
    """Orchestrate the resource swapping process."""
    if not dry_run:
        # Create a unified backup before applying changes
        if not create_backup(hl_path, selected_categories):
            print("[-] Aborting swap operation due to backup failure.")
            return False
            
    print("\n" + "=" * 50)
    if dry_run:
        print("          DRY RUN - NO FILES WILL BE MODIFIED")
    else:
        print("          APPLYING RESOURCE SWAP OPERATION")
    print("=" * 50)
    
    success = True
    if "models" in selected_categories:
        print("\n--- SWAPPING MODELS ---")
        if not copy_models(hl_path, dry_run):
            success = False
            
    if "sounds" in selected_categories:
        print("\n--- SWAPPING SOUNDS ---")
        if not copy_sounds(hl_path, dry_run):
            success = False
            
    if "sprites" in selected_categories:
        print("\n--- SWAPPING SPRITES ---")
        if not copy_sprites(hl_path, dry_run):
            success = False
            
    if "portraits" in selected_categories:
        print("\n--- SWAPPING VGUI PORTRAITS ---")
        if not copy_portraits(hl_path, dry_run):
            success = False
            
    print("\n" + "=" * 50)
    if success:
        if dry_run:
            print("[+] Dry run completed successfully!")
        else:
            print("[+] Resource swap completed successfully! Enjoy CS 1.6 assets in CZ!")
    else:
        print("[-] Swap completed with errors. Check output above.")
    print("=" * 50)
    return success

def unlock_campaign_missions(hl_path, dry_run=False):
    """Unlock all Tour of Duty missions/maps and medals by deploying a 100% completed profile."""
    print("[*] Unlocking all Tour of Duty / Campaign missions & medals...")
    
    czero_dir = hl_path / "czero"
    save_dir = czero_dir / "Save"
    if not save_dir.exists():
        if not dry_run:
            save_dir.mkdir(parents=True, exist_ok=True)
            
    # Hex data for CZProfile-SaveGame_Pro.czp (100% completed save)
    CZP_HEX = (
        "435a5000040000005361766547616d652e50726f000710000002010101010114054d6176657269636b004261726e65790045"
        "61676c6500537465656c00546578001264655f647573745f637a000163735f6f66666963655f637a000164655f70726f6469"
        "67795f637a000164655f74696465735f637a000163735f6974616c795f637a000164655f696e6665726e6f5f637a00016465"
        "5f64757374325f637a000163735f6d696c697469615f637a000164655f7374616469756d5f637a000164655f636861746561"
        "755f637a000163735f686176616e615f637a000164655f6362626c655f637a000164655f617a7465635f637a000163735f64"
        "6f776e65645f637a000164655f61697273747269705f637a000164655f706972616e6573695f637a000164655f666173746c"
        "696e655f637a000164655f746f726e5f637a000164655f746f726e5f637a001301140542656e00477573005175696e637900"
        "5374616e6c6579005665726e001264655f647573745f637a000163735f6f66666963655f637a000164655f706972616e6573"
        "695f637a000164655f666173746c696e655f637a000164655f746f726e5f637a000164655f746f726e5f637a00130118054d"
        "6176657269636b0053616d004561676c6500537465656c00546578001264655f647573745f637a000163735f6f6666696365"
        "5f637a000164655f706972616e6573695f637a000164655f666173746c696e655f637a000164655f746f726e5f637a000164"
        "655f746f726e5f637a00130118054d6176657269636b0053616d004561676c6500537465656c00546578001264655f647573"
        "745f637a000163735f6f66666963655f637a000164655f706972616e6573695f637a000164655f666173746c696e655f637a"
        "000164655f746f726e5f637a000164655f746f726e5f637a0017011a05537465656c004d6176657269636b004261726e6579"
        "0041636500546578001264655f647573745f637a000163735f6f66666963655f637a000164655f706972616e6573695f637a"
        "000164655f666173746c696e655f637a000164655f746f726e5f637a000164655f746f726e5f637a0017011a05537465656c"
        "004d6176657269636b004261726e65790041636500546578001264655f647573745f637a000163735f6f66666963655f637a"
        "000164655f706972616e6573695f637a000164655f666173746c696e655f637a000164655f746f726e5f637a000164655f74"
        "6f726e5f637a0019000100000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000004000000000000000000000000000000000000000000000000000000000000"
        "000000000000000000000500000004000000000000000000000000000000a000000000000000000000000000000000000000"
        "0000000000000000000000000000000000050000000000000000000000a00000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
        "0000000000000057b7fe03"
    )
    
    # Hex data for SaveGame_Pro.cfg (only cl_career_difficulty and cl_levellocks to prevent settings override)
    CFG_HEX = (
        "636c5f6361726565725f646966666963756c7479202230220a636c5f6c6576656c6c6f636b73202231303438353734220a"
    )
    
    try:
        czp_bytes = bytes.fromhex(CZP_HEX)
        cfg_bytes = bytes.fromhex(CFG_HEX)
        
        # Files to deploy
        deploy_targets = [
            (save_dir / "CZProfile-SaveGame_Pro.czp", czp_bytes),
            (save_dir / "SaveGame_Pro.cfg", cfg_bytes)
        ]
        
        for path, content in deploy_targets:
            if not dry_run:
                # Backup if file exists
                if path.exists():
                    shutil.copy2(path, path.with_name(path.name + ".bak"))
                path.write_bytes(content)
            print(f"  [+] Deployed completed profile file: {path.name}")
            
        print("[+] Unlocked all 4 difficulty levels (with all medals and maps secured) via 100% completed profile.")
    except Exception as e:
        print(f"  [-] Failed to deploy completed profile: {e}")

    # 2. Write cl_levellocks to config files
    config_paths = [
        czero_dir / "config.cfg",
        czero_dir / "userconfig.cfg",
        czero_dir / "autoexec.cfg"
    ]
    if save_dir.exists():
        config_paths.extend(save_dir.glob("*.cfg"))
        
    line_to_add = '\ncl_levellocks "1048574"\n'
    print("[*] Adding cl_levellocks config to prevent future locks...")
    for cfg_path in config_paths:
        if cfg_path.exists() or cfg_path.name in ("userconfig.cfg", "autoexec.cfg"):
            try:
                content = ""
                if cfg_path.exists():
                    content = cfg_path.read_text(errors='ignore')
                
                if 'cl_levellocks' not in content:
                    if not dry_run:
                        if cfg_path.exists():
                            shutil.copy2(cfg_path, cfg_path.with_name(cfg_path.name + ".bak"))
                        with open(cfg_path, 'a') as f:
                            f.write(line_to_add)
                    print(f"  [+] Appended cl_levellocks to {cfg_path.name}")
                else:
                    lines = content.splitlines()
                    updated = False
                    for i, line in enumerate(lines):
                        if line.strip().startswith('cl_levellocks'):
                            lines[i] = 'cl_levellocks "1048574"'
                            updated = True
                    if updated:
                        if not dry_run:
                            cfg_path.write_text('\n'.join(lines) + '\n')
                        print(f"  [+] Updated cl_levellocks in {cfg_path.name}")
                    else:
                        print(f"  [~] cl_levellocks already set in {cfg_path.name}")
            except Exception as e:
                print(f"  [-] Error modifying config {cfg_path.name}: {e}")
                
    # 3. Create silent weapon scroll sound files
    sound_dir = czero_dir / "sound" / "common"
    if not sound_dir.exists():
        if not dry_run:
            sound_dir.mkdir(parents=True, exist_ok=True)
            
    sounds = ['wpn_select.wav', 'wpn_moveselect.wav', 'wpn_hudon.wav', 'wpn_hudoff.wav', 'wpn_denyselect.wav']
    import struct
    sr = 11025
    dur = int(sr * 0.01)
    data = b'\x80' * dur
    header = struct.pack('<4sI4s4sIHHIIHH4sI', b'RIFF', 36+dur, b'WAVE', b'fmt ', 16, 1, 1, sr, sr, 1, 8, b'data', dur)
    wav_content = header + data
    
    print("[*] Deploying silent weapon selection scroll sounds...")
    for s in sounds:
        target = sound_dir / s
        if not dry_run:
            target.write_bytes(wav_content)
        print(f"  [+] Deployed silent sound: {s}")
        
    # 4. Append FPS unlock configurations to userconfig.cfg
    userconfig_path = czero_dir / "userconfig.cfg"
    fps_lines = [
        "",
        "// FPS unlock settings",
        'fps_max "999"',
        'fps_override "1"',
        'gl_vsync "0"',
        ""
    ]
    
    try:
        content = ""
        if userconfig_path.exists():
            content = userconfig_path.read_text(errors='ignore')
            
        lines = content.splitlines()
        # Remove any existing versions of these settings to avoid duplicates
        lines = [l for l in lines if not any(k in l for k in ['fps_max', 'fps_override', 'gl_vsync'])]
        
        # Add the settings back
        lines.extend(fps_lines)
        if not dry_run:
            userconfig_path.write_text('\n'.join(lines) + '\n')
        print("  [+] Configured FPS unlock (fps_max 999, fps_override 1, gl_vsync 0) in userconfig.cfg")
    except Exception as e:
        print(f"  [-] Error modifying userconfig.cfg: {e}")
        
    return True

def main():
    print("=" * 60)
    print("   Counter-Strike 1.6 to Condition Zero Resource Swapper")
    print("=" * 60)
    
    import argparse
    parser = argparse.ArgumentParser(description="Import CS 1.6 assets (models, sound, HUD) to CS:CZ.")
    parser.add_argument("--hl-path", help="Path to Steam's Half-Life common folder")
    parser.add_argument("--swap", help="Swap categories, comma separated: models,sounds,sprites,portraits or 'all'")
    parser.add_argument("--restore", action="store_true", help="Restore CS:CZ original models and assets from backup")
    parser.add_argument("--unlock", action="store_true", help="Unlock all campaign and Tour of Duty missions/medals")
    parser.add_argument("--dry-run", action="store_true", help="Dry run without modifying files")
    args = parser.parse_args()
    
    # Resolve path
    hl_path = get_hl_path(args.hl_path)
    if not hl_path:
        print(f"[-] Could not find standard Half-Life directory at default path:")
        print(f"    {DEFAULT_HL_PATH}")
        custom_input = input("\nPlease enter the path to your 'Half-Life' folder:\n> ").strip()
        if custom_input:
            hl_path = get_hl_path(custom_input)
            
    if not hl_path:
        print("\n[-] Error: Invalid Half-Life path. The directory must contain 'cstrike' and 'czero' folders.")
        sys.exit(1)
        
    print(f"[+] Located game folders at: {hl_path}\n")
    
    # Handle CLI restore
    if args.restore:
        restore_backup(hl_path)
        sys.exit(0)
        
    # Handle CLI unlock
    if args.unlock:
        unlock_campaign_missions(hl_path, dry_run=args.dry_run)
        sys.exit(0)
        
    # Handle CLI swap
    if args.swap:
        if args.swap.lower() == "all":
            selected = list(CATEGORIES.keys())
        else:
            selected = [cat.strip().lower() for cat in args.swap.split(",") if cat.strip().lower() in CATEGORIES]
            
        if not selected:
            print("[-] No valid categories selected. Available: models, sounds, sprites, portraits")
            sys.exit(1)
            
        run_swapper(hl_path, selected, dry_run=args.dry_run)
        sys.exit(0)
        
    # Interactive Mode
    print("Select an option:")
    print("1. Custom Swap (Choose what to copy from CS 1.6 -> CZ)")
    print("2. Swap ALL resources (Models, Sounds, Sprites, Portraits)")
    print("3. Restore original CZ resources from backup")
    print("4. Unlock all Tour of Duty / Campaign missions & medals")
    print("5. Exit")
    
    try:
        choice = input("> ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
        sys.exit(0)
        
    if choice == "1":
        selected = []
        print("\nSelect components to swap (y/n):")
        for cat, desc in CATEGORIES.items():
            yn = input(f"  Swap {cat.upper()} ({desc})? (y/n, default: y): ").strip().lower()
            if yn != 'n':
                selected.append(cat)
        
        if not selected:
            print("[-] No categories selected. Exiting.")
            sys.exit(0)
            
        run_swapper(hl_path, selected, dry_run=args.dry_run)
        
    elif choice == "2":
        run_swapper(hl_path, list(CATEGORIES.keys()), dry_run=args.dry_run)
        
    elif choice == "3":
        backups = list_backups(hl_path)
        if not backups:
            print("[-] No backups found.")
            sys.exit(1)
            
        print("\nAvailable backups:")
        for idx, backup in enumerate(backups, 1):
            print(f"{idx}. {backup.name}")
            
        try:
            backup_choice = input("\nSelect backup to restore (default: 1):\n> ").strip()
            if not backup_choice:
                selected_idx = 0
            else:
                selected_idx = int(backup_choice) - 1
                
            if 0 <= selected_idx < len(backups):
                restore_backup(hl_path, backups[selected_idx].name)
            else:
                print("[-] Invalid choice.")
        except ValueError:
            print("[-] Invalid choice.")
            
    elif choice == "4":
        unlock_campaign_missions(hl_path, dry_run=args.dry_run)
        
    else:
        print("Exiting.")

if __name__ == "__main__":
    main()
