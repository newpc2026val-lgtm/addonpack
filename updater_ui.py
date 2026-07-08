#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║     🧟 Z-Virus: Dead Silence — Updater                          ║
║     Оновлення збірки аддонів для Minecraft Bedrock              ║
║     | Перекладено @CubeCraftStudio                                ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝

Цей скрипт завантажує останню версію збірки з GitHub
та встановлює її в папку world_templates Minecraft Bedrock.

При повторному натисканні "Оновити збірку" — стара версія
переміщується в папку "Застарілі Зборки" на робочому столі.

Використання:
    python updater_ui.py
    або двічі клікніть на файл
"""

import os
import sys
import json
import shutil
import zipfile
import tempfile
import subprocess
import threading
import time
from pathlib import Path
from datetime import datetime

# ═══════════════════════════════════════════════════════
#  КОНФІГУРАЦІЯ
# ═══════════════════════════════════════════════════════

# GitHub репозиторій
GITHUB_REPO = "newpc2026val-lgtm/addonpack"
GITHUB_BRANCH = "main"

# Шляхи на Windows
MC_WORLD_TEMPLATES = Path(os.environ.get("APPDATA", "")) / "Minecraft Bedrock" / "Users" / "9520371550036379127" / "games" / "com.mojang" / "world_templates"
LEGACY_DIR = Path(os.path.expanduser("~")) / "Desktop" / "Застарілі Зборки"

# Назва збірки
PACK_NAME = "Z-Virus_Dead_Silence"
PACK_DISPLAY_NAME = "Z-Virus: Dead Silence"

# ═══════════════════════════════════════════════════════
#  GUI — TKINTER
# ═══════════════════════════════════════════════════════

try:
    import tkinter as tk
    from tkinter import ttk, messagebox, font as tkfont
    HAS_TK = True
except ImportError:
    HAS_TK = False

# Кольори теми
COLORS = {
    "bg_dark": "#1a1a2e",
    "bg_medium": "#16213e",
    "bg_light": "#0f3460",
    "accent": "#e94560",
    "accent_hover": "#ff6b6b",
    "text": "#ffffff",
    "text_dim": "#a0a0b0",
    "success": "#00c853",
    "warning": "#ffd600",
    "error": "#ff1744",
    "progress_bg": "#2a2a4a",
    "progress_fill": "#e94560",
}

# ═══════════════════════════════════════════════════════
#  ЛОГІКА ЗАВАНТАЖЕННЯ
# ═══════════════════════════════════════════════════════

def get_installed_version():
    """Отримати версію встановленої збірки"""
    pack_path = MC_WORLD_TEMPLATES / PACK_NAME
    if not pack_path.exists():
        return None
    
    version_file = pack_path / "version.json"
    if version_file.exists():
        try:
            with open(version_file, "r") as f:
                data = json.load(f)
            return data.get("version", "unknown")
        except:
            pass
    
    return "installed"


def get_latest_version():
    """Отримати номер останньої версії з GitHub"""
    try:
        import urllib.request
        url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
        req = urllib.request.Request(url, headers={"User-Agent": "Z-Virus-Updater"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
        return data.get("tag_name", "v1.0.0"), data.get("zipball_url")
    except:
        # Fallback: використовуємо main branch
        return "latest", f"https://github.com/{GITHUB_REPO}/archive/refs/heads/{GITHUB_BRANCH}.zip"


def download_from_github(url, dest_path, progress_callback=None):
    """Завантажити файл з GitHub"""
    try:
        import urllib.request
        
        if progress_callback:
            progress_callback(0, "Завантаження...")
        
        req = urllib.request.Request(url, headers={"User-Agent": "Z-Virus-Updater"})
        
        with urllib.request.urlopen(req, timeout=120) as resp:
            total_size = resp.headers.get("Content-Length")
            total_size = int(total_size) if total_size else None
            
            downloaded = 0
            block_size = 8192
            
            with open(dest_path, "wb") as f:
                while True:
                    chunk = resp.read(block_size)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)
                    
                    if progress_callback and total_size:
                        progress = downloaded / total_size
                        mb_downloaded = downloaded / 1024 / 1024
                        mb_total = total_size / 1024 / 1024
                        progress_callback(progress, f"Завантажено: {mb_downloaded:.1f} / {mb_total:.1f} MB")
                    elif progress_callback:
                        progress_callback(-1, f"Завантажено: {downloaded / 1024 / 1024:.1f} MB")
        
        if progress_callback:
            progress_callback(1.0, "Завантаження завершено!")
        
        return True
    except Exception as e:
        if progress_callback:
            progress_callback(0, f"Помилка: {e}")
        return False


def extract_build(zip_path, dest_path, progress_callback=None):
    """Розпакувати збірку з ZIP"""
    try:
        if progress_callback:
            progress_callback(0, "Розпакування...")
        
        with zipfile.ZipFile(zip_path, "r") as z:
            members = z.namelist()
            total = len(members)
            
            # Знайти кореневу папку в архіві
            root_dir = members[0].split("/")[0] + "/" if "/" in members[0] else ""
            
            for i, member in enumerate(members):
                if member.endswith("/"):
                    continue
                
                # Видалити кореневу папку з шляху
                if root_dir and member.startswith(root_dir):
                    rel_path = member[len(root_dir):]
                else:
                    rel_path = member
                
                if not rel_path:
                    continue
                
                target = dest_path / rel_path
                target.parent.mkdir(parents=True, exist_ok=True)
                
                with z.open(member) as src, open(target, "wb") as dst:
                    dst.write(src.read())
                
                if progress_callback and total > 0:
                    progress = (i + 1) / total
                    progress_callback(progress, f"Розпакування: {i + 1}/{total}")
        
        if progress_callback:
            progress_callback(1.0, "Розпакування завершено!")
        
        return True
    except Exception as e:
        if progress_callback:
            progress_callback(0, f"Помилка розпакування: {e}")
        return False


def move_to_legacy(version):
    """Перемістити поточну збірку в папку застарілих"""
    pack_path = MC_WORLD_TEMPLATES / PACK_NAME
    if not pack_path.exists():
        return True
    
    try:
        LEGACY_DIR.mkdir(parents=True, exist_ok=True)
        
        # Визначити номер версії
        existing = list(LEGACY_DIR.glob(f"{PACK_NAME}_v*"))
        version_num = len(existing) + 1
        
        legacy_name = f"{PACK_NAME}_v{version_num}"
        legacy_path = LEGACY_DIR / legacy_name
        
        shutil.move(str(pack_path), str(legacy_path))
        
        # Додати інформацію про версію
        version_info = {
            "version": f"v{version_num}",
            "moved_at": datetime.now().isoformat(),
            "original_version": version,
        }
        with open(legacy_path / "version_info.json", "w") as f:
            json.dump(version_info, f, indent=2)
        
        return True
    except Exception as e:
        print(f"Помилка переміщення: {e}")
        return False


def update_version_file(dest_path, version):
    """Записати файл версії"""
    version_data = {
        "version": version,
        "updated_at": datetime.now().isoformat(),
        "pack_name": PACK_DISPLAY_NAME,
        "author": "@CubeCraftStudio",
    }
    with open(dest_path / "version.json", "w", encoding="utf-8") as f:
        json.dump(version_data, f, indent=2, ensure_ascii=False)


# ═══════════════════════════════════════════════════════
#  GUI ДОДАТОК
# ═══════════════════════════════════════════════════════

class ZVirusUpdater:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Z-Virus: Dead Silence — Updater")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        self.root.configure(bg=COLORS["bg_dark"])
        
        # Центрування вікна
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.root.winfo_screenheight() // 2) - (500 // 2)
        self.root.geometry(f"600x500+{x}+{y}")
        
        self.is_updating = False
        self.setup_ui()
        self.check_status()
    
    def setup_ui(self):
        """Створити елементи інтерфейсу"""
        # ═══ ЗАГОЛОВОК ═══
        header_frame = tk.Frame(self.root, bg=COLORS["bg_dark"])
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        # Іконка та назва
        title_font = tkfont.Font(family="Segoe UI", size=24, weight="bold")
        subtitle_font = tkfont.Font(family="Segoe UI", size=12)
        
        title_label = tk.Label(
            header_frame,
            text="🧟 Z-Virus",
            font=title_font,
            fg=COLORS["accent"],
            bg=COLORS["bg_dark"],
        )
        title_label.pack(anchor="w")
        
        subtitle_label = tk.Label(
            header_frame,
            text="Dead Silence — Updater",
            font=subtitle_font,
            fg=COLORS["text_dim"],
            bg=COLORS["bg_dark"],
        )
        subtitle_label.pack(anchor="w")
        
        credit_label = tk.Label(
            header_frame,
            text="| Перекладено @CubeCraftStudio",
            font=("Segoe UI", 9),
            fg=COLORS["text_dim"],
            bg=COLORS["bg_dark"],
        )
        credit_label.pack(anchor="w")
        
        # ═══ РОЗДІЛЬНИК ═══
        separator = tk.Frame(self.root, bg=COLORS["accent"], height=2)
        separator.pack(fill="x", padx=20, pady=10)
        
        # ═══ СТАТУС ═══
        status_frame = tk.Frame(self.root, bg=COLORS["bg_medium"], relief="flat", bd=0)
        status_frame.pack(fill="x", padx=20, pady=10)
        
        # Обгортка з скругленими краями (ефект)
        status_inner = tk.Frame(status_frame, bg=COLORS["bg_medium"], padx=15, pady=12)
        status_inner.pack(fill="x")
        
        self.status_icon = tk.Label(
            status_inner,
            text="🔍",
            font=("Segoe UI Emoji", 16),
            bg=COLORS["bg_medium"],
        )
        self.status_icon.pack(side="left")
        
        status_text_frame = tk.Frame(status_inner, bg=COLORS["bg_medium"])
        status_text_frame.pack(side="left", fill="x", expand=True, padx=(10, 0))
        
        self.status_title = tk.Label(
            status_text_frame,
            text="Перевірка статусу...",
            font=("Segoe UI", 11, "bold"),
            fg=COLORS["text"],
            bg=COLORS["bg_medium"],
            anchor="w",
        )
        self.status_title.pack(fill="x")
        
        self.status_detail = tk.Label(
            status_text_frame,
            text="",
            font=("Segoe UI", 9),
            fg=COLORS["text_dim"],
            bg=COLORS["bg_medium"],
            anchor="w",
        )
        self.status_detail.pack(fill="x")
        
        # ═══ ПРОГРЕС-БАР ═══
        progress_frame = tk.Frame(self.root, bg=COLORS["bg_dark"])
        progress_frame.pack(fill="x", padx=20, pady=5)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            maximum=100,
            mode="determinate",
            style="ZVirus.Horizontal.TProgressbar",
        )
        self.progress_bar.pack(fill="x")
        
        self.progress_label = tk.Label(
            progress_frame,
            text="",
            font=("Segoe UI", 9),
            fg=COLORS["text_dim"],
            bg=COLORS["bg_dark"],
        )
        self.progress_label.pack(anchor="w", pady=(2, 0))
        
        # ═══ ЛОГ ═══
        log_frame = tk.Frame(self.root, bg=COLORS["bg_medium"], relief="flat")
        log_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        log_header = tk.Label(
            log_frame,
            text="📋 Журнал",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["text"],
            bg=COLORS["bg_medium"],
            anchor="w",
        )
        log_header.pack(fill="x", padx=10, pady=(8, 2))
        
        self.log_text = tk.Text(
            log_frame,
            bg=COLORS["bg_dark"],
            fg=COLORS["text_dim"],
            font=("Consolas", 9),
            relief="flat",
            bd=0,
            padx=10,
            pady=5,
            height=8,
            state="disabled",
        )
        self.log_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Скролбар для логу
        scrollbar = tk.Scrollbar(self.log_text)
        scrollbar.pack(side="right", fill="y")
        self.log_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.log_text.yview)
        
        # ═══ КНОПКИ ═══
        button_frame = tk.Frame(self.root, bg=COLORS["bg_dark"])
        button_frame.pack(fill="x", padx=20, pady=(5, 20))
        
        # Кнопка "Оновити збірку"
        self.update_btn = tk.Button(
            button_frame,
            text="🔄  Оновити збірку",
            font=("Segoe UI", 13, "bold"),
            fg=COLORS["text"],
            bg=COLORS["accent"],
            activebackground=COLORS["accent_hover"],
            activeforeground=COLORS["text"],
            relief="flat",
            bd=0,
            padx=30,
            pady=12,
            cursor="hand2",
            command=self.on_update_click,
        )
        self.update_btn.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        # Ефект наведення
        self.update_btn.bind("<Enter>", lambda e: self.update_btn.config(bg=COLORS["accent_hover"]))
        self.update_btn.bind("<Leave>", lambda e: self.update_btn.config(bg=COLORS["accent"]))
        
        # Кнопка "Відкрити папку"
        self.folder_btn = tk.Button(
            button_frame,
            text="📁",
            font=("Segoe UI Emoji", 14),
            fg=COLORS["text"],
            bg=COLORS["bg_light"],
            activebackground=COLORS["bg_medium"],
            activeforeground=COLORS["text"],
            relief="flat",
            bd=0,
            padx=15,
            pady=12,
            cursor="hand2",
            command=self.open_folder,
        )
        self.folder_btn.pack(side="right")
        
        self.folder_btn.bind("<Enter>", lambda e: self.folder_btn.config(bg=COLORS["bg_medium"]))
        self.folder_btn.bind("<Leave>", lambda e: self.folder_btn.config(bg=COLORS["bg_light"]))
        
        # ═══ СТИЛЬ ПРОГРЕС-БАРУ ═══
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "ZVirus.Horizontal.TProgressbar",
            troughcolor=COLORS["progress_bg"],
            background=COLORS["progress_fill"],
            thickness=8,
        )
    
    def log(self, message):
        """Додати повідомлення в лог"""
        self.log_text.config(state="normal")
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{timestamp}] {message}\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")
        self.root.update_idletasks()
    
    def set_status(self, icon, title, detail=""):
        """Встановити статус"""
        self.status_icon.config(text=icon)
        self.status_title.config(text=title)
        self.status_detail.config(text=detail)
        self.root.update_idletasks()
    
    def set_progress(self, value, text=""):
        """Встановити прогрес"""
        if value >= 0:
            self.progress_var.set(value * 100)
        self.progress_label.config(text=text)
        self.root.update_idletasks()
    
    def check_status(self):
        """Перевірити поточний статус"""
        installed = get_installed_version()
        
        if installed:
            self.set_status(
                "✅",
                f"Збірка встановлена: {PACK_DISPLAY_NAME}",
                f"Поточна версія: {installed}"
            )
            self.log(f"Знайдено встановлену збірку: {installed}")
            self.log(f"Шлях: {MC_WORLD_TEMPLATES / PACK_NAME}")
        else:
            self.set_status(
                "⚠️",
                "Збірка не встановлена",
                "Натисніть 'Оновити збірку' для встановлення"
            )
            self.log("Збірку не знайдено в world_templates")
    
    def on_update_click(self):
        """Обробник натискання кнопки оновлення"""
        if self.is_updating:
            return
        
        self.is_updating = True
        self.update_btn.config(state="disabled", text="⏳  Оновлення...", bg="#666666")
        
        # Запустити в окремому потоці
        thread = threading.Thread(target=self.do_update, daemon=True)
        thread.start()
    
    def do_update(self):
        """Виконати оновлення (в окремому потоці)"""
        try:
            # Крок 1: Перевірити наявність встановленої збірки
            installed = get_installed_version()
            
            if installed:
                self.log(f"Знайдено поточну збірку: {installed}")
                self.log("Переміщення в застарілі збірки...")
                
                self.set_status("📦", "Переміщення старої збірки...", "Зачекайте...")
                
                success = move_to_legacy(installed)
                if success:
                    self.log(f"✅ Стара збірка переміщена в: {LEGACY_DIR}")
                else:
                    self.log("⚠️ Не вдалося перемістити стару збірку")
            
            # Крок 2: Отримати інформацію про останню версію
            self.log("Отримання інформації про останню версію...")
            self.set_status("🔍", "Пошук оновлень...", "Підключення до GitHub...")
            
            version, download_url = get_latest_version()
            self.log(f"Версія: {version}")
            
            # Крок 3: Завантаження
            self.set_status("⬇️", f"Завантаження версії {version}...", "Зачекайте...")
            
            with tempfile.TemporaryDirectory() as tmp_dir:
                zip_path = Path(tmp_dir) / "build.zip"
                
                success = download_from_github(
                    download_url,
                    zip_path,
                    lambda p, t: self.root.after(0, self.set_progress, p, t)
                )
                
                if not success:
                    self.log("❌ Помилка завантаження!")
                    self.set_status("❌", "Помилка завантаження", "Перевірте інтернет з'єднання")
                    return
                
                self.log(f"✅ Завантажено: {zip_path.stat().st_size / 1024 / 1024:.1f} MB")
                
                # Крок 4: Розпакування
                self.log("Розпакування збірки...")
                self.set_status("📂", "Розпакування...", "Зачекайте...")
                
                dest_path = MC_WORLD_TEMPLATES / PACK_NAME
                
                success = extract_build(
                    zip_path,
                    dest_path,
                    lambda p, t: self.root.after(0, self.set_progress, p, t)
                )
                
                if not success:
                    self.log("❌ Помилка розпакування!")
                    self.set_status("❌", "Помилка розпакування", "Спробуйте ще раз")
                    return
                
                # Крок 5: Записати версію
                update_version_file(dest_path, version)
                
                self.log(f"✅ Збірка розпакована в: {dest_path}")
            
            # Успіх!
            self.set_status(
                "🎉",
                f"Збірку оновлено до {version}!",
                "Запустіть Minecraft Bedrock Edition"
            )
            self.set_progress(1.0, "Готово!")
            self.log(f"🎉 Збірку успішно оновлено до {version}!")
            self.log(f"📁 Шлях: {MC_WORLD_TEMPLATES / PACK_NAME}")
            
            # Показати повідомлення
            self.root.after(0, lambda: messagebox.showinfo(
                "Успіх!",
                f"Збірку '{PACK_DISPLAY_NAME}' успішно оновлено до {version}!\n\n"
                f"Запустіть Minecraft Bedrock Edition,\n"
                f"щоб побачити новий шаблон світу."
            ))
            
        except Exception as e:
            self.log(f"❌ Критична помилка: {e}")
            self.set_status("❌", "Критична помилка", str(e))
        
        finally:
            self.is_updating = False
            self.root.after(0, lambda: self.update_btn.config(
                state="normal",
                text="🔄  Оновити збірку",
                bg=COLORS["accent"],
            ))
    
    def open_folder(self):
        """Відкрити папку збірки"""
        path = MC_WORLD_TEMPLATES / PACK_NAME
        if path.exists():
            os.startfile(str(path))
        else:
            os.startfile(str(MC_WORLD_TEMPLATES))
    
    def run(self):
        """Запустити додаток"""
        self.root.mainloop()


# ═══════════════════════════════════════════════════════
#  КОНСОЛЬНИЙ РЕЖИМ (без tkinter)
# ═══════════════════════════════════════════════════════

def console_update():
    """Оновлення через консоль (якщо tkinter недоступний)"""
    print("=" * 60)
    print("  🧟 Z-Virus: Dead Silence — Updater")
    print("  | Перекладено @CubeCraftStudio")
    print("=" * 60)
    
    # Перевірити статус
    installed = get_installed_version()
    if installed:
        print(f"\n  ✅ Встановлена версія: {installed}")
        
        # Перемістити стару збірку
        print("\n  📦 Переміщення старої збірки...")
        if move_to_legacy(installed):
            print(f"  ✅ Переміщено в: {LEGACY_DIR}")
        else:
            print("  ⚠️ Помилка переміщення")
    else:
        print("\n  ⚠️ Збірка не встановлена")
    
    # Отримати версію
    print("\n  🔍 Пошук останньої версії...")
    version, download_url = get_latest_version()
    print(f"  Версія: {version}")
    
    # Завантаження
    print("\n  ⬇️ Завантаження...")
    
    with tempfile.TemporaryDirectory() as tmp_dir:
        zip_path = Path(tmp_dir) / "build.zip"
        
        def progress(p, t):
            if p >= 0:
                bar_len = 30
                filled = int(bar_len * p)
                bar = "█" * filled + "░" * (bar_len - filled)
                print(f"\r  [{bar}] {p*100:.0f}% — {t}", end="", flush=True)
            else:
                print(f"\r  {t}", end="", flush=True)
        
        if not download_from_github(download_url, zip_path, progress):
            print("\n  ❌ Помилка завантаження!")
            return
        
        print(f"\n  ✅ Завантажено: {zip_path.stat().st_size / 1024 / 1024:.1f} MB")
        
        # Розпакування
        print("\n  📂 Розпакування...")
        dest = MC_WORLD_TEMPLATES / PACK_NAME
        
        if not extract_build(zip_path, dest, progress):
            print("\n  ❌ Помилка розпакування!")
            return
        
        update_version_file(dest, version)
    
    print(f"\n\n  🎉 Збірку оновлено до {version}!")
    print(f"  📁 Шлях: {MC_WORLD_TEMPLATES / PACK_NAME}")
    print("\n  Запустіть Minecraft Bedrock Edition!")


# ═══════════════════════════════════════════════════════
#  ТОЧКА ВХОДУ
# ═══════════════════════════════════════════════════════

if __name__ == "__main__":
    # Перевірити, чи Windows
    if sys.platform != "win32":
        print("⚠️ Цей скрипт призначений для Windows!")
        print("На Linux/Mac використовуйте download_addons.py")
        sys.exit(1)
    
    # Створити необхідні директорії
    MC_WORLD_TEMPLATES.mkdir(parents=True, exist_ok=True)
    
    if HAS_TK:
        app = ZVirusUpdater()
        app.run()
    else:
        console_update()
