#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║        Z-Virus: Dead Silence — Addon Pack Builder           ║
║        Завантаження та збірка всіх аддонів                  ║
║        | Перекладено @CubeCraftStudio                        ║
╚══════════════════════════════════════════════════════════════╝

Цей скрипт завантажує всі аддони з різних джерел та збирає
їх у правильну структуру .mctemplate

Використання:
    python3 download_addons.py

Джерела: Zxko.org, CurseForge, MCPEDL, MediaFire, Telegram
"""

import os
import sys
import json
import re
import time
import shutil
import zipfile
import hashlib
import requests
from pathlib import Path
from urllib.parse import unquote, urlparse

# ═══════════════════════════════════════════════════════
#  КОНФІГУРАЦІЯ
# ═══════════════════════════════════════════════════════

SCRIPT_DIR = Path(__file__).parent
DOWNLOADS_DIR = SCRIPT_DIR / "downloads"
BUILD_DIR = SCRIPT_DIR / "Z-Virus_Dead_Silence"

# Назва збірки
PACK_NAME = "Z-Virus: Dead Silence"
PACK_VERSION = [1, 0, 0]

# User-Agent для HTTP запитів
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:150.0) Gecko/20100101 Firefox/150.0.1"

# ═══════════════════════════════════════════════════════
#  КАТАЛОГ АДДОНІВ
# ═══════════════════════════════════════════════════════

ADDON_CATALOG = {
    # ─── МОДУЛЬ №1: ЯДРО ЗБІРКИ ───
    "01_Core": {
        "addons": [
            {"name": "Utility Tools", "source": "zxko", "slug": "utility-tools", "type": "both"},
            {"name": "Aether Moa", "source": "zxko", "slug": "aether-moa", "type": "both"},
            {"name": "No Tree Punching Bedrock", "source": "curseforge", 
             "project_id": "6tried", "file_id": None, "type": "both",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/no-tree-punching-bedrock-unofficial"},
            {"name": "Security Turrets", "source": "curseforge",
             "project_id": "1522828", "file_id": "8194534", "type": "both"},
            {"name": "Classic Iron Chests", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/classic-iron-chests", "type": "both"},
            {"name": "Why Not Day to Day", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/why-not-day-to-day", "type": "both"},
            {"name": "CAVE DWELLER Official", "source": "zxko", "slug": "cave-dweller-official", "type": "both"},
            {"name": "Rotator Block", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/rotator-block-addon-1", "type": "both"},
            {"name": "Locked Chests TR", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/locked-chests-tr", "type": "both"},
            {"name": "Item Physics & More", "source": "zxko", "slug": "item-physics-more", "type": "both"},
            {"name": "DYNAMIC LIGHT", "source": "zxko", "slug": "dynamic-light", "type": "both"},
            {"name": "Rise and Survive", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/rise-and-survive", "type": "both"},
            {"name": "Connected Glass", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/connected-glass-addon", "type": "both"},
            {"name": "NatureCraft Overhaul", "source": "curseforge",
             "project_id": "1445390", "file_id": "7785706", "type": "both"},
            {"name": "Smooth Craft", "source": "zxko", "slug": "smooth-craft", "type": "both"},
        ]
    },
    # ─── МОДУЛЬ №2: ЖИТТЄЗАБЕЗПЕЧЕННЯ ТА ЕКОНОМІКА ───
    "02_Economy": {
        "addons": [
            {"name": "Overhauled Villages", "source": "zxko", "slug": "overhauled-villages-1.0", "type": "both"},
            {"name": "Overhauled Farming & Food", "source": "zxko", "slug": "overhauled-farming-food", "type": "both"},
        ]
    },
    # ─── МОДУЛЬ №3: ГЕНЕРАЦІЯ СВІТУ ───
    "03_WorldGen": {
        "addons": [
            {"name": "Basic Structure Generation", "source": "zxko", "slug": "basic-structure-generation", "type": "both"},
            {"name": "Rotten Lands", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/rotten-lands-zombie-apocalypse", "type": "both"},
            {"name": "More Events Remastered", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/more-events-remastered", "type": "both"},
            {"name": "Structures Plus", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/structures-plus", "type": "both"},
            {"name": "Medieval Structures", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/medieval-structures", "type": "both"},
        ]
    },
    # ─── МОДУЛЬ №4: ЗАРОСЛІ МІСТА ───
    "04_Cities": {
        "addons": [
            {"name": "Ranzie's Overgrown Cities", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/ranzies-overgrown-cities", "type": "both"},
        ]
    },
    # ─── МОДУЛЬ №5: ПРОМИСЛОВІСТЬ ТА ТРАНСПОРТ ───
    "05_Industry": {
        "addons": [
            {"name": "Factory", "source": "zxko", "slug": "factory", "type": "both"},
            {"name": "Minecarts Add-on", "source": "zxko", "slug": "minecarts-add--on", "type": "both"},
        ]
    },
    # ─── МОДУЛЬ №6: АТМОСФЕРА ───
    "06_Atmosphere": {
        "addons": [
            {"name": "Immersive Ambient Sounds", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/immersive-ambient-sounds", "type": "both"},
            {"name": "Seasons Addon", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/seasons-addon-for-bedrock-edition", "type": "both"},
        ]
    },
    # ─── МОДУЛЬ №7: МЕДИЦИНА ───
    "07_Medical": {
        "addons": [
            {"name": "DyingDayZ Reborn", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/dyingdayz-reborn", "type": "both"},
        ]
    },
    # ─── МОДУЛЬ №8: ВІЗУАЛИ ───
    "08_Visuals": {
        "addons": []  # Resource-only packs assembled separately
    },
    # ─── МОДУЛЬ №9: НЕЗАЛЕЖНІ ───
    "09_Independent": {
        "addons": [
            {"name": "Water & Temperature System", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/water-temperature-system", "type": "both"},
            {"name": "East Asia Conflict", "source": "curseforge",
             "url": "https://www.curseforge.com/minecraft-bedrock/addons/east-asia-conflict", "type": "both"},
        ]
    },
}


# ═══════════════════════════════════════════════════════
#  Zxko API
# ═══════════════════════════════════════════════════════

def zxko_get_info(slug):
    """Отримати інформацію про аддон з Zxko API"""
    api_url = f"https://zxko.org/api/mods/by-slug/{slug}"
    try:
        resp = requests.get(api_url, headers={"User-Agent": UA}, timeout=20)
        if resp.status_code != 200:
            print(f"  ❌ Zxko API помилка: {resp.status_code}")
            return None
        data = resp.json()
        mod = data.get("mod", {})
        if not mod:
            print(f"  ❌ Аддон не знайдено: {slug}")
            return None
        return {
            "name": mod.get("name", slug),
            "file_url": mod.get("mod_file_url"),
            "file_name": mod.get("mod_file_name", f"{slug}.mcaddon"),
            "file_size": int(mod.get("mod_file_size", 0)),
        }
    except Exception as e:
        print(f"  ❌ Помилка Zxko API: {e}")
        return None


def zxko_download(slug, output_path):
    """Завантажити файл з Zxko CDN"""
    info = zxko_get_info(slug)
    if not info or not info["file_url"]:
        return None
    
    file_name = info["file_name"].replace("§d", "").replace("§r", "").strip()
    file_url = info["file_url"]
    
    print(f"  📥 {info['name']} ({info['file_size']/1024/1024:.1f} MB)")
    
    try:
        resp = requests.get(file_url, headers={
            "User-Agent": UA,
            "Referer": "https://zxko.org/"
        }, timeout=120)
        
        if resp.status_code != 200:
            print(f"  ❌ Помилка завантаження: HTTP {resp.status_code}")
            return None
        
        if len(resp.content) < 1000:
            print(f"  ❌ Файл занадто малий")
            return None
        
        with open(output_path, "wb") as f:
            f.write(resp.content)
        
        print(f"  ✅ Завантажено: {file_name}")
        return output_path
    except Exception as e:
        print(f"  ❌ Помилка: {e}")
        return None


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
        }, allow_redirects=True, timeout=60)
        
        if resp.status_code != 200:
            print(f"  ❌ CurseForge помилка: HTTP {resp.status_code}")
            return None
        
        if len(resp.content) < 1000:
            print(f"  ❌ Файл занадто малий")
            return None
        
        with open(output_path, "wb") as f:
            f.write(resp.content)
        
        print(f"  ✅ Завантажено з CurseForge ({len(resp.content)/1024/1024:.1f} MB)")
        return output_path
    except Exception as e:
        print(f"  ❌ Помилка CurseForge: {e}")
        return None


def curseforge_get_project_id(url):
    """Отримати project_id з URL CurseForge"""
    # Спроба знайти на сторінці
    try:
        resp = requests.get(url, headers={"User-Agent": UA}, timeout=20)
        match = re.search(r'Project\s+ID\s+(\d+)', resp.text)
        if match:
            return match.group(1)
        
        # Спроба знайти в JSON даних
        match = re.search(r'"id":\s*(\d+)', resp.text)
        if match:
            return match.group(1)
    except:
        pass
    return None


def curseforge_get_latest_file(url):
    """Отримати project_id та file_id найновішої версії"""
    try:
        resp = requests.get(url, headers={"User-Agent": UA}, timeout=20)
        
        # Project ID
        pid_match = re.search(r'Project\s+ID\s+(\d+)', resp.text)
        if not pid_match:
            pid_match = re.search(r'"id":\s*(\d+)', resp.text)
        
        if not pid_match:
            return None, None
        
        project_id = pid_match.group(1)
        
        # File ID з download лінків
        file_match = re.search(r'/download/(\d+)', resp.text)
        if file_match:
            return project_id, file_match.group(1)
        
        return project_id, None
    except:
        return None, None


# ═══════════════════════════════════════════════════════
#  MediaFire
# ═══════════════════════════════════════════════════════

def mediafire_download(page_url, output_path):
    """Завантажити файл з MediaFire"""
    try:
        resp = requests.get(page_url, headers={"User-Agent": UA}, timeout=20)
        html = resp.text
        
        # Шукаємо пряме CDN посилання
        pattern = r'(https://download\d+\.mediafire\.com/[^"\'<>\s]+)'
        matches = re.findall(pattern, html)
        
        if not matches:
            # Альтернативний патерн
            pattern2 = r'href="(https://[^"]+download[^"]+)"'
            matches = re.findall(pattern2, html)
        
        if matches:
            direct_url = matches[0]
            resp2 = requests.get(direct_url, headers={"User-Agent": UA}, timeout=120)
            
            if resp2.status_code == 200 and len(resp2.content) > 1000:
                with open(output_path, "wb") as f:
                    f.write(resp2.content)
                print(f"  ✅ Завантажено з MediaFire ({len(resp2.content)/1024/1024:.1f} MB)")
                return output_path
        
        print(f"  ❌ Не вдалося знайти пряме посилання MediaFire")
        return None
    except Exception as e:
        print(f"  ❌ Помилка MediaFire: {e}")
        return None


# ═══════════════════════════════════════════════════════
#  ЗАВАНТАЖЕННЯ level.dat
# ═══════════════════════════════════════════════════════

def download_level_dat():
    """Завантажити level.dat з MediaFire шаблону"""
    mediafire_url = "https://www.mediafire.com/file/6sd4gkdabtqjzsc/55.mctemplate/file"
    template_path = DOWNLOADS_DIR / "55.mctemplate"
    level_dat_path = BUILD_DIR / "level.dat"
    
    if level_dat_path.exists():
        print("  ✅ level.dat вже існує")
        return True
    
    print("  📥 Завантаження шаблону з MediaFire...")
    
    if not template_path.exists():
        result = mediafire_download(mediafire_url, template_path)
        if not result:
            print("  ⚠️ Не вдалося завантажити шаблон. level.dat буде створено з нуля.")
            create_default_level_dat(level_dat_path)
            return True
    
    # Розпакувати .mctemplate (це ZIP)
    try:
        with zipfile.ZipFile(template_path, "r") as z:
            # Знайти level.dat в архіві
            for name in z.namelist():
                if name.endswith("level.dat"):
                    with z.open(name) as src, open(level_dat_path, "wb") as dst:
                        dst.write(src.read())
                    print("  ✅ level.dat витягнуто з шаблону")
                    return True
    except zipfile.BadZipFile:
        pass
    
    # Якщо це не ZIP — може це вже level.dat
    if template_path.exists() and template_path.stat().st_size > 100:
        shutil.copy2(template_path, level_dat_path)
        print("  ✅ level.dat скопійовано")
        return True
    
    print("  ⚠️ Створення стандартного level.dat")
    create_default_level_dat(level_dat_path)
    return True


def create_default_level_dat(path):
    """Створити мінімальний level.dat файл"""
    # level.dat — це NBT файл. Створюємо мінімальний бінарний файл
    # Для роботи потрібен справжній level.dat з гри
    # Тому створюємо порожній файл-заглушку
    with open(path, "wb") as f:
        # Мінімальний NBT заголовок (gzip compressed)
        import gzip
        # NBT root compound with minimal data
        nbt_data = bytearray()
        # TAG_Compound (0x0a)
        nbt_data.append(0x0a)
        # Root name (empty string)
        nbt_data.extend(b'\x00\x00')
        
        # We need proper NBT data for level.dat to work
        # This is a placeholder - real level.dat should come from MediaFire template
        with gzip.open(path, "wb") as gz:
            gz.write(nbt_data)
    
    print(f"  ⚠️ Створено заглушку level.dat ({path.stat().st_size} bytes)")
    print("  💡 РЕКОМЕНДАЦІЯ: Замініть level.dat на справжній файл з гри!")


# ═══════════════════════════════════════════════════════
#  РОЗПАКУВАННЯ .MCADDON
# ═══════════════════════════════════════════════════════

def extract_mcaddon(mcaddon_path, bp_dest, rp_dest):
    """Розпакувати .mcaddon файл у BP та RP папки"""
    try:
        with zipfile.ZipFile(mcaddon_path, "r") as z:
            names = z.namelist()
            
            # Визначити структуру
            has_bp = any(("BP/" in n or "behavior" in n.lower()) and "manifest.json" in n for n in names)
            has_rp = any(("RP/" in n or "resource" in n.lower()) and "manifest.json" in n for n in names)
            
            # Якщо це окремий .mcpack (тільки BP або тільки RP)
            if not has_bp and not has_rp:
                # Спробувати знайти manifest.json в корені
                root_manifests = [n for n in names if n == "manifest.json" or n.endswith("/manifest.json")]
                if root_manifests:
                    # Це може бути окремий пак
                    for name in names:
                        if name.startswith("__MACOSX") or name.startswith("."):
                            continue
                        # Визначити тип за змістом manifest.json
                        if "manifest.json" in name:
                            try:
                                manifest_data = json.loads(z.read(name))
                                mod_type = manifest_data.get("modules", [{}])[0].get("type", "")
                                if mod_type in ("data", "script"):
                                    has_bp = True
                                elif mod_type == "resources":
                                    has_rp = True
                            except:
                                pass
            
            extracted = []
            
            for name in names:
                if name.startswith("__MACOSX") or name.startswith("."):
                    continue
                
                # Визначити, чи це BP чи RP
                is_bp = ("BP/" in name or "behavior" in name.lower())
                is_rp = ("RP/" in name or "resource" in name.lower())
                
                if is_bp:
                    # Витягти з підпапки BP/
                    rel_path = name.split("BP/", 1)[-1] if "BP/" in name else name
                    if not rel_path:
                        continue
                    dest = bp_dest / rel_path
                elif is_rp:
                    rel_path = name.split("RP/", 1)[-1] if "RP/" in name else name
                    if not rel_path:
                        continue
                    dest = rp_dest / rel_path
                else:
                    # Кореневі файли — визначити за типом
                    if "manifest.json" in name:
                        try:
                            manifest_data = json.loads(z.read(name))
                            mod_type = manifest_data.get("modules", [{}])[0].get("type", "")
                            if mod_type in ("data", "script"):
                                dest = bp_dest / name
                            elif mod_type == "resources":
                                dest = rp_dest / name
                            else:
                                continue
                        except:
                            continue
                    else:
                        continue
                
                # Створити директорію та записати файл
                if not name.endswith("/"):
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    with z.open(name) as src, open(dest, "wb") as dst:
                        dst.write(src.read())
                    extracted.append(str(dest.relative_to(BUILD_DIR)))
            
            return extracted
    except zipfile.BadZipFile:
        print(f"  ❌ Некоректний ZIP: {mcaddon_path}")
        return []
    except Exception as e:
        print(f"  ❌ Помилка розпакування: {e}")
        return []


# ═══════════════════════════════════════════════════════
#  МОДИФІКАЦІЯ MANIFEST.JSON
# ═══════════════════════════════════════════════════════

def modify_manifest(manifest_path):
    """Модифікувати manifest.json згідно інструкції"""
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
        
        # Додати суфікс до назви
        header = manifest.get("header", {})
        name = header.get("name", "")
        if "| Перекладено @CubeCraftStudio" not in name:
            header["name"] = f"{name} | Перекладено @CubeCraftStudio"
        
        # Встановити min_engine_version
        header["min_engine_version"] = [1, 21, 113]
        
        # Видалити dependencies між BP та RP
        if "dependencies" in manifest:
            # Залишити тільки script dependencies
            new_deps = []
            for dep in manifest["dependencies"]:
                if "module_name" in dep and dep["module_name"].startswith("@minecraft/"):
                    new_deps.append(dep)
            if new_deps:
                manifest["dependencies"] = new_deps
            else:
                del manifest["dependencies"]
        
        # Видалити інформацію про авторів
        for field in ["authors", "contact", "website"]:
            if field in header:
                del header[field]
        
        manifest["header"] = header
        
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        
        return True
    except Exception as e:
        print(f"  ⚠️ Помилка модифікації manifest: {e}")
        return False


# ═══════════════════════════════════════════════════════
#  ЛОКАЛІЗАЦІЯ
# ═══════════════════════════════════════════════════════

def add_localization(pack_dir):
    """Додати українську локалізацію до паку"""
    texts_dir = pack_dir / "texts"
    texts_dir.mkdir(exist_ok=True)
    
    # languages.json
    langs_path = texts_dir / "languages.json"
    if langs_path.exists():
        try:
            with open(langs_path, "r") as f:
                langs = json.load(f)
            if "uk_UA" not in langs:
                langs.append("uk_UA")
                with open(langs_path, "w") as f:
                    json.dump(langs, f)
        except:
            pass
    else:
        with open(langs_path, "w") as f:
            json.dump(["en_US", "uk_UA"], f)
    
    # uk_UA.lang
    ua_path = texts_dir / "uk_UA.lang"
    if not ua_path.exists():
        # Створити базовий файл локалізації
        with open(ua_path, "w", encoding="utf-8") as f:
            f.write(f"## Ukrainian localization | Перекладено @CubeCraftStudio\n")


# ═══════════════════════════════════════════════════════
#  СТВОРЕННЯ world_icon.jpeg
# ═══════════════════════════════════════════════════════

def create_world_icon():
    """Створити world_icon.jpeg (716x716)"""
    icon_path = BUILD_DIR / "world_icon.jpeg"
    if icon_path.exists():
        return
    
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Створити похмуру іконку
        img = Image.new("RGB", (716, 716), color=(20, 15, 15))
        draw = ImageDraw.Draw(img)
        
        # Градієнтний фон
        for y in range(716):
            r = int(20 + 15 * (y / 716))
            g = int(15 + 5 * (y / 716))
            b = int(15 + 10 * (y / 716))
            draw.line([(0, y), (716, y)], fill=(r, g, b))
        
        # Текст
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
            font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
        except:
            font = ImageFont.load_default()
            font_small = font
        
        # Назва
        draw.text((358, 300), "Z-Virus", fill=(200, 50, 50), font=font, anchor="mm")
        draw.text((358, 360), "Dead Silence", fill=(180, 180, 180), font=font_small, anchor="mm")
        draw.text((358, 400), "v1.0.0", fill=(100, 100, 100), font=font_small, anchor="mm")
        
        img.save(icon_path, "JPEG", quality=90)
        print("  ✅ world_icon.jpeg створено")
    except ImportError:
        # Без PIL — створити мінімальний JPEG
        # Мінімальний JPEG 1x1 піксель (чорний)
        minimal_jpeg = bytes([
            0xFF, 0xD8, 0xFF, 0xE0, 0x00, 0x10, 0x4A, 0x46, 0x49, 0x46, 0x00, 0x01,
            0x01, 0x00, 0x00, 0x01, 0x00, 0x01, 0x00, 0x00, 0xFF, 0xDB, 0x00, 0x43,
            0x00, 0x08, 0x06, 0x06, 0x07, 0x06, 0x05, 0x08, 0x07, 0x07, 0x07, 0x09,
            0x09, 0x08, 0x0A, 0x0C, 0x14, 0x0D, 0x0C, 0x0B, 0x0B, 0x0C, 0x19, 0x12,
            0x13, 0x0F, 0x14, 0x1D, 0x1A, 0x1F, 0x1E, 0x1D, 0x1A, 0x1C, 0x1C, 0x20,
            0x24, 0x2E, 0x27, 0x20, 0x22, 0x2C, 0x23, 0x1C, 0x1C, 0x28, 0x37, 0x29,
            0x2C, 0x30, 0x31, 0x34, 0x34, 0x34, 0x1F, 0x27, 0x39, 0x3D, 0x38, 0x32,
            0x3C, 0x2E, 0x33, 0x34, 0x32, 0xFF, 0xC0, 0x00, 0x0B, 0x08, 0x00, 0x01,
            0x00, 0x01, 0x01, 0x01, 0x11, 0x00, 0xFF, 0xC4, 0x00, 0x1F, 0x00, 0x00,
            0x01, 0x05, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x00, 0x00, 0x00, 0x00,
            0x00, 0x00, 0x00, 0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08,
            0x09, 0x0A, 0x0B, 0xFF, 0xC4, 0x00, 0xB5, 0x10, 0x00, 0x02, 0x01, 0x03,
            0x03, 0x02, 0x04, 0x03, 0x05, 0x05, 0x04, 0x04, 0x00, 0x00, 0x01, 0x7D,
            0x01, 0x02, 0x03, 0x00, 0x04, 0x11, 0x05, 0x12, 0x21, 0x31, 0x41, 0x06,
            0x13, 0x51, 0x61, 0x07, 0x22, 0x71, 0x14, 0x32, 0x81, 0x91, 0xA1, 0x08,
            0x23, 0x42, 0xB1, 0xC1, 0x15, 0x52, 0xD1, 0xF0, 0x24, 0x33, 0x62, 0x72,
            0x82, 0x09, 0x0A, 0x16, 0x17, 0x18, 0x19, 0x1A, 0x25, 0x26, 0x27, 0x28,
            0x29, 0x2A, 0x34, 0x35, 0x36, 0x37, 0x38, 0x39, 0x3A, 0x43, 0x44, 0x45,
            0x46, 0x47, 0x48, 0x49, 0x4A, 0x53, 0x54, 0x55, 0x56, 0x57, 0x58, 0x59,
            0x5A, 0x63, 0x64, 0x65, 0x66, 0x67, 0x68, 0x69, 0x6A, 0x73, 0x74, 0x75,
            0x76, 0x77, 0x78, 0x79, 0x7A, 0x83, 0x84, 0x85, 0x86, 0x87, 0x88, 0x89,
            0x8A, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97, 0x98, 0x99, 0x9A, 0xA2, 0xA3,
            0xA4, 0xA5, 0xA6, 0xA7, 0xA8, 0xA9, 0xAA, 0xB2, 0xB3, 0xB4, 0xB5, 0xB6,
            0xB7, 0xB8, 0xB9, 0xBA, 0xC2, 0xC3, 0xC4, 0xC5, 0xC6, 0xC7, 0xC8, 0xC9,
            0xCA, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7, 0xD8, 0xD9, 0xDA, 0xE1, 0xE2,
            0xE3, 0xE4, 0xE5, 0xE6, 0xE7, 0xE8, 0xE9, 0xEA, 0xF1, 0xF2, 0xF3, 0xF4,
            0xF5, 0xF6, 0xF7, 0xF8, 0xF9, 0xFA, 0xFF, 0xDA, 0x00, 0x08, 0x01, 0x01,
            0x00, 0x00, 0x3F, 0x00, 0x7B, 0x94, 0x11, 0x00, 0x00, 0x00, 0x00, 0x00,
            0xFF, 0xD9
        ])
        with open(icon_path, "wb") as f:
            f.write(minimal_jpeg)
        print("  ⚠️ Створено мінімальний world_icon.jpeg (замініть на 716x716)")


# ═══════════════════════════════════════════════════════
#  СТВОРЕННЯ СКРИПТІВ
# ═══════════════════════════════════════════════════════

def create_integration_scripts():
    """Створити скрипти інтеграції для Core BP"""
    scripts_dir = BUILD_DIR / "behavior_packs" / "01_Core_BP" / "scripts"
    scripts_dir.mkdir(exist_ok=True)
    
    # main.js — головний скрипт
    main_js = '''// Z-Virus: Dead Silence — Integration Scripts
// | Перекладено @CubeCraftStudio
// Скрипти інтеграції для Core модуля

import { world, system, ItemStack } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";

// ═══════════════════════════════════════════════════════
//  Dynamic Light — Автоматичний torch в руці
// ═══════════════════════════════════════════════════════
system.runInterval(() => {
    for (const player of world.getAllPlayers()) {
        const inventory = player.getComponent("minecraft:inventory");
        if (!inventory) continue;
        
        const container = inventory.container;
        if (!container) continue;
        
        let hasTorch = false;
        
        // Перевірити наявність смолоскипа в інвентарі
        for (let i = 0; i < container.size; i++) {
            const item = container.getItem(i);
            if (item && item.typeId === "minecraft:torch") {
                hasTorch = true;
                break;
            }
        }
        
        // Якщо є смолоскип — дати кастомний ефект світла
        if (hasTorch) {
            player.addEffect("minecraft:night_vision", 40, { amplifier: 0, showParticles: false });
        }
    }
}, 20); // Кожну секунду

// ═══════════════════════════════════════════════════════
//  Connected Glass — Авто-заміна скла
// ═══════════════════════════════════════════════════════
world.beforeEvents.playerInteractWithBlock.subscribe((event) => {
    const player = event.player;
    const itemStack = event.itemStack;
    
    if (!itemStack) return;
    
    // Якщо гравець ставить звичайне скло — замінити на connected glass
    if (itemStack.typeId === "minecraft:glass") {
        system.run(() => {
            try {
                const block = event.block;
                const dimension = player.dimension;
                
                // Видалити звичайне скло
                dimension.runCommand(`setblock ${block.x} ${block.y} ${block.z} cc:connected_glass`);
                
                // Зменшити кількість предметів в руці
                const inventory = player.getComponent("minecraft:inventory");
                if (inventory && inventory.container) {
                    const handItem = inventory.container.getItem(player.selectedSlotIndex);
                    if (handItem && handItem.amount > 1) {
                        handItem.amount -= 1;
                        inventory.container.setItem(player.selectedSlotIndex, handItem);
                    } else {
                        inventory.container.setItem(player.selectedSlotIndex, undefined);
                    }
                }
            } catch (e) {
                // Ігноруємо помилки сумісності
            }
        });
    }
});

// ═══════════════════════════════════════════════════════
//  Ласкаво просимо повідомлення
// ═══════════════════════════════════════════════════════
world.afterEvents.playerSpawn.subscribe((event) => {
    const player = event.player;
    
    if (event.initialSpawn) {
        system.runTimeout(() => {
            player.sendMessage("§c§l╔══════════════════════════════════════╗");
            player.sendMessage("§c§l║   Z-Virus: Dead Silence v1.0.0      ║");
            player.sendMessage("§c§l║   Zombie Apocalypse & Survival       ║");
            player.sendMessage("§c§l║   | Перекладено @CubeCraftStudio     ║");
            player.sendMessage("§c§l╚══════════════════════════════════════╝");
            player.sendMessage("§7Ласкаво просимо до зомбі-апокаліпсису!");
            player.sendMessage("§7Виживи. Досліджуй. Перемагай.");
        }, 40); // 2 секунди після спавну
    }
});

// ═══════════════════════════════════════════════════════
//  Scythe — Збір кастомних культур
// ═══════════════════════════════════════════════════════
world.beforeEvents.playerBreakBlock.subscribe((event) => {
    const player = event.player;
    const itemStack = event.itemStack;
    const block = event.block;
    
    if (!itemStack) return;
    
    // Якщо використовується коса (scythe)
    if (itemStack.typeId.includes("scythe") || itemStack.typeId.includes("sickle")) {
        const blockId = block.typeId;
        
        // Теги культур для збору
        const cropBlocks = [
            "minecraft:wheat",
            "minecraft:carrots",
            "minecraft:potatoes",
            "minecraft:beetroot",
            "minecraft:nether_wart",
            "minecraft:melon_block",
            "minecraft:pumpkin",
            "minecraft:sweet_berry_bush",
            "minecraft:cocoa",
        ];
        
        // Кастомні культури з Overhauled Farming
        const customCrops = [
            "of:cotton",
            "of:corn",
            "of:tomato",
            "of:lettuce",
            "of:onion",
            "of:rice",
            "of:strawberry",
        ];
        
        if (cropBlocks.includes(blockId) || customCrops.includes(blockId)) {
            system.run(() => {
                // Збір в радіусі 3x3
                const pos = block.location;
                for (let dx = -1; dx <= 1; dx++) {
                    for (let dz = -1; dz <= 1; dz++) {
                        try {
                            const nearbyBlock = player.dimension.getBlock({
                                x: pos.x + dx,
                                y: pos.y,
                                z: pos.z + dz
                            });
                            if (nearbyBlock && (cropBlocks.includes(nearbyBlock.typeId) || customCrops.includes(nearbyBlock.typeId))) {
                                nearbyBlock.dimension.runCommand(
                                    `setblock ${nearbyBlock.x} ${nearbyBlock.y} ${nearbyBlock.z} air destroy`
                                );
                            }
                        } catch (e) {}
                    }
                }
            });
        }
    }
});

console.log("[Z-Virus] Core integration scripts loaded successfully!");
'''
    
    with open(scripts_dir / "main.js", "w", encoding="utf-8") as f:
        f.write(main_js)
    
    print("  ✅ Скрипти інтеграції створено")


# ═══════════════════════════════════════════════════════
#  СТВОРЕННЯ pack_icon.png
# ═══════════════════════════════════════════════════════

def create_pack_icons():
    """Створити pack_icon.png для кожного модуля"""
    modules = [
        "01_Core", "02_Economy", "03_WorldGen", "04_Cities",
        "05_Industry", "06_Atmosphere", "07_Medical", "08_Visuals", "09_Independent"
    ]
    
    for i, mod_id in enumerate(modules, 1):
        for pack_type in ["BP", "RP"]:
            icon_path = BUILD_DIR / f"{'behavior' if pack_type == 'BP' else 'resource'}_packs" / f"{mod_id}_{pack_type}" / "pack_icon.png"
            if icon_path.exists():
                continue
            
            # Мінімальний PNG 64x64
            create_minimal_png(icon_path, i)
    
    print("  ✅ Іконки модулів створено")


def create_minimal_png(path, module_num):
    """Створити мінімальний PNG файл"""
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        colors = {
            1: (200, 50, 50),    # Core — червоний
            2: (50, 150, 50),    # Economy — зелений
            3: (50, 100, 200),   # WorldGen — синій
            4: (150, 100, 50),   # Cities — коричневий
            5: (100, 100, 100),  # Industry — сірий
            6: (50, 150, 150),   # Atmosphere — бірюзовий
            7: (200, 50, 200),   # Medical — фіолетовий
            8: (200, 200, 50),   # Visuals — жовтий
            9: (150, 50, 100),   # Independent — бордовий
        }
        
        color = colors.get(module_num, (100, 100, 100))
        img = Image.new("RGBA", (64, 64), color)
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
        except:
            font = ImageFont.load_default()
        
        draw.text((32, 32), str(module_num), fill=(255, 255, 255), font=font, anchor="mm")
        img.save(path, "PNG")
    except ImportError:
        # Мінімальний PNG без PIL
        import struct
        import zlib
        
        width, height = 64, 64
        
        def create_chunk(chunk_type, data):
            chunk = chunk_type + data
            return struct.pack(">I", len(data)) + chunk + struct.pack(">I", zlib.crc32(chunk) & 0xFFFFFFFF)
        
        signature = b"\\x89PNG\\r\\n\\x1a\\n"
        ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
        ihdr = create_chunk(b"IHDR", ihdr_data)
        
        raw_data = b""
        for y in range(height):
            raw_data += b"\\x00"  # filter byte
            for x in range(width):
                raw_data += bytes([200, 50, 50])  # RGB
        
        compressed = zlib.compress(raw_data)
        idat = create_chunk(b"IDAT", compressed)
        iend = create_chunk(b"IEND", b"")
        
        with open(path, "wb") as f:
            f.write(signature + ihdr + idat + iend)


# ═══════════════════════════════════════════════════════
#  ГОЛОВНА ФУНКЦІЯ ЗБІРКИ
# ═══════════════════════════════════════════════════════

def main():
    print("=" * 60)
    print("  Z-Virus: Dead Silence — Addon Pack Builder")
    print("  | Перекладено @CubeCraftStudio")
    print("=" * 60)
    
    # Створити директорії
    DOWNLOADS_DIR.mkdir(exist_ok=True)
    BUILD_DIR.mkdir(exist_ok=True)
    
    # Крок 1: Завантаження level.dat
    print("\n📦 Крок 1: Завантаження level.dat...")
    download_level_dat()
    
    # Крок 2: Створення метаданих
    print("\n📦 Крок 2: Створення метаданих...")
    create_world_icon()
    create_pack_icons()
    create_integration_scripts()
    
    # Крок 3: Завантаження та розпакування аддонів
    print("\n📦 Крок 3: Завантаження та розпакування аддонів...")
    
    total_downloaded = 0
    total_failed = 0
    
    for module_id, module_data in ADDON_CATALOG.items():
        print(f"\n{'─' * 50}")
        print(f"  Модуль: {module_id}")
        print(f"{'─' * 50}")
        
        bp_dest = BUILD_DIR / "behavior_packs" / f"{module_id}_BP"
        rp_dest = BUILD_DIR / "resource_packs" / f"{module_id}_RP"
        
        for addon in module_data["addons"]:
            name = addon["name"]
            source = addon["source"]
            
            print(f"\n  🔧 {name} (джерело: {source})")
            
            # Шлях для завантаження
            safe_name = re.sub(r'[^\w\s-]', '', name).strip().replace(' ', '_')
            dl_path = DOWNLOADS_DIR / f"{safe_name}.mcaddon"
            
            # Завантаження
            downloaded = False
            
            if dl_path.exists():
                print(f"  ℹ️ Вже завантажено")
                downloaded = True
            elif source == "zxko":
                slug = addon.get("slug")
                if slug:
                    result = zxko_download(slug, dl_path)
                    downloaded = result is not None
            elif source == "curseforge":
                project_id = addon.get("project_id")
                file_id = addon.get("file_id")
                
                if project_id and file_id:
                    print(f"  📥 Завантаження з CurseForge (PID: {project_id}, FID: {file_id})...")
                    result = curseforge_download(project_id, file_id, dl_path)
                    downloaded = result is not None
                elif addon.get("url"):
                    print(f"  🔍 Пошук на CurseForge: {addon['url']}")
                    pid, fid = curseforge_get_latest_file(addon["url"])
                    if pid and fid:
                        print(f"  ℹ️ Знайдено: PID={pid}, FID={fid}")
                        result = curseforge_download(pid, fid, dl_path)
                        downloaded = result is not None
                    else:
                        print(f"  ⚠️ Не вдалося знайти файл. Завантажте вручну.")
                        total_failed += 1
            
            if downloaded:
                total_downloaded += 1
                # Розпакувати
                print(f"  📂 Розпакування...")
                extracted = extract_mcaddon(dl_path, bp_dest, rp_dest)
                
                if extracted:
                    print(f"  ✅ Розпаковано {len(extracted)} файлів")
                    
                    # Модифікувати manifest.json
                    for path in extracted:
                        if "manifest.json" in path:
                            full_path = BUILD_DIR / path
                            modify_manifest(full_path)
                            add_localization(full_path.parent)
                else:
                    print(f"  ⚠️ Не вдалося розпакувати")
            else:
                total_failed += 1
    
    # Крок 4: Фінальні штрихи
    print(f"\n{'═' * 60}")
    print(f"  📊 Статистика:")
    print(f"     Завантажено: {total_downloaded}")
    print(f"     Помилки: {total_failed}")
    print(f"{'═' * 60}")
    
    if total_failed > 0:
        print(f"\n  ⚠️ Деякі аддони не вдалося завантажити автоматично.")
        print(f"  💡 Завантажте їх вручну та покладіть в папку downloads/")
    
    print(f"\n  📁 Збірка створена в: {BUILD_DIR}")
    print(f"  📁 Для .mctemplate переіменуйте папку на .mctemplate")
    print(f"\n  ✅ Готово!")
    
    return total_failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
