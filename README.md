# Fotomotiv-Vorschlaeger (CLI)

Kleines CLI-Tool, das Fotomotiv-Ideen standardmaessig per KI erzeugt.

## Start

```bash
export OPENAI_API_KEY="dein_key"
python3 motivator.py
```

Optionales Modell setzen:

```bash
export OPENAI_MODEL="gpt-4.1-mini"
```

## Beispiele

```bash
# 5 KI-Ideen (Default: --source ai)
python3 motivator.py

# KI-Ideen mit Filtern
python3 motivator.py --location stadt --style street --light blauestunde --count 8

# KI-Ideen explizit fuer Schwarz-Weiss
python3 motivator.py --location stadt --style architektur --blackwhite --count 5

# Anderes Modell explizit
python3 motivator.py --model gpt-4.1-mini --count 3

# Lokaler Fallback ohne API
python3 motivator.py --source template --mood mystisch --blackwhite --seed 42

# JSON-Ausgabe
python3 motivator.py --style detail --count 3 --json
```

## Optionen

```bash
python3 motivator.py --help
```

Wichtige Parameter:
- `--source`: `ai` (Default, OpenAI API) oder `template` (lokaler Generator)
- `--model`: Modellname fuer `--source ai` (Default aus `OPENAI_MODEL` oder `gpt-4.1-mini`)
- `--timeout`: HTTP-Timeout in Sekunden fuer API-Aufruf
- `--mood`: `gemischt`, `ruhig`, `dynamisch`, `mystisch`, `minimalistisch`, `alltag`, `dramatisch`, `verspielt`
- `--location`: `gemischt`, `stadt`, `natur`, `indoor`
- `--light`: `gemischt`, `golden-hour`, `blauestunde`, `nacht`, `bewoelkt`, `hartes-licht`, `weich`
- `--style`: `gemischt`, `portrait`, `street`, `landschaft`, `detail`, `architektur`, `abstrakt`
- `--blackwhite` / `--bw`: Schwarz-Weiss-Vorgabe
- `--count`: `1-20`
- `--seed`: Seed fuer `--source template`
- `--json`: Ausgabe als JSON
