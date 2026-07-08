#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║        Z-Virus: Dead Silence — Addon Pack Builder           ║
║        Завантаження та збірка всіх аддонів                  ║
║        | Перекладено @CubeCraftStudio                        ║
╚══════════════════════════════════════════════════════════════╝

Використання:
    python3 download_addons.py

Джерела: Zxko.org (API), CurseForge (API), MCPEDL (→CF), MediaFire (CDN)
"""

import os
import sys
import json
import re
import time
import shutil
import zipfile
import gzip
import struct
import requests
from pathlib import Path
from urllib.parse import unquote, urlparse, quote

# ═══════════════════════════════════════════════════════
#  КОНФІГУРАЦІЯ
# ═══════════════════════════════════════════════════════

SCRIPT_DIR = Path(__file__).parent.resolve()
DOWNLOADS_DIR = SCRIPT_DIR / "downloads"
BUILD_DIR = SCRIPT_DIR / "Z-Virus_Dead_Silence"
MEDIAFIRE_TEMPLATE_URL = "https://www.mediafire.com/file/6sd4gkdabtqjzsc/55.mctemplate/file"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:150.0) Gecko/20100101 Firefox/150.0.1"

# ═══════════════════════════════════════════════════════
#  КАТАЛОГ АДДОНІВ (slug → module)
# ═══════════════════════════════════════════════════════

ZXKO_ADDONS = {
    # Module → [(slug, display_name)]
    "01_Core": [
        ("utility-tools", "Utility Tools"),
        ("aether-moa", "Aether Moa"),
        ("cave-dweller-official", "CAVE DWELLER Official"),
        ("item-physics-more", "Item Physics & More"),
        ("dynamic-light", "DYNAMIC LIGHT"),
        ("smooth-craft", "Smooth Craft"),
    ],
    "02_Economy": [
        ("overhauled-villages-1.0", "Overhauled Villages"),
        ("overhauled-farming-food", "Overhauled Farming & Food"),
    ],
    "03_WorldGen": [
        ("basic-structure-generation", "Basic Structure Generation"),
    ],
    "05_Industry": [
        ("factory", "Factory"),
    ],
}

CURSEFORGE_ADDONS = {
    # Module → [(project_id, file_id, display_name)]
    "01_Core": [
        ("1522828", "8194534", "Security Turrets"),
        ("1445390", "7785706", "NatureCraft Overhaul"),
    ],
}

CURSEFORGE_SCRAPE_ADDONS = {
    # Module → [(url, display_name)] — need to find project_id/file_id
    "01_Core": [
        ("https://www.curseforge.com/minecraft-bedrock/addons/no-tree-punching-bedrock-unofficial", "No Tree Punching Bedrock"),
        ("https://www.curseforge.com/minecraft-bedrock/addons/classic-iron-chests", "Classic Iron Chests"),
        ("https://www.curseforge.com/minecraft-bedrock/addons/why-not-day-to-day", "Why Not Day to Day"),
        ("https://www.curseforge.com/minecraft-bedrock/addons/rotator-block-addon-1", "Rotator Block"),
        ("https://www.curseforge.com/minecraft-bedrock/addons/locked-chests-tr", "Locked Chests TR"),
        ("https://www.curseforge.com/minecraft-bedrock/addons/rise-and-survive", "Rise and Survive"),
        ("https://www.curseforge.com/minecraft-bedrock/addons/connected-glass-addon", "Connected Glass"),
    ],
    "03_WorldGen": [
        ("https://www.curseforge.com/minecraft-bedrock/addons/rotten-lands-zombie-apocalypse", "Rotten Lands"),
        ("https://www.curseforge.com/minecraft-bedrock/addons/more-events-remastered", "More Events Remastered"),
        ("https://www.curseforge.com/minecraft-bedrock/addons/structures-plus", "Structures Plus"),
        ("https://www.curseforge.com/minecraft-bedrock/addons/medieval-structures", "Medieval Structures"),
    ],
    "04_Cities": [
        ("https://www.curseforge.com/minecraft-bedrock/addons/ranzies-overgrown-cities", "Overgrown Cities"),
    ],
    "06_Atmosphere": [
        ("https://www.curseforge.com/minecraft-bedrock/addons/immersive-ambient-sounds", "Immersive Ambient Sounds"),
        ("https://www.curseforge.com/minecraft-bedrock/addons/seasons-addon-for-bedrock-edition", "Seasons Addon"),
    ],
    "07_Medical": [
        ("https://www.curseforge.com/minecraft-bedrock/addons/dyingdayz-reborn", "DyingDayZ Reborn"),
    ],
    "09_Independent": [
        ("https://www.curseforge.com/minecraft-bedrock/addons/water-temperature-system", "Water & Temperature System"),
        ("https://www.curseforge.com/minecraft-bedrock/addons/east-asia-conflict", "East Asia Conflict"),
    ],
}


# ═══════════════════════════════════════════════════════
#  Zxko API
# ═══════════════════════════════════════════════════════

def zxko_download(slug, output_path):
    """Завантажити файл з Zxko через API → CDN"""
    api_url = f"https://zxko.org/api/mods/by-slug/{slug}"
    try:
        resp = requests.get(api_url, headers={"User-Agent": UA}, timeout=30)
        if resp.status_code != 200:
            return None, f"API error {resp.status_code}"
        
        data = resp.json()
        mod = data.get("mod", {})
        file_url = mod.get("mod_file_url")
        file_size = int(mod.get("mod_file_size", 0))
        name = mod.get("name", slug)
        
        if not file_url:
            return None, "No file URL"
        
        print(f"    📥 {name} ({file_size/1024/1024:.1f} MB)")
        
        dl = requests.get(file_url, headers={
            "User-Agent": UA,
            "Referer": "https://zxko.org/"
        }, timeout=180, allow_redirects=True)
        
        if dl.status_code != 200:
            return None, f"Download error {dl.status_code}"
        
        if len(dl.content) < 1000:
            return None, f"File too small ({len(dl.content)} bytes)"
        
        with open(output_path, "wb") as f:
            f.write(dl.content)
        
        return output_path, f"OK ({len(dl.content)/1024/1024:.1f} MB)"
    except Exception as e:
        return None, str(e)


# ═══════════════════════════════════════════════════════
#  CurseForge API
# ═══════════════════════════════════════════════════════

def curseforge_download(project_id, file_id, output_path):
    """Завантажити файл з CurseForge API"""
    api_url = f"https://www.curseforge.com/api/v1/mods/{project_id}/files/{file_id}/download"
    try:
        resp = requests.get(api_url, headers={
            "User-Agent": UA,
            "Accept": "application/octet-stream"
        }, allow_redirects=True, timeout=120)
        
        if resp.status_code != 200:
            return None, f"HTTP {resp.status_code}"
        
        if len(resp.content) < 1000:
            return None, f"File too small ({len(resp.content)} bytes)"
        
        with open(output_path, "wb") as f:
            f.write(resp.content)
        
        return output_path, f"OK ({len(resp.content)/1024/1024:.1f} MB)"
    except Exception as e:
        return None, str(e)


def curseforge_find_ids(project_url):
    """Знайти project_id та file_id з URL CurseForge"""
    try:
        resp = requests.get(project_url, headers={"User-Agent": UA}, timeout=30)
        html = resp.text
        
        # Project ID
        pid_match = re.search(r'Project\s+ID\s+(\d+)', html)
        if not pid_match:
            pid_match = re.search(r'"id"\s*:\s*(\d+)', html)
        if not pid_match:
            # Try to find from the page data
            pid_match = re.search(r'/api/v1/mods/(\d+)/', html)
        
        if not pid_match:
            return None, None
        
        project_id = pid_match.group(1)
        
        # File ID from download link
        fid_match = re.search(r'/download/(\d+)', html)
        if fid_match:
            return project_id, fid_match.group(1)
        
        return project_id, None
    except:
        return None, None


# ═══════════════════════════════════════════════════════
#  MediaFire
# ═══════════════════════════════════════════════════════

def mediafire_download(page_url, output_path):
    """Завантажити файл з MediaFire"""
    try:
        resp = requests.get(page_url, headers={"User-Agent": UA}, timeout=30)
        html = resp.text
        
        pattern = r'(https://download\d+\.mediafire\.com/[^"\'<>\s]+)'
        matches = re.findall(pattern, html)
        
        if not matches:
            pattern2 = r'href="(https://[^"]*mediafire[^"]*download[^"]*)"'
            matches = re.findall(pattern2, html)
        
        if matches:
            direct_url = matches[0]
            dl = requests.get(direct_url, headers={"User-Agent": UA}, timeout=180)
            
            if dl.status_code == 200 and len(dl.content) > 1000:
                with open(output_path, "wb") as f:
                    f.write(dl.content)
                return output_path, f"OK ({len(dl.content)/1024/1024:.1f} MB)"
        
        return None, "No CDN URL found"
    except Exception as e:
        return None, str(e)


# ═══════════════════════════════════════════════════════
#  РОЗПАКУВАННЯ .MCADDON/.MCPACK
# ═══════════════════════════════════════════════════════

def extract_addon(archive_path, bp_dest, rp_dest):
    """Розпакувати .mcaddon/.mcpack у BP та RP папки"""
    try:
        with zipfile.ZipFile(archive_path, "r") as z:
            names = z.namelist()
            extracted = []
            
            # Визначити структуру архіву
            has_bp_dir = any("/BP/" in n or n.startswith("BP/") for n in names)
            has_rp_dir = any("/RP/" in n or n.startswith("RP/") for n in names)
            has_behavior = any("behavior" in n.lower() for n in names)
            has_resource = any("resource" in n.lower() for n in names)
            
            for name in names:
                if name.endswith("/") or "__MACOSX" in name or name.startswith("."):
                    continue
                
                is_bp = False
                is_rp = False
                rel_path = name
                
                # Метод 1: Папки BP/ та RP/
                if "BP/" in name:
                    is_bp = True
                    rel_path = name.split("BP/", 1)[-1]
                elif "RP/" in name:
                    is_rp = True
                    rel_path = name.split("RP/", 1)[-1]
                # Метод 2: Папки behavior_ та resource_
                elif "behavior_" in name.lower():
                    parts = name.split("/", 1)
                    if len(parts) > 1:
                        is_bp = True
                        rel_path = parts[1]
                elif "resource_" in name.lower():
                    parts = name.split("/", 1)
                    if len(parts) > 1:
                        is_rp = True
                        rel_path = parts[1]
                else:
                    # Метод 3: Визначити за manifest.json
                    if "manifest.json" in name:
                        try:
                            data = json.loads(z.read(name))
                            mod_type = data.get("modules", [{}])[0].get("type", "")
                            if mod_type in ("data", "script"):
                                is_bp = True
                                rel_path = name.split("/")[-1] if "/" in name else name
                            elif mod_type == "resources":
                                is_rp = True
                                rel_path = name.split("/")[-1] if "/" in name else name
                        except:
                            pass
                
                if not rel_path:
                    continue
                
                if is_bp:
                    dest = bp_dest / rel_path
                elif is_rp:
                    dest = rp_dest / rel_path
                else:
                    continue
                
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(name) as src, open(dest, "wb") as dst:
                    dst.write(src.read())
                extracted.append(str(dest))
            
            return extracted
    except Exception as e:
        print(f"    ❌ Extract error: {e}")
        return []


# ═══════════════════════════════════════════════════════
#  МОДИФІКАЦІЯ MANIFEST.JSON
# ═══════════════════════════════════════════════════════

def fix_manifest(manifest_path):
    """Модифікувати manifest.json згідно інструкції"""
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
        
        header = manifest.get("header", {})
        name = header.get("name", "")
        
        # Додати суфікс
        if "| Перекладено @CubeCraftStudio" not in name:
            header["name"] = f"{name} | Перекладено @CubeCraftStudio"
        
        # min_engine_version
        header["min_engine_version"] = [1, 21, 113]
        
        # Видалити авторів
        for field in ["authors", "contact", "website"]:
            header.pop(field, None)
        
        # Видалити dependencies між BP та RP (залишити script deps)
        if "dependencies" in manifest:
            new_deps = []
            for dep in manifest["dependencies"]:
                if "module_name" in dep and dep["module_name"].startswith("@minecraft/"):
                    new_deps.append(dep)
                elif "uuid" in dep:
                    # Це залежність від іншого паку — видаляємо
                    pass
            if new_deps:
                manifest["dependencies"] = new_deps
            else:
                del manifest["dependencies"]
        
        manifest["header"] = header
        
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        
        return True
    except Exception as e:
        return False


def ensure_localization(pack_dir):
    """Забезпечити наявність української локалізації"""
    texts_dir = pack_dir / "texts"
    texts_dir.mkdir(exist_ok=True)
    
    # languages.json
    langs_path = texts_dir / "languages.json"
    if langs_path.exists():
        try:
            langs = json.loads(langs_path.read_text())
            if "uk_UA" not in langs:
                langs.append("uk_UA")
                langs_path.write_text(json.dumps(langs))
        except:
            langs_path.write_text(json.dumps(["en_US", "uk_UA"]))
    else:
        langs_path.write_text(json.dumps(["en_US", "uk_UA"]))
    
    # uk_UA.lang (якщо немає)
    ua_path = texts_dir / "uk_UA.lang"
    if not ua_path.exists():
        ua_path.write_text("## Ukrainian | Перекладено @CubeCraftStudio\n", encoding="utf-8")


# ═══════════════════════════════════════════════════════
#  ГОЛОВНА ФУНКЦІЯ
# ═══════════════════════════════════════════════════════

def main():
    print("=" * 60)
    print("  🧟 Z-Virus: Dead Silence — Addon Pack Builder")
    print("  | Перекладено @CubeCraftStudio")
    print("=" * 60)
    
    DOWNLOADS_DIR.mkdir(exist_ok=True)
    BUILD_DIR.mkdir(exist_ok=True)
    
    stats = {"ok": 0, "fail": 0, "skip": 0}
    
    # ─── КРОК 1: Завантаження level.dat ───
    print("\n📦 КРОК 1: level.dat")
    level_dat = BUILD_DIR / "level.dat"
    if not level_dat.exists():
        print("  📥 Завантаження шаблону з MediaFire...")
        tpl_path = DOWNLOADS_DIR / "55.mctemplate"
        result, msg = mediafire_download(MEDIAFIRE_TEMPLATE_URL, tpl_path)
        if result:
            try:
                with zipfile.ZipFile(tpl_path, "r") as z:
                    for name in z.namelist():
                        if name.endswith("level.dat"):
                            with z.open(name) as src, open(level_dat, "wb") as dst:
                                dst.write(src.read())
                            print(f"  ✅ level.dat extracted from template")
                            break
            except:
                # Це може бути вже level.dat файл
                shutil.copy2(tpl_path, level_dat)
                print(f"  ✅ level.dat copied")
        else:
            print(f"  ⚠️ MediaFire download failed: {msg}")
            print("  💡 Creating placeholder level.dat — REPLACE WITH REAL FILE!")
            # Створити мінімальний gzip файл
            with gzip.open(level_dat, "wb") as f:
                f.write(b'\x0a\x00\x00')  # Minimal NBT
    else:
        print("  ✅ level.dat already exists")
    
    # ─── КРОК 2: Zxko аддони ───
    print("\n📦 КРОК 2: Zxko аддони (API → CDN)")
    for module_id, addons in ZXKO_ADDONS.items():
        bp_dest = BUILD_DIR / "behavior_packs" / f"{module_id}_BP"
        rp_dest = BUILD_DIR / "resource_packs" / f"{module_id}_RP"
        
        for slug, name in addons:
            safe_name = slug.replace("-", "_")
            dl_path = DOWNLOADS_DIR / f"zxko_{safe_name}.mcaddon"
            
            if dl_path.exists() and dl_path.stat().st_size > 1000:
                print(f"  ⏭️ {name} — already downloaded")
                stats["skip"] += 1
            else:
                print(f"  🔧 {name} (zxko:{slug})")
                result, msg = zxko_download(slug, dl_path)
                if result:
                    print(f"    ✅ {msg}")
                    stats["ok"] += 1
                else:
                    print(f"    ❌ {msg}")
                    stats["fail"] += 1
                    continue
            
            # Розпакувати
            extracted = extract_addon(dl_path, bp_dest, rp_dest)
            for f in extracted:
                if "manifest.json" in f:
                    fix_manifest(Path(f))
                    ensure_localization(Path(f).parent)
    
    # ─── КРОК 3: CurseForge аддони (з відомими ID) ───
    print("\n📦 КРОК 3: CurseForge аддони (direct API)")
    for module_id, addons in CURSEFORGE_ADDONS.items():
        bp_dest = BUILD_DIR / "behavior_packs" / f"{module_id}_BP"
        rp_dest = BUILD_DIR / "resource_packs" / f"{module_id}_RP"
        
        for pid, fid, name in addons:
            safe_name = re.sub(r'[^\w]', '_', name.lower())
            dl_path = DOWNLOADS_DIR / f"cf_{safe_name}.mcaddon"
            
            if dl_path.exists() and dl_path.stat().st_size > 1000:
                print(f"  ⏭️ {name} — already downloaded")
                stats["skip"] += 1
            else:
                print(f"  🔧 {name} (CF:{pid}/{fid})")
                result, msg = curseforge_download(pid, fid, dl_path)
                if result:
                    print(f"    ✅ {msg}")
                    stats["ok"] += 1
                else:
                    print(f"    ❌ {msg}")
                    stats["fail"] += 1
                    continue
            
            extracted = extract_addon(dl_path, bp_dest, rp_dest)
            for f in extracted:
                if "manifest.json" in f:
                    fix_manifest(Path(f))
                    ensure_localization(Path(f).parent)
    
    # ─── КРОК 4: CurseForge аддони (скрапінг URL) ───
    print("\n📦 КРОК 4: CurseForge аддони (scrape URL)")
    for module_id, addons in CURSEFORGE_SCRAPE_ADDONS.items():
        bp_dest = BUILD_DIR / "behavior_packs" / f"{module_id}_BP"
        rp_dest = BUILD_DIR / "resource_packs" / f"{module_id}_RP"
        
        for url, name in addons:
            safe_name = re.sub(r'[^\w]', '_', name.lower())
            dl_path = DOWNLOADS_DIR / f"cf_{safe_name}.mcaddon"
            
            if dl_path.exists() and dl_path.stat().st_size > 1000:
                print(f"  ⏭️ {name} — already downloaded")
                stats["skip"] += 1
            else:
                print(f"  🔧 {name}")
                print(f"    🔍 Finding project_id & file_id...")
                pid, fid = curseforge_find_ids(url)
                
                if pid and fid:
                    print(f"    Found: PID={pid}, FID={fid}")
                    result, msg = curseforge_download(pid, fid, dl_path)
                    if result:
                        print(f"    ✅ {msg}")
                        stats["ok"] += 1
                    else:
                        print(f"    ❌ {msg}")
                        stats["fail"] += 1
                        continue
                elif pid:
                    print(f"    ⚠️ Found PID={pid} but no FID. Trying page scrape...")
                    # Try to get file_id from the files page
                    files_url = f"{url}/files"
                    try:
                        resp = requests.get(files_url, headers={"User-Agent": UA}, timeout=30)
                        fid_match = re.search(r'/download/(\d+)', resp.text)
                        if fid_match:
                            fid = fid_match.group(1)
                            print(f"    Found FID={fid}")
                            result, msg = curseforge_download(pid, fid, dl_path)
                            if result:
                                print(f"    ✅ {msg}")
                                stats["ok"] += 1
                            else:
                                print(f"    ❌ {msg}")
                                stats["fail"] += 1
                                continue
                        else:
                            print(f"    ❌ Could not find file_id")
                            stats["fail"] += 1
                            continue
                    except Exception as e:
                        print(f"    ❌ {e}")
                        stats["fail"] += 1
                        continue
                else:
                    print(f"    ❌ Could not find project_id")
                    stats["fail"] += 1
                    continue
            
            extracted = extract_addon(dl_path, bp_dest, rp_dest)
            for f in extracted:
                if "manifest.json" in f:
                    fix_manifest(Path(f))
                    ensure_localization(Path(f).parent)
    
    # ─── КРОК 5: Створення метаданих ───
    print("\n📦 КРОК 5: Метадані та файли збірки")
    
    # levelname.txt
    (BUILD_DIR / "levelname.txt").write_text("Z-Virus: Dead Silence\n", encoding="utf-8")
    
    # version.json
    import datetime
    version_data = {
        "version": f"v1.0.{datetime.datetime.now().strftime('%Y%m%d%H%M')}",
        "updated_at": datetime.datetime.now().isoformat(),
        "pack_name": "Z-Virus: Dead Silence",
        "author": "@CubeCraftStudio",
        "target_version": "1.26.30",
        "min_engine_version": "1.21.113"
    }
    (BUILD_DIR / "version.json").write_text(json.dumps(version_data, indent=2, ensure_ascii=False), encoding="utf-8")
    
    # texts/
    texts_dir = BUILD_DIR / "texts"
    texts_dir.mkdir(exist_ok=True)
    (texts_dir / "languages.json").write_text('["en_US","uk_UA"]')
    (texts_dir / "en_US.lang").write_text(
        "pack.name=Z-Virus: Dead Silence\n"
        "pack.description=Zombie Apocalypse & Realistic Survival | Перекладено @CubeCraftStudio\n",
        encoding="utf-8"
    )
    (texts_dir / "uk_UA.lang").write_text(
        "pack.name=Z-Virus: Тиша Смерті\n"
        "pack.description=Зомбі Апокаліпсис та Реалістичне Виживання | Перекладено @CubeCraftStudio\n",
        encoding="utf-8"
    )
    
    print("  ✅ Метадані створено")
    
    # ─── ПІДСУМОК ───
    print(f"\n{'═' * 60}")
    print(f"  📊 СТАТИСТИКА:")
    print(f"     ✅ Завантажено: {stats['ok']}")
    print(f"     ⏭️ Пропущено (вже є): {stats['skip']}")
    print(f"     ❌ Помилки: {stats['fail']}")
    print(f"{'═' * 60}")
    print(f"\n  📁 Збірка: {BUILD_DIR}")
    
    # Показати структуру
    bp_count = len(list((BUILD_DIR / "behavior_packs").iterdir()))
    rp_count = len(list((BUILD_DIR / "resource_packs").iterdir()))
    print(f"  📦 Behavior Packs: {bp_count}")
    print(f"  📦 Resource Packs: {rp_count}")
    
    if stats["fail"] > 0:
        print(f"\n  ⚠️ Деякі аддони не завантажено. Перевірте помилки вище.")
        print(f"  💡 Деякі CurseForge URL можуть потребувати InvisiblePlaywright для скрапінгу.")
    
    print(f"\n  ✅ Готово!")
    return stats["fail"] == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
