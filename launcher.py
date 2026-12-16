import os
import json
import subprocess
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

CONFIG_FILE = "settings.json"

SERVERS = [
    {"name": "01 | PHOENIX [BONUS]", "ip": "127.0.0.1", "port": "7777", "online": "842 / 1000"},
    {"name": "02 | TUCSON [RP]", "ip": "127.0.0.1", "port": "7778", "online": "915 / 1000"},
    {"name": "03 | SCOTTDALE [TEST]", "ip": "127.0.0.1", "port": "7779", "online": "120 / 1000"},
]

DEFAULT_CONFIG = {
    "LauncherID": "c3NlZWNjcnJlZXR0d3dvb3JyZGRfMTExMDA=",
    "PlayerName": "Nick_Name",
    "GamePath": "",
    "IsGameDownloaded": False,
    "LauncherVersion": "6.0.0",
    "SelectedServer": 0,
    "WideScreen": True,
    "AutoLogin": False
}


class ArizonaLauncher(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("ARIZONA GAMES LAUNCHER")
        self.geometry("960x580")
        self.resizable(False, False)
        self.configure(fg_color="#0F0F12")

        self.config_data = self.load_config()
        self.selected_server_idx = self.config_data.get("SelectedServer", 0)
        self.server_buttons = []

        self.build_ui()

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for k, v in DEFAULT_CONFIG.items():
                        if k not in data:
                            data[k] = v
                    return data
            except Exception:
                pass
        self.save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()

    def save_config(self, data=None):
        if data is None:
            data = self.config_data
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def build_ui(self):
        topbar = ctk.CTkFrame(self, height=65, fg_color="#16161B", corner_radius=0)
        topbar.pack(fill="x", side="top")

        logo = ctk.CTkLabel(
            topbar, text="ARIZONA", font=("Arial Black", 24), text_color="#FF3B30"
        )
        logo.pack(side="left", padx=(25, 5), pady=15)

        logo_sub = ctk.CTkLabel(
            topbar, text="LAUNCHER", font=("Arial Bold", 14), text_color="#FFFFFF"
        )
        logo_sub.pack(side="left", pady=15)

        settings_btn = ctk.CTkButton(
            topbar, text="Настройки", width=110, height=34, fg_color="#23232B",
            hover_color="#32323E", command=self.open_settings_window
        )
        settings_btn.pack(side="right", padx=25, pady=15)

        ver_lbl = ctk.CTkLabel(
            topbar, text=f"v{self.config_data['LauncherVersion']}", font=("Arial", 12), text_color="#6E6E77"
        )
        ver_lbl.pack(side="right", padx=5)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=25, pady=20)

        left_col = ctk.CTkFrame(body, width=320, fg_color="#16161B", corner_radius=14)
        left_col.pack(side="left", fill="y", padx=(0, 20))
        left_col.pack_propagate(False)

        srv_header = ctk.CTkLabel(
            left_col, text="ВЫБОР СЕРВЕРА", font=("Arial Bold", 13), text_color="#8E8E93"
        )
        srv_header.pack(anchor="w", padx=20, pady=(18, 10))

        for idx, srv in enumerate(SERVERS):
            btn = ctk.CTkButton(
                left_col,
                text=f"{srv['name']}\nОнлайн: {srv['online']}",
                height=58,
                anchor="w",
                font=("Arial Bold", 13),
                fg_color="#FF3B30" if idx == self.selected_server_idx else "#1F1F26",
                hover_color="#D92D20" if idx == self.selected_server_idx else "#2A2A34",
                corner_radius=10,
                command=lambda i=idx: self.select_server(i)
            )
            btn.pack(fill="x", padx=15, pady=6)
            self.server_buttons.append(btn)

        right_col = ctk.CTkFrame(body, fg_color="transparent")
        right_col.pack(side="right", fill="both", expand=True)

        banner = ctk.CTkFrame(right_col, height=210, fg_color="#1C1C24", corner_radius=14)
        banner.pack(fill="x", pady=(0, 15))
        banner.pack_propagate(False)

        tag = ctk.CTkLabel(
            banner, text=" ГЛОБАЛЬНОЕ ОБНОВЛЕНИЕ ", font=("Arial Bold", 11),
            fg_color="#FF3B30", text_color="#FFFFFF", corner_radius=6
        )
        tag.pack(anchor="w", padx=22, pady=(20, 8))

        news_title = ctk.CTkLabel(
            banner, text="ДОБРО ПОЖАЛОВАТЬ НА ПРОЕКТ!", font=("Arial Black", 20), text_color="#FFFFFF"
        )
        news_title.pack(anchor="w", padx=22)

        news_desc = ctk.CTkLabel(
            banner,
            text="• Новые системы, транспорт и уникальные квесты уже доступны в игре.\n"
                 "• Укажите папку с вашей GTA San Andreas перед входом.\n"
                 "• Введите RP-никнейм в формате Имя_Фамилия и нажмите «ИГРАТЬ».",
            font=("Arial", 13), text_color="#B4B4BE", justify="left"
        )
        news_desc.pack(anchor="w", padx=22, pady=(10, 0))

        status_card = ctk.CTkFrame(right_col, fg_color="#16161B", corner_radius=14)
        status_card.pack(fill="both", expand=True)

        self.status_title = ctk.CTkLabel(
            status_card, text="Статус клиента: Проверка...", font=("Arial Bold", 14), text_color="#FFFFFF"
        )
        self.status_title.pack(anchor="w", padx=22, pady=(18, 5))

        self.path_display = ctk.CTkLabel(
            status_card, text="Папка игры: не выбрана", font=("Arial", 12), text_color="#8E8E93"
        )
        self.path_display.pack(anchor="w", padx=22, pady=(0, 12))

        self.progress_bar = ctk.CTkProgressBar(status_card, height=10, progress_color="#FF3B30")
        self.progress_bar.pack(fill="x", padx=22, pady=(0, 15))
        self.progress_bar.set(0)

        btn_row = ctk.CTkFrame(status_card, fg_color="transparent")
        btn_row.pack(fill="x", padx=22)

        choose_dir_btn = ctk.CTkButton(
            btn_row, text="Указать папку с игрой", height=34, fg_color="#25252E",
            hover_color="#32323E", command=self.select_folder
        )
        choose_dir_btn.pack(side="left", padx=(0, 10))

        repair_btn = ctk.CTkButton(
            btn_row, text="Починить игру", height=34, fg_color="#25252E",
            hover_color="#32323E", command=self.run_repair_animation
        )
        repair_btn.pack(side="left")

        bottom = ctk.CTkFrame(self, height=85, fg_color="#16161B", corner_radius=0)
        bottom.pack(fill="x", side="bottom")

        nick_lbl = ctk.CTkLabel(bottom, text="НИКНЕЙМ:", font=("Arial Bold", 12), text_color="#8E8E93")
        nick_lbl.pack(side="left", padx=(25, 10), pady=25)

        self.nick_entry = ctk.CTkEntry(
            bottom, width=240, height=44, font=("Arial Bold", 14),
            fg_color="#0F0F12", border_color="#2C2C36"
        )
        self.nick_entry.pack(side="left", pady=25)
        self.nick_entry.insert(0, self.config_data.get("PlayerName", "Nick_Name"))

        self.play_btn = ctk.CTkButton(
            bottom, text="ИГРАТЬ", width=210, height=46, font=("Arial Black", 16),
            fg_color="#FF3B30", hover_color="#D92D20", corner_radius=10, command=self.launch_game
        )
        self.play_btn.pack(side="right", padx=25, pady=20)

        self.update_status_ui()

    def select_server(self, idx):
        self.selected_server_idx = idx
        self.config_data["SelectedServer"] = idx
        self.save_config()
        for i, btn in enumerate(self.server_buttons):
            if i == idx:
                btn.configure(fg_color="#FF3B30", hover_color="#D92D20")
            else:
                btn.configure(fg_color="#1F1F26", hover_color="#2A2A34")

    def select_folder(self):
        folder = filedialog.askdirectory(title="Выберите папку с GTA San Andreas")
        if folder:
            folder = os.path.normpath(folder)
            self.config_data["GamePath"] = folder
            self.check_files()
            self.save_config()
            self.update_status_ui()

    def check_files(self):
        path = self.config_data.get("GamePath", "")
        if path and os.path.isfile(os.path.join(path, "gta_sa.exe")) and os.path.isfile(os.path.join(path, "samp.exe")):
            self.config_data["IsGameDownloaded"] = True
            return True
        self.config_data["IsGameDownloaded"] = False
        return False

    def update_status_ui(self):
        path = self.config_data.get("GamePath", "")
        ok = self.check_files()
        if ok:
            self.status_title.configure(text="Статус клиента: Готов к запуску", text_color="#34C759")
            self.path_display.configure(text=f"Папка игры: {path}")
            self.progress_bar.set(1.0)
        else:
            self.status_title.configure(text="Статус клиента: Требуется указать папку с GTA + SA-MP", text_color="#FF9F0A")
            self.path_display.configure(text=f"Папка игры: {path if path else 'не выбрана'}")
            self.progress_bar.set(0.0)

    def run_repair_animation(self):
        def worker():
            self.status_title.configure(text="Проверка целостности файлов...", text_color="#FFFFFF")
            for i in range(1, 101, 5):
                self.progress_bar.set(i / 100)
                time.sleep(0.04)
            self.save_config()
            self.update_status_ui()
            if self.config_data["IsGameDownloaded"]:
                messagebox.showinfo("Готово", "Проверка завершена! Все файлы клиента на месте.")
            else:
                messagebox.showwarning("Ошибка", "В выбранной папке не найдены gta_sa.exe и samp.exe!")

        threading.Thread(target=worker, daemon=True).start()

    def open_settings_window(self):
        win = ctk.CTkToplevel(self)
