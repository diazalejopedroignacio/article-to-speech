# 🎙️ Article to Speech

**English** | [Español](README.es.md)

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![CLI](https://img.shields.io/badge/CLI-Terminal-blue)
![Tests](https://img.shields.io/badge/Tests-23%20passed-brightgreen)
![MP3](https://img.shields.io/badge/gTTS-MP3-7C3AED)

Turn a public web article into an MP3 from the terminal. Paste a URL and the program extracts the paragraphs, removes numbered citations and generates a Spanish voice recording.

The MP3 is saved in `audios/` next to `main.py`. Once generated, you can listen to it offline.

## Screenshots

### Article conversion

![Article title, word count and saved MP3 path](screenshots/conversion.png)

### URL validation

![Errors for invalid domains, protocols and ports](screenshots/validation.png)

## Features

- Accepts HTTP and HTTPS URLs and adds HTTPS when the protocol is omitted.
- Checks the domain and port before downloading the page.
- Looks for paragraphs inside `<article>`, then `<main>`, then the entire document.
- Preserves paragraph breaks and fixes spacing around punctuation.
- Shows the title, character count and word count before conversion.
- Creates the output folder automatically and preserves existing MP3 files.

## Technologies

| Technology | Purpose |
| --- | --- |
| Python | Command-line application |
| `urllib` | Parse URLs and download HTML |
| Beautiful Soup | Extract titles and paragraphs with CSS selectors |
| `re` · `unicodedata` | Clean text and normalize filenames |
| gTTS | Generate Spanish speech in MP3 format |
| `pathlib` · `datetime` | Manage paths and timestamp files |
| `unittest` · `unittest.mock` · `tempfile` | Test offline with simulated services and temporary files |

## Installation

Use **Python 3.10 or later**. Download or clone the repository, open a terminal in the project folder and run the commands for your system.

**Linux / macOS / WSL**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The external dependencies are `beautifulsoup4` and `gTTS`. You need an internet connection to download articles and generate audio.

## Usage

### Command-line interface

```bash
python main.py
```

For a first conversion, try the Spanish Wikipedia article [Hola mundo](https://es.wikipedia.org/wiki/Hola_mundo). Paste its URL at the prompt and press Enter.

```text
====== CONVERSOR DE ARTÍCULOS A VOZ ======
El texto del artículo se enviará a Google para generar la voz.
Introduce la URL del artículo: https://es.wikipedia.org/wiki/Hola_mundo
```

When conversion finishes, the terminal shows the full path to the MP3. Open it in your preferred player. Run the command again for another article.

### Output files

For example, **Hola mundo** becomes `audios/hola_mundo_20261220_183000.mp3`. If the name already exists, the program adds `_2`, `_3` and so on. If conversion fails, it removes the incomplete file.

## Automated testing

```bash
python -m unittest discover -v
```

Tests use sample HTML and simulate HTTP requests and gTTS. They write to temporary directories, so they run offline without touching your recordings.

| Test group | Coverage | Tests |
| --- | --- | ---: |
| `TestURL` | URL normalization and validation | 5 |
| `TestTexto` | Text cleanup and validation | 5 |
| `TestExtraccion` | CSS selectors and fallback behavior | 5 |
| `TestNombre` | Accents, empty titles and length limits | 3 |
| `TestAudio` | File creation, name collisions and cleanup | 3 |
| `TestConsola` | HTTP errors and empty articles | 2 |
| **Total** | | **23** |

### Test results

![Terminal showing all 23 tests passing](screenshots/tests.png)

## Project structure

```text
texto_a_voz/
├── screenshots/
│   ├── conversion.png
│   ├── validation.png
│   └── tests.png
├── main.py
├── test_texto_a_voz.py
├── requirements.txt
├── .gitignore
├── README.md
└── README.es.md
```

The conversion logic and CLI live in `main.py`. The `audios/` directory is created locally on first use and excluded from Git.

## Privacy

The program requests the page from its publisher and sends the extracted text to Google through gTTS. Use public articles and avoid private URLs, access tokens and confidential text.

## Limitations

- The CLI uses Spanish prompts and a Spanish voice. It does not translate articles.
- Pages that require JavaScript, authentication or a subscription may return little or no readable text.
- The fallback selector may include unrelated paragraphs. Cleanup removes bracketed numbers even when they are part of the article.
- Long articles can take several minutes to process. The speech service may limit requests.

## Learning objectives

- Apply CSS selectors to HTML downloaded with Python.
- Combine string methods and regular expressions to prepare text for speech.
- Handle HTTP, speech synthesis and file errors separately.
- Test external dependencies with mocks and protect existing files during writes.

---

Developed by [Pedro Ignacio Díaz-Alejo](https://github.com/diazalejopedroignacio).
