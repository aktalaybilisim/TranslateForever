"""Köprünün ayar penceresi: arayüz dili, çeviri dilleri, çeviri servisi, model ve kişinin kendi
API anahtarı.

Anahtar yalnızca bu bilgisayardaki config.json dosyasına yazılır. Anahtar girilmezse çeviriyi
Google Translate yapar.
"""
from __future__ import annotations

import threading
import tkinter as tk
import webbrowser
from tkinter import ttk

import hotkey
import i18n
import theme
import translator
from i18n import tr

SAMPLES = {"tr": "bana uyar, tekrar yaparız", "en": "sounds good, let's run it again"}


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
    win.title(f'{tr("TranslateForever ayarları")} {getattr(app, "version", "")}'.strip())
    win.attributes("-topmost", True)
    win.resizable(False, False)
    theme.apply(win)
    win.configure(bg=theme.BORDER)                   # 1 piksellik bronz kenar
    body = ttk.Frame(win, padding=16, style="TF.TFrame")
    body.grid(padx=1, pady=1)

    # Çeviri dilleri, arayüz diline göre adlandırılır.
    english_ui = i18n.language() == "en"
    languages = [(code, english if english_ui else turkish) for code, turkish, english in translator.LANGUAGES]
    language_names = [name for _code, name in languages]
    code_of = {name: code for code, name in languages}
    name_of = {code: name for code, name in languages}
    services = [(service, tr(service["label"])) for service in translator.SERVICES]
    service_labels = [label for _service, label in services]
    service_of = {label: service for service, label in services}
    label_of = {service["id"]: label for service, label in services}
    ui_names = [name for _code, name in i18n.LANGUAGES]
    ui_code_of = {name: code for code, name in i18n.LANGUAGES}

    ui_language = tk.StringVar(value=dict(i18n.LANGUAGES)[i18n.language()])
    my_language = tk.StringVar(value=name_of.get(config.get("my_language"), name_of["tr"]))
    game_language = tk.StringVar(value=name_of.get(config.get("game_language"), name_of["en"]))
    service = tk.StringVar(value=label_of[current_service(config)])
    styles = [(code, tr(label)) for code, label, _prompt in translator.STYLES]
    style_labels = [label for _code, label in styles]
    style_code_of = {label: code for code, label in styles}
    style_label_of = {code: label for code, label in styles}
    style = tk.StringVar(value=style_label_of.get(config.get("style"), style_label_of[translator.DEFAULT_STYLE]))
    model = tk.StringVar(value=saved.get("model") or "")
    base_url = tk.StringVar(value=saved.get("base_url") or "")
    api_key = tk.StringVar(value=saved.get("api_key") or "")
    show_key = tk.BooleanVar(value=False)
    sample = tk.StringVar(value=SAMPLES.get(config.get("my_language"), SAMPLES["en"]))
    result = tk.StringVar(value="")
    hotkeys = [(code, tr(text)) for code, text in hotkey.CHOICES]
    hotkey_labels = [text for _code, text in hotkeys]
    hotkey_code_of = {text: code for code, text in hotkeys}
    hotkey_label_of = {code: text for code, text in hotkeys}
    hotkey_choice = tk.StringVar(value=hotkey_label_of.get(config.get("hotkey", hotkey.DEFAULT), hotkey_labels[0]))

    def row(index: int, label: str, widget: tk.Widget) -> None:
        ttk.Label(body, text=label, style="TF.TLabel").grid(row=index, column=0, sticky="w", pady=4, padx=(0, 10))
        widget.grid(row=index, column=1, sticky="we", pady=4)

    def heading(index: int, text: str) -> None:
        ttk.Label(body, text=text, style="TF.Heading.TLabel").grid(row=index, column=0, columnspan=2, sticky="w",
                                                                   pady=(0, 2))

    row(0, tr("Arayüz dili") + " / Interface language",
        ttk.Combobox(body, textvariable=ui_language, values=ui_names, state="readonly", width=34, style="TF.TCombobox"))
    ttk.Separator(body, style="TF.TSeparator").grid(row=1, column=0, columnspan=2, sticky="we", pady=10)

    heading(2, tr("Diller"))
    row(3, tr("Benim dilim (gelen mesajlar buna çevrilir)"),
        ttk.Combobox(body, textvariable=my_language, values=language_names, state="readonly", width=34, style="TF.TCombobox"))
    row(4, tr("Oyunda yazılan dil (yazdıklarım buna çevrilir)"),
        ttk.Combobox(body, textvariable=game_language, values=language_names, state="readonly", width=34, style="TF.TCombobox"))
    hotkey_box = ttk.Combobox(body, textvariable=hotkey_choice, values=hotkey_labels, state="readonly", width=34,
                              style="TF.TCombobox")
    row(5, tr("Her yerde çeviri kısayolu"), hotkey_box)

    ttk.Separator(body, style="TF.TSeparator").grid(row=6, column=0, columnspan=2, sticky="we", pady=10)
    heading(7, tr("Çeviri servisi"))
    service_box = ttk.Combobox(body, textvariable=service, values=service_labels, state="readonly", width=34, style="TF.TCombobox")
    row(8, tr("Servis"), service_box)
    style_box = ttk.Combobox(body, textvariable=style, values=style_labels, state="readonly", width=34, style="TF.TCombobox")
    row(9, tr("Konuşma tarzı"), style_box)
    model_entry = ttk.Entry(body, textvariable=model, width=37, style="TF.TEntry")
    row(10, tr("Model"), model_entry)
    url_entry = ttk.Entry(body, textvariable=base_url, width=37, style="TF.TEntry")
    row(11, tr("Adres"), url_entry)
    key_frame = ttk.Frame(body, style="TF.TFrame")
    key_entry = ttk.Entry(key_frame, textvariable=api_key, width=27, show="•", style="TF.TEntry")
    key_entry.pack(side="left")
    ttk.Checkbutton(key_frame, text=tr("göster"), variable=show_key, style="TF.TCheckbutton",
                    command=lambda: key_entry.configure(show="" if show_key.get() else "•")).pack(side="left", padx=6)
    row(12, tr("API anahtarı (kendi anahtarınız)"), key_frame)
    key_link = ttk.Label(body, text="", style="TF.Link.TLabel", cursor="hand2")
    key_link.grid(row=13, column=1, sticky="w")
    hint = ttk.Label(body, text="", wraplength=470, style="TF.Hint.TLabel")
    hint.grid(row=14, column=0, columnspan=2, sticky="w", pady=(6, 0))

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
        style_box.configure(state="disabled" if is_google else "readonly")
        key_link.configure(text=tr("Anahtar al: ") + preset["key_url"] if preset["key_url"] else "")
        if is_google:
            hint.configure(text=tr("Google Translate anahtar istemez. Kelime kelime çevirir; günlük konuşma dili için "
                                   "bir yapay zekâ servisi seçin.") + " "
                           + tr("Konuşma tarzı yalnızca yapay zekâ servislerinde geçerlidir."))
        elif preset["id"] == "local":
            hint.configure(text=tr("Bilgisayarınızda çalışan bir model (Ollama gibi). Anahtar gerekmez; model adını siz yazın."))
        else:
            hint.configure(text=tr("Anahtar yalnızca bu bilgisayardaki config.json dosyasına yazılır. Anahtar boşsa ya da "
                                   "servis yanıt vermezse çeviriyi Google Translate yapar."))

    service_box.bind("<<ComboboxSelected>>", lambda _event: refresh(True))
    key_link.bind("<Button-1>", lambda _event: chosen()["key_url"] and webbrowser.open(chosen()["key_url"]))

    def llm_settings() -> dict:
        preset = chosen()
        extra = preset["extra"] if preset["id"] != "custom" else (saved.get("extra") or {})
        return {"base_url": base_url.get().strip(), "model": model.get().strip(),
                "api_key": api_key.get().strip(), "extra": extra}

    # ---- deneme ----
    ttk.Separator(body, style="TF.TSeparator").grid(row=15, column=0, columnspan=2, sticky="we", pady=10)
    test_frame = ttk.Frame(body, style="TF.TFrame")
    ttk.Entry(test_frame, textvariable=sample, width=40, style="TF.TEntry").pack(side="left")
    test_button = ttk.Button(test_frame, text=tr("Dene"), style="TF.TButton")
    test_button.pack(side="left", padx=6)
    row(16, tr("Deneme cümlesi"), test_frame)
    ttk.Label(body, textvariable=result, wraplength=470, style="TF.Result.TLabel").grid(
        row=17, column=0, columnspan=2, sticky="w", pady=(2, 0))

    def test() -> None:
        text, target = sample.get().strip(), code_of[game_language.get()]
        preset, preset_label, settings = chosen(), service.get(), llm_settings()
        style_code = style_code_of[style.get()]
        if not text:
            return
        result.set(tr("deneniyor..."))
        test_button.configure(state="disabled")

        def work() -> None:
            try:
                if preset["id"] != "google" and translator.llm_ready(settings):
                    message = preset_label + ": " + translator.openai_compatible(text, target, settings, style_code)
                else:
                    note = "" if preset["id"] == "google" else tr(" (anahtar girilmedi)")
                    message = "Google Translate" + note + ": " + translator.google(text, target)
            except translator.TranslationError as exc:
                message = tr("Hata: ") + str(exc)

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
        config["ui_language"] = ui_code_of[ui_language.get()]
        config["my_language"] = code_of[my_language.get()]
        config["game_language"] = code_of[game_language.get()]
        config["service"] = preset["id"]
        config["style"] = style_code_of[style.get()]
        config["hotkey"] = hotkey_code_of[hotkey_choice.get()]
        if preset["id"] == "google":
            config["provider"] = "google"
        else:
            config["provider"] = "openai"
            config["openai"] = llm_settings()
        app.config_saved()
        win.destroy()

    buttons = ttk.Frame(body, style="TF.TFrame")
    buttons.grid(row=18, column=0, columnspan=2, sticky="e", pady=(14, 0))
    ttk.Button(buttons, text=tr("Vazgeç"), command=win.destroy, style="TF.TButton").pack(side="right")
    ttk.Button(buttons, text=tr("Kaydet"), command=save, style="TF.Accent.TButton").pack(side="right", padx=6)

    refresh(False)
    win.update_idletasks()
    x = max(0, (win.winfo_screenwidth() - win.winfo_width()) // 2)
    y = max(0, (win.winfo_screenheight() - win.winfo_height()) // 3)
    win.geometry(f"+{x}+{y}")
    theme.paint_title_bar(win)
    win.focus_force()
