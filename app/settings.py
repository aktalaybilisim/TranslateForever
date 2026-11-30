"""Köprünün ayar penceresi: çeviri dilleri, çeviri servisi, model ve kişinin kendi API anahtarı.

Anahtar yalnızca bu bilgisayardaki config.json dosyasına yazılır. Anahtar girilmezse çeviriyi
Google Translate yapar.
"""
from __future__ import annotations

import threading
import tkinter as tk
import webbrowser
from tkinter import ttk

import translator

SAMPLE = "bana uyar, tekrar yaparız"


def current_service(config: dict) -> str:
    """Kayıtlı ayarların hangi servis seçimine denk geldiği."""
    if config.get("provider") != "openai":
        return "google"
    if config.get("service") in translator.SERVICE_BY_ID and config.get("service") != "google":
        return config["service"]
    base_url = ((config.get("openai") or {}).get("base_url") or "").rstrip("/")
    for service in translator.SERVICES:
        if service["base_url"] and service["base_url"].rstrip("/") == base_url:
            return service["id"]
    return "custom"


def open_settings(app) -> None:
    """Ayar penceresini açar (açıksa öne getirir). app: main.App."""
    existing = getattr(app, "settings_window", None)
    if existing is not None and existing.winfo_exists():
        existing.lift()
        existing.focus_force()
        return

    config = app.config
    saved = config.get("openai") or {}
    win = app.settings_window = tk.Toplevel(app.root)
    win.title("TranslateForever ayarları")
    win.attributes("-topmost", True)
    win.resizable(False, False)
    body = ttk.Frame(win, padding=14)
    body.grid()

    language_names = [name for _code, name, _english in translator.LANGUAGES]
    code_of = {name: code for code, name, _english in translator.LANGUAGES}
    name_of = {code: name for code, name, _english in translator.LANGUAGES}
    service_labels = [service["label"] for service in translator.SERVICES]
    service_of = {service["label"]: service for service in translator.SERVICES}

    my_language = tk.StringVar(value=name_of.get(config.get("my_language"), "Türkçe"))
    game_language = tk.StringVar(value=name_of.get(config.get("game_language"), "İngilizce"))
    service_id = current_service(config)
    service = tk.StringVar(value=translator.SERVICE_BY_ID[service_id]["label"])
    model = tk.StringVar(value=saved.get("model") or "")
    base_url = tk.StringVar(value=saved.get("base_url") or "")
    api_key = tk.StringVar(value=saved.get("api_key") or "")
    show_key = tk.BooleanVar(value=False)
    sample = tk.StringVar(value=SAMPLE)
    result = tk.StringVar(value="")

    def row(index: int, label: str, widget: tk.Widget) -> None:
        ttk.Label(body, text=label).grid(row=index, column=0, sticky="w", pady=4, padx=(0, 10))
        widget.grid(row=index, column=1, sticky="we", pady=4)

    ttk.Label(body, text="Diller", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
    row(1, "Benim dilim (gelen mesajlar buna çevrilir)",
        ttk.Combobox(body, textvariable=my_language, values=language_names, state="readonly", width=34))
    row(2, "Oyunda yazılan dil (yazdıklarım buna çevrilir)",
        ttk.Combobox(body, textvariable=game_language, values=language_names, state="readonly", width=34))

    ttk.Separator(body).grid(row=3, column=0, columnspan=2, sticky="we", pady=10)
    ttk.Label(body, text="Çeviri servisi", font=("Segoe UI", 10, "bold")).grid(row=4, column=0, columnspan=2, sticky="w")
    service_box = ttk.Combobox(body, textvariable=service, values=service_labels, state="readonly", width=34)
    row(5, "Servis", service_box)
    model_entry = ttk.Entry(body, textvariable=model, width=37)
    row(6, "Model", model_entry)
    url_entry = ttk.Entry(body, textvariable=base_url, width=37)
    row(7, "Adres", url_entry)
    key_frame = ttk.Frame(body)
    key_entry = ttk.Entry(key_frame, textvariable=api_key, width=27, show="•")
    key_entry.pack(side="left")
    ttk.Checkbutton(key_frame, text="göster", variable=show_key,
                    command=lambda: key_entry.configure(show="" if show_key.get() else "•")).pack(side="left", padx=6)
    row(8, "API anahtarı (kendi anahtarınız)", key_frame)
    key_link = ttk.Label(body, text="", foreground="#1a5fb4", cursor="hand2")
    key_link.grid(row=9, column=1, sticky="w")
    hint = ttk.Label(body, text="", wraplength=470, foreground="#555555")
    hint.grid(row=10, column=0, columnspan=2, sticky="w", pady=(6, 0))

    def chosen() -> dict:
        return service_of[service.get()]

    def refresh(fill: bool) -> None:
        """Seçilen servise göre alanları açar/kapatır; fill doğruysa hazır değerleri yazar."""
        preset = chosen()
        if fill and preset["id"] not in ("google", "custom"):
            model.set(preset["model"])
            base_url.set(preset["base_url"])
        is_google = preset["id"] == "google"
        for entry in (model_entry, url_entry, key_entry):
            entry.configure(state="disabled" if is_google else "normal")
        key_link.configure(text="Anahtar al: " + preset["key_url"] if preset["key_url"] else "")
        if is_google:
            hint.configure(text="Google Translate anahtar istemez. Kelime kelime çevirir; günlük konuşma dili için "
                                "bir yapay zekâ servisi seçin.")
        elif preset["id"] == "local":
            hint.configure(text="Bilgisayarınızda çalışan bir model (Ollama gibi). Anahtar gerekmez; model adını siz yazın.")
        else:
            hint.configure(text="Anahtar yalnızca bu bilgisayardaki config.json dosyasına yazılır. Anahtar boşsa ya da "
                                "servis yanıt vermezse çeviriyi Google Translate yapar.")

    service_box.bind("<<ComboboxSelected>>", lambda _event: refresh(True))
    key_link.bind("<Button-1>", lambda _event: chosen()["key_url"] and webbrowser.open(chosen()["key_url"]))

    def llm_settings() -> dict:
        preset = chosen()
        extra = preset["extra"] if preset["id"] != "custom" else (saved.get("extra") or {})
        return {"base_url": base_url.get().strip(), "model": model.get().strip(),
                "api_key": api_key.get().strip(), "extra": extra}

    # ---- deneme ----
    ttk.Separator(body).grid(row=11, column=0, columnspan=2, sticky="we", pady=10)
    test_frame = ttk.Frame(body)
    ttk.Entry(test_frame, textvariable=sample, width=44).pack(side="left")
    test_button = ttk.Button(test_frame, text="Dene")
    test_button.pack(side="left", padx=6)
    row(12, "Deneme cümlesi", test_frame)
    ttk.Label(body, textvariable=result, wraplength=470, foreground="#1b5e20").grid(
        row=13, column=0, columnspan=2, sticky="w", pady=(2, 0))

    def test() -> None:
        text, target = sample.get().strip(), code_of[game_language.get()]
        preset, settings = chosen(), llm_settings()
        if not text:
            return
        result.set("deneniyor...")
        test_button.configure(state="disabled")

        def work() -> None:
            try:
                if preset["id"] != "google" and translator.llm_ready(settings):
                    message = preset["label"] + ": " + translator.openai_compatible(text, target, settings)
                else:
                    note = "" if preset["id"] == "google" else " (anahtar girilmedi)"
                    message = "Google Translate" + note + ": " + translator.google(text, target)
            except translator.TranslationError as exc:
                message = "Hata: " + str(exc)

            def done() -> None:
                if win.winfo_exists():
                    result.set(message)
                    test_button.configure(state="normal")
            app.events.put(("done", done))               # arayüze ana iş parçacığından dokun

        threading.Thread(target=work, daemon=True).start()

    test_button.configure(command=test)

    # ---- kaydet / vazgeç ----
    def save() -> None:
        preset = chosen()
        config["my_language"] = code_of[my_language.get()]
        config["game_language"] = code_of[game_language.get()]
        config["service"] = preset["id"]
        if preset["id"] == "google":
            config["provider"] = "google"
        else:
            config["provider"] = "openai"
            config["openai"] = llm_settings()
        app.config_saved()
        win.destroy()

    buttons = ttk.Frame(body)
    buttons.grid(row=14, column=0, columnspan=2, sticky="e", pady=(14, 0))
    ttk.Button(buttons, text="Vazgeç", command=win.destroy).pack(side="right")
    ttk.Button(buttons, text="Kaydet", command=save).pack(side="right", padx=6)

    refresh(False)
    win.update_idletasks()
    x = max(0, (win.winfo_screenwidth() - win.winfo_width()) // 2)
    y = max(0, (win.winfo_screenheight() - win.winfo_height()) // 3)
    win.geometry(f"+{x}+{y}")
    win.focus_force()
