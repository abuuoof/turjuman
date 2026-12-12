<p align="center"><img src="assets/banner.png" alt="Turjuman" width="100%"></p>

<p align="center">
<a href="https://github.com/abuuoof/turjuman/releases/latest"><b>⬇️ Download Turjuman for Windows</b></a> &nbsp;•&nbsp; <a href="README.md">العربية</a>
</p>

# Turjuman — live screen translator for Arabic speakers

**Turjuman** (ترجمان, Arabic for *interpreter*) is a free Windows app that reads any English text on your screen and translates it into Arabic instantly: in games, movies, apps and websites.

Everything runs **on your PC**. No internet needed, and no image or text ever leaves your computer.

> Built for Arabic speakers first. It translates English → Arabic today; **more languages are coming in future releases**.

## ✨ Features

| Mode | What it does | Best for |
|---|---|---|
| 🖱️ **Mouse hover** | Rest the mouse on a sentence and its translation appears beside it | Games, menus, apps |
| 🎬 **Movies & dialogue** | Automatically translates subtitles at the bottom of the screen | Movies, series, game stories |
| 🖥️ **Whole screen** | Translates every text on screen, each in its place | Pages and full windows |

- **Works over games**: the overlay is click-through, so it never blocks your clicks.
- **Natural translations**: uses Meta's NLLB-200 model and translates whole sentences, not word by word.
- **Stronger models**: download a more accurate model (1.3B or 3.3B) from its original source in one click.
- **Two interface languages**: Arabic and English.
- **Customisable**: text colour and size, background style, position and reading region.
- **Glossary**: set your own translation for specific terms (e.g. game vocabulary).

## ⬇️ Download & install

1. Download `Turjuman-Setup.exe` from the [Releases page](https://github.com/abuuoof/turjuman/releases/latest). It is about 700 MB because the whole translation model is included.
2. Run it and follow the steps. No admin rights needed.
3. Open **Turjuman** from the desktop. A small bar appears at the top of the screen.

> **Windows warning**: the app is new and not code-signed, so you may see "Windows protected your PC". Click **More info**, then **Run anyway**.

**Requirements:** Windows 10 or 11 (64-bit), 4 GB RAM or more.

## ⌨️ Shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+Shift+T` | Start / stop |
| `Ctrl+Shift+M` | Switch mode |
| `Ctrl+Shift+H` | Hide / show translations |
| `Ctrl+Shift+R` | Select the reading region |

## 🧠 Translation models

| Model | Size | RAM | Notes |
|---|---|---|---|
| Standard 600M | included | 2 GB | Fast and accurate, fits most PCs |
| Stronger 1.3B | 1.4 GB | 4 GB+ | More accurate and natural |
| Strongest 3.3B | 3.4 GB | 8 GB+ | Highest accuracy, slower |

Extra models are downloaded once from [Hugging Face](https://huggingface.co/OpenNMT) via **Settings → Translation models**, then work offline.

## 🗺️ Roadmap

- [x] English → Arabic
- [x] Arabic and English interface
- [x] Downloadable stronger models
- [ ] More source languages: Japanese, Korean, Chinese, French, Spanish...
- [ ] More target languages
- [ ] In-app updates

## 🔒 Privacy

Turjuman never saves screenshots and never sends anything online. The only thing stored is your settings in `%APPDATA%\Turjuman`.
The only internet connection happens when you choose to download a stronger model.

## 📜 License

- **Code:** source-available for personal and non-commercial use under [PolyForm Strict 1.0.0](LICENSE.md). **Modification and redistribution are not permitted** without permission.
- **NLLB-200 model:** by Meta AI, licensed CC-BY-NC 4.0 (non-commercial).
- All components are listed in [NOTICE.md](NOTICE.md).

Ideas or problems? Open an [issue](https://github.com/abuuoof/turjuman/issues).
