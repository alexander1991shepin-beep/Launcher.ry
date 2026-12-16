import os, json, subprocess, threading, zipfile, io, urllib.request, tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk

GH = "https://" + "https://githubusercontent.com"
URL, BG, CFG = GH + "servers.json", GH + "images.jpg", "settings.json"
DEF = {"LauncherID": "c3NlZWNjcnJlZXR0d3dvb3JyZGRfMTExMDA=", "PlayerName": "Nick_Name", "GamePath": "", "IsGameDownloaded": False, "LauncherVersion": "6.0.0", "Vers": {}}
FB = {"news_title": "ОБНОВЛЕНИЕ ПРОЕКТА", "news_text": "Новые авто и квесты уже доступны!", "banner_url": BG, "servers": [{"name": "ARENA ROLE PLAY [БОНУС]", "ip": "178.130.53.97", "port": "2537", "online": "842 / 1000", "version": "1.0", "zip_url": ""}, {"name": "RealCity [RP]", "ip": "188.127.241.74", "port": "2333", "online": "915 / 1000", "version": "1.0", "zip_url": ""}]}

class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title("ARENA & REALCITY LAUNCHER v6.0.0"); self.geometry("1020x610"); self.resizable(False, False); self.configure(bg="#141519")
        self.cfg = json.load(open(CFG, encoding="utf-8")) if os.path.exists(CFG) else DEF.copy(); self.cfg.setdefault("Vers", {}); self.save()
        try: self.rem = json.loads(urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=5).read().decode("utf-8"))
        except Exception: self.rem = FB
        self.srvs = self.rem.get("servers", FB["servers"]); self.busy = False; self.ui()

    def save(self): json.dump(self.cfg, open(CFG, "w", encoding="utf-8"), indent=4, ensure_ascii=False)
    def sdir(self, i): return os.path.join(os.path.dirname(os.path.abspath(CFG)), f"Client_Server_{i+1}")
    def need_upd(self, i):
        d = self.sdir(i); ok = os.path.isfile(os.path.join(d, "gta_sa.exe")) and os.path.isfile(os.path.join(d, "samp.exe"))
        return (not ok) or (self.cfg["Vers"].get(str(i), "") != str(self.srvs[i].get("version", "1.0")))

    def ui(self):
        side = tk.Frame(self, bg="#18191E", width=215); side.pack(side="left", fill="y"); side.pack_propagate(False)
        lf = tk.Frame(side, bg="#18191E"); lf.pack(fill="x", padx=18, pady=(20, 18))
        tk.Label(lf, text="ARENA", font=("Arial Black", 16), fg="#FFFFFF", bg="#18191E").pack(side="left"); tk.Label(lf, text=" RP ", font=("Arial Black", 10), fg="#FFFFFF", bg="#E81C4F").pack(side="left", padx=6)
        for t, a in [("▶  Играть", 1), ("★  Бонус сервер", 0), ("📰  Новости", 0), ("💬  Форум / ВК", 0), ("⚙  Настройки", 0)]:
            tk.Label(side, text=t, font=("Arial", 10, "bold" if a else "normal"), fg="#FFFFFF" if a else "#8B8E98", bg="#22242C" if a else "#18191E", anchor="w", padx=16, pady=9).pack(fill="x", padx=10, pady=2)
        tk.Frame(side, bg="#252730", height=1).pack(fill="x", padx=15, pady=12); tk.Label(side, text="ВАШ ИГРОВОЙ НИК:", font=("Arial", 8, "bold"), fg="#6E717D", bg="#18191E").pack(anchor="w", padx=18)
        self.nk = tk.Entry(side, font=("Arial", 11, "bold"), fg="#FFFFFF", bg="#101114", insertbackground="#FFFFFF", bd=1, relief="solid"); self.nk.pack(fill="x", padx=18, pady=(4, 10), ipady=5); self.nk.insert(0, self.cfg.get("PlayerName", "Nick_Name"))
        tk.Label(side, text=f"Launcher v{self.cfg.get('LauncherVersion', '6.0.0')}", font=("Arial", 8), fg="#555863", bg="#18191E").pack(side="bottom", pady=12)
        main = tk.Frame(self, bg="#141519"); main.pack(side="left", fill="both", expand=True, padx=22, pady=18); hdr = tk.Frame(main, bg="#141519"); hdr.pack(fill="x", pady=(0, 14))
        tk.Label(hdr, text="ARENA × REALCITY", font=("Arial Black", 20), fg="#FFFFFF", bg="#141519").pack(side="left")
        tot = sum(int(str(s.get("online", "0")).split("/")[0].strip()) for s in self.srvs if str(s.get("online", "0")).split("/")[0].strip().isdigit())
        tk.Label(hdr, text=f"Сейчас в игре:  ● {tot}", font=("Arial", 10, "bold"), fg="#34C759", bg="#1E2028", padx=12, pady=5).pack(side="left", padx=16)
        cols = tk.Frame(main, bg="#141519"); cols.pack(fill="both", expand=True); lc = tk.Frame(cols, bg="#141519", width=430); lc.pack(side="left", fill="y", padx=(0, 18)); lc.pack_propagate(False); self.sbtns = []
        for i, s in enumerate(self.srvs):
            tk.Label(lc, text="СОВЕТУЕМ ДЛЯ НОВИЧКОВ" if i == 0 else "КЛАССИЧЕСКИЙ RP СЕРВЕР", font=("Arial", 8, "bold"), fg="#E81C4F" if i == 0 else "#8B8E98", bg="#141519").pack(anchor="w", pady=(6 if i > 0 else 0, 4))
            c = tk.Frame(lc, bg="#1C1E26", padx=14, pady=12); c.pack(fill="x", pady=(0, 10)); inf = tk.Frame(c, bg="#1C1E26"); inf.pack(side="left", fill="x", expand=True)
            tk.Label(inf, text=f"●  {s['name']}", font=("Arial", 11, "bold"), fg="#FFFFFF", bg="#1C1E26").pack(anchor="w"); tk.Label(inf, text=f"IP: {s['ip']}:{s['port']}   |   Онлайн: {s.get('online', '0/1000')}", font=("Arial", 9), fg="#8B8E98", bg="#1C1E26").pack(anchor="w", pady=(3, 0))
            b = tk.Button(c, text="ИГРАТЬ", font=("Arial", 9, "bold"), fg="#FFFFFF", bg="#E81C4F", bd=0, padx=16, pady=7, command=lambda x=i: self.go(x)); b.pack(side="right"); self.sbtns.append(b)
        sb = tk.Frame(lc, bg="#1C1E26", padx=14, pady=12); sb.pack(fill="x", pady=(8, 0))
        self.st = tk.Label(sb, text="Готов к запуску", font=("Arial", 10, "bold"), fg="#34C759", bg="#1C1E26"); self.st.pack(anchor="w"); self.pl = tk.Label(sb, text="Нажмите кнопку напротив нужного сервера", font=("Arial", 8), fg="#8B8E98", bg="#1C1E26"); self.pl.pack(anchor="w", pady=(2, 6)); self.pb = ttk.Progressbar(sb, mode="determinate", length=395); self.pb.pack(anchor="w")
        rc = tk.Frame(cols, bg="#141519"); rc.pack(side="right", fill="both", expand=True); tk.Label(rc, text="ПРЕВЬЮ ПРОЕКТА", font=("Arial", 8, "bold"), fg="#8B8E98", bg="#141519").pack(anchor="w", pady=(0, 4))
        bf = tk.Frame(rc, bg="#1C1E26", height=210); bf.pack(fill="x", pady=(0, 12)); bf.pack_propagate(False)
        try:
            raw = urllib.request.urlopen(urllib.request.Request(self.rem.get("banner_url", "").strip() or BG, headers={"User-Agent": "Mozilla/5.0"}), timeout=6).read()
            self.bimg = ImageTk.PhotoImage(Image.open(io.BytesIO(raw)).convert("RGB").resize((330, 210), Image.LANCZOS)); tk.Label(bf, image=self.bimg, bd=0).pack(fill="both", expand=True)
        except Exception: tk.Label(bf, text="ARENA & REALCITY RP", font=("Arial Black", 14), fg="#FFFFFF", bg="#1C1E26").pack(expand=True)
        tk.Label(rc, text="ПОСЛЕДНИЕ ОБНОВЛЕНИЯ", font=("Arial", 8, "bold"), fg="#8B8E98", bg="#141519").pack(anchor="w", pady=(0, 4)); nf = tk.Frame(rc, bg="#1C1E26", padx=14, pady=12); nf.pack(fill="both", expand=True)
        tk.Label(nf, text=self.rem.get("news_title", "ОБНОВЛЕНИЕ"), font=("Arial", 11, "bold"), fg="#FFFFFF", bg="#1C1E26").pack(anchor="w"); tk.Label(nf, text=self.rem.get("news_text", ""), font=("Arial", 9), fg="#A0A4B0", bg="#1C1E26", justify="left", wraplength=300).pack(anchor="w", pady=(6, 0)); self.ref()

    def ref(self):
        for i, b in enumerate(self.sbtns): b.configure(text="ОБНОВИТЬ" if self.need_upd(i) else "ИГРАТЬ", bg="#0A84FF" if self.need_upd(i) else "#E81C4F")

    def go(self, i):
        if self.busy: return
        n = self.nk.get().strip()
        if not n or "_" not in n: messagebox.showwarning("Никнейм", "Введите RP-никнейм слева в формате Имя_Фамилия"); return
        self.cfg["PlayerName"] = n; self.save()
        if self.need_upd(i):
            u = self.srvs[i].get("zip_url", "").strip()
            if not u: messagebox.showerror("Ошибка", "В servers.json не указана ссылка (zip_url) на архив сборки!"); return
            self.busy = True
            for b in self.sbtns: b.configure(state="disabled")
            threading.Thread(target=self.dl, args=(i, u, n), daemon=True).start()
        else: self.run_gta(i, n)

    def dl(self, i, u, n):
        d = self.sdir(i); os.makedirs(d, exist_ok=True); zp = os.path.join(d, "upd.zip")
        try:
            self.st.configure(text=f"Скачивание: {self.srvs[i]['name']}...", fg="#0A84FF")
            urllib.request.urlretrieve(u, zp, lambda b, bs, ts: (self.pb.configure(value=min(100, int(b*bs*100/ts))), self.pl.configure(text=f"Загружено: {min(100, int(b*bs*100/ts))}% ({b*bs//1048576}/{ts//1048576} МБ)")) if ts > 0 else None)
            self.st.configure(text="Распаковка файлов...", fg="#0A84FF")
            with zipfile.ZipFile(zp, "r") as z: z.extractall(d)
            os.remove(zp); self.cfg["GamePath"] = d; self.cfg["IsGameDownloaded"] = True; self.cfg["Vers"][str(i)] = str(self.srvs[i].get("version", "1.0")); self.save()
            self.busy = False
            for b in self.sbtns: b.configure(state="normal")
            self.st.configure(text="Клиент обновлен и готов!", fg="#34C759"); self.pl.configure(text=f"Папка: {d}"); self.ref(); self.run_gta(i, n)
        except Exception as e:
            self.busy = False
            for b in self.sbtns: b.configure(state="normal")
            self.st.configure(text="Ошибка скачивания!", fg="#E81C4F"); messagebox.showerror("Ошибка", str(e))

    def run_gta(self, i, n):
        s = self.srvs[i]; d = self.sdir(i)
        subprocess.run(["reg", "add", r"HKCU\Software\SAMP", "/v", "PlayerName", "/t", "REG_SZ", "/d", n, "/f"], check=False, creationflags=subprocess.CREATE_NO_WINDOW)
        subprocess.Popen([os.path.join(d, "samp.exe"), f"{s['ip']}:{s['port']}"], cwd=d)

App().mainloop()
