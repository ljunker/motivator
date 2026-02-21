#!/usr/bin/env python3
"""Kleines CLI-Tool: KI-Vorschlaege fuer Fotomotive."""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
import urllib.error
import urllib.request
from typing import Dict, List

OPENAI_API_URL = "https://api.openai.com/v1/responses"
DEFAULT_OPENAI_MODEL = "gpt-4.1-mini"

MOODS: Dict[str, List[str]] = {
    "ruhig": [
        "reduzierte Komposition mit viel Negativraum",
        "sanfte Tonwerte und klare Linien",
        "ruhige, symmetrische Bildwirkung",
    ],
    "dynamisch": [
        "diagonale Linien und enger Bildausschnitt",
        "mitziehende Bewegung fuer Tempo im Bild",
        "bewusst schraeger Kamerawinkel",
    ],
    "mystisch": [
        "Nebel, Gegenlicht oder Reflexionen fuer Tiefe",
        "teilweise verdeckte Motive",
        "hoher Kontrast mit dunklen Flaechen",
    ],
    "minimalistisch": [
        "ein klares Hauptmotiv ohne Ablenkung",
        "zwei dominierende Farben",
        "einfache Formensprache",
    ],
    "alltag": [
        "ungewoehnlicher Blick auf eine gewoehnliche Szene",
        "kleine menschliche Geste als Fokus",
        "ehrlicher, dokumentarischer Look",
    ],
    "dramatisch": [
        "harte Schatten und starkes Licht",
        "niedrige Perspektive fuer Wucht",
        "klarer Vordergrund-Hintergrund-Kontrast",
    ],
    "verspielt": [
        "ungewoehnliche Spiegelungen oder Durchblicke",
        "humorvolles Detail im Vordergrund",
        "ungewohnte Perspektive auf Augenhoehe eines Objekts",
    ],
}

LIGHTS: Dict[str, List[str]] = {
    "golden-hour": [
        "warmes Seitenlicht kurz vor Sonnenuntergang",
        "goldener Glow auf Kanten und Haaren",
    ],
    "blauestunde": [
        "kuehle Blautoene mit punktuellen Kunstlichtern",
        "weiche Kontraste zwischen Himmel und Stadtlicht",
    ],
    "nacht": [
        "neonartige Akzente und tiefe Schwarztone",
        "lange Belichtung fuer Lichtspuren",
    ],
    "bewoelkt": [
        "diffuses, gleichmaessiges Licht ohne harte Schatten",
        "zarte Farben mit feiner Textur",
    ],
    "hartes-licht": [
        "deutliche Schattenkanten und klare Formen",
        "hoher Kontrast fuer grafische Wirkung",
    ],
    "weich": [
        "sanftes Fensterlicht oder indirektes Licht",
        "geringer Kontrast fuer ruhige Stimmung",
    ],
}

SCENES: Dict[str, List[str]] = {
    "stadt": [
        "einer leeren Nebenstrasse",
        "einem U-Bahn-Eingang",
        "einer Bushaltestelle im Regen",
        "einem Parkhausdach",
        "einem Schaufenster mit Spiegelung",
    ],
    "natur": [
        "einem Waldweg mit Tiefe",
        "einem Feldrand mit hohem Gras",
        "einem Seeufer bei Wind",
        "einer einzelnen Baumgruppe",
        "einem Pfad mit Fuehrungslinien",
    ],
    "indoor": [
        "einem Treppenhaus mit Linien",
        "einem kleinen Cafe am Fenster",
        "einem Schreibtisch mit Alltagsobjekten",
        "einem Flur mit wiederholenden Formen",
        "einer Werkbank mit Gebrauchsspuren",
    ],
}

SUBJECTS: Dict[str, List[str]] = {
    "portrait": [
        "ein Portraet mit klarer Mimik",
        "eine Person im Profil",
        "eine Person mit auffaelligem Kleidungsdetail",
        "ein candid Portraet in Bewegung",
    ],
    "street": [
        "eine spontane Begegnung zweier Passanten",
        "ein einzelner Mensch im Stadtfluss",
        "einen Fahrradfahrer im Vorbeiziehen",
        "eine Szene rund um einen Kiosk",
    ],
    "landschaft": [
        "eine weite Landschaft mit starkem Vordergrund",
        "eine horizontbetonte Szene",
        "eine Wetterstimmung ueber offenem Raum",
        "eine ruhige Naturansicht mit Tiefe",
    ],
    "detail": [
        "eine Textur mit starken Strukturen",
        "ein kleines Objekt mit Charakter",
        "ein Muster aus Wiederholungen",
        "ein handwerkliches Detail mit Gebrauchsspuren",
    ],
    "architektur": [
        "eine klare Fassadenstruktur",
        "ein geometrisches Eckmotiv",
        "ein Treppenmotiv mit Rhythmus",
        "ein Raum mit starken Linien",
    ],
    "abstrakt": [
        "eine reine Form- und Farbkomposition",
        "ein Schattenmuster als Hauptmotiv",
        "eine Reflexion mit aufgeloester Realitaet",
        "ein Ausschnitt, der den Kontext offen laesst",
    ],
}

SHOT_IDEAS = [
    "nutze eine tiefe Perspektive",
    "arbeite mit enger Kadrierung",
    "setze ein deutliches Vordergrundelement ein",
    "lass bewusst viel Luft im Bild",
    "waehle eine serielle Wiederholung von Formen",
]

TWISTS = [
    "suche nach einer Spiegelung als zweiter Bildebene",
    "warte auf einen Moment mit menschlicher Interaktion",
    "arbeite mit partieller Verdeckung fuer Spannung",
    "nutze Linien, die ins Motiv fuehren",
    "baue ein kleines Story-Element ins Bild ein",
]

BW_HINTS = [
    "Denke in Tonwerten statt Farben und betone klare Hell-Dunkel-Trennung.",
    "Achte auf starke Kontraste, grafische Formen und saubere Kanten.",
    "Suche bewusst nach Texturen, Linien und Licht-Schatten-Mustern.",
]


def flatten(values: Dict[str, List[str]]) -> List[str]:
    out: List[str] = []
    for items in values.values():
        out.extend(items)
    return out


def pick_pool(selection: str, data: Dict[str, List[str]]) -> List[str]:
    if selection == "gemischt":
        return flatten(data)
    return data[selection]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="motivator",
        description="Generiert KI-Vorschlaege fuer Fotomotive.",
    )
    parser.add_argument(
        "--source",
        choices=["ai", "template"],
        default="ai",
        help="ai (OpenAI API) oder template (lokaler Fallback)",
    )
    parser.add_argument(
        "--model",
        default=os.getenv("OPENAI_MODEL", DEFAULT_OPENAI_MODEL),
        help="OpenAI Modell fuer --source ai (oder OPENAI_MODEL)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=45,
        help="HTTP-Timeout in Sekunden fuer --source ai",
    )
    parser.add_argument(
        "--mood",
        default="gemischt",
        choices=["gemischt", *MOODS.keys()],
        help="Bildstimmung",
    )
    parser.add_argument(
        "--location",
        default="gemischt",
        choices=["gemischt", *SCENES.keys()],
        help="Ort/Umgebung",
    )
    parser.add_argument(
        "--light",
        default="gemischt",
        choices=["gemischt", *LIGHTS.keys()],
        help="Lichtsituation",
    )
    parser.add_argument(
        "--style",
        default="gemischt",
        choices=["gemischt", *SUBJECTS.keys()],
        help="Bildstil/Motivtyp",
    )
    parser.add_argument(
        "--blackwhite",
        "--bw",
        action="store_true",
        help="Schwarz-Weiss-Aufnahme erzwingen",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=5,
        help="Anzahl der Vorschlaege (1-20)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Seed fuer --source template",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Ausgabe als JSON",
    )
    return parser


def build_filter_summary(args: argparse.Namespace) -> str:
    mood = args.mood if args.mood != "gemischt" else "beliebig"
    location = args.location if args.location != "gemischt" else "beliebig"
    light = args.light if args.light != "gemischt" else "beliebig"
    style = args.style if args.style != "gemischt" else "beliebig"
    color_mode = "schwarz-weiss" if args.blackwhite else "beliebig"
    return (
        f"Stimmung={mood}, Ort={location}, Licht={light}, Stil={style}, "
        f"Farbmodus={color_mode}, "
        f"Anzahl={args.count}"
    )


def extract_response_text(data: object) -> str:
    if not isinstance(data, dict):
        return ""

    output_text = data.get("output_text")
    if isinstance(output_text, str) and output_text.strip():
        return output_text.strip()

    chunks: List[str] = []
    for item in data.get("output", []):
        if not isinstance(item, dict):
            continue
        for content in item.get("content", []):
            if not isinstance(content, dict):
                continue
            text = content.get("text")
            if isinstance(text, str) and text.strip():
                chunks.append(text.strip())

    if chunks:
        return "\n".join(chunks)

    choices = data.get("choices")
    if isinstance(choices, list) and choices:
        message = choices[0].get("message", {}) if isinstance(choices[0], dict) else {}
        if isinstance(message, dict):
            content = message.get("content", "")
            if isinstance(content, str) and content.strip():
                return content.strip()

    return ""


def normalize_line(line: str) -> str:
    cleaned = line.strip()
    cleaned = re.sub(r"^[-*]\s+", "", cleaned)
    cleaned = re.sub(r"^\d+[\.)]\s+", "", cleaned)
    return cleaned.strip()


def parse_ai_ideas(raw_text: str, count: int) -> List[str]:
    stripped = raw_text.strip()
    if not stripped:
        raise RuntimeError("Leere KI-Antwort erhalten")

    if stripped.startswith("["):
        try:
            parsed = json.loads(stripped)
            if isinstance(parsed, list):
                normalized = [str(item).strip() for item in parsed if str(item).strip()]
                if len(normalized) >= count:
                    return normalized[:count]
        except json.JSONDecodeError:
            pass

    lines = [normalize_line(line) for line in stripped.splitlines() if normalize_line(line)]

    if len(lines) < count:
        sentence_parts = re.split(r"(?<=[.!?])\s+", stripped)
        lines = [normalize_line(part) for part in sentence_parts if normalize_line(part)]

    unique: List[str] = []
    seen: set[str] = set()
    for line in lines:
        if line not in seen:
            seen.add(line)
            unique.append(line)

    if len(unique) < count:
        preview = stripped.replace("\n", " ")
        preview = preview[:200] + ("..." if len(preview) > 200 else "")
        raise RuntimeError(
            "KI-Antwort konnte nicht in genug Vorschlaege geparst werden. "
            f"Antwort: {preview}"
        )

    return unique[:count]


def call_openai(prompt: str, model: str, timeout: int) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY fehlt. Setze die Variable oder nutze --source template."
        )

    payload = {
        "model": model,
        "input": prompt,
    }

    request = urllib.request.Request(
        OPENAI_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as err:
        details = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"OpenAI API Fehler ({err.code}): {details}") from err
    except urllib.error.URLError as err:
        raise RuntimeError(f"Netzwerkfehler bei OpenAI API: {err}") from err

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as err:
        raise RuntimeError("OpenAI API lieferte keine gueltige JSON-Antwort") from err

    text = extract_response_text(data)
    if not text:
        raise RuntimeError("OpenAI API Antwort enthielt keinen nutzbaren Text")
    return text


def build_ai_prompt(args: argparse.Namespace) -> str:
    bw_rule = (
        "- Alle Ideen muessen explizit fuer Schwarz-Weiss gedacht sein "
        "(Kontrast, Tonwerte, Formen, Texturen statt Farbakzenten).\n"
        if args.blackwhite
        else ""
    )
    return (
        "Du bist ein kreativer Foto-Coach. Erzeuge genau "
        f"{args.count} unterschiedliche Fotomotiv-Vorschlaege auf Deutsch.\n"
        "Regeln:\n"
        "- Jede Idee in genau einer Zeile.\n"
        "- Keine Nummerierung und keine Einleitung.\n"
        "- Jede Zeile 14 bis 28 Woerter.\n"
        "- Konkrete Aufnahmeidee plus kleiner fotografischer Kniff.\n"
        f"{bw_rule}"
        f"Filter: {build_filter_summary(args)}"
    )


def generate_ai_ideas(args: argparse.Namespace) -> List[str]:
    if not 1 <= args.count <= 20:
        raise ValueError("--count muss zwischen 1 und 20 liegen")
    if args.timeout <= 0:
        raise ValueError("--timeout muss groesser als 0 sein")

    prompt = build_ai_prompt(args)
    print(f"Prompt: {prompt}")
    raw_text = call_openai(
        prompt=prompt,
        model=args.model,
        timeout=args.timeout,
    )
    return parse_ai_ideas(raw_text, args.count)


def generate_template_ideas(args: argparse.Namespace) -> List[str]:
    if not 1 <= args.count <= 20:
        raise ValueError("--count muss zwischen 1 und 20 liegen")

    rng = random.Random(args.seed)

    mood_pool = pick_pool(args.mood, MOODS)
    light_pool = pick_pool(args.light, LIGHTS)
    scene_pool = pick_pool(args.location, SCENES)
    subject_pool = pick_pool(args.style, SUBJECTS)

    ideas: List[str] = []
    seen: set[str] = set()

    max_attempts = args.count * 10
    attempts = 0
    while len(ideas) < args.count and attempts < max_attempts:
        attempts += 1
        suggestion = (
            f"Fotografiere {rng.choice(subject_pool)} in {rng.choice(scene_pool)}. "
            f"{rng.choice(SHOT_IDEAS)}; {rng.choice(TWISTS)}. "
            f"Lichtidee: {rng.choice(light_pool)}. "
            f"Stimmung: {rng.choice(mood_pool)}."
        )
        if args.blackwhite:
            suggestion += f" Schwarz-Weiss-Hinweis: {rng.choice(BW_HINTS)}"
        if suggestion not in seen:
            seen.add(suggestion)
            ideas.append(suggestion)

    return ideas


def generate_ideas(args: argparse.Namespace) -> List[str]:
    if args.source == "ai":
        return generate_ai_ideas(args)
    return generate_template_ideas(args)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        ideas = generate_ideas(args)
    except ValueError as err:
        parser.error(str(err))
    except RuntimeError as err:
        print(f"Fehler: {err}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(ideas, indent=2, ensure_ascii=False))
        return 0

    print("Fotomotiv-Vorschlaege")
    print(
        f"Quelle={args.source}, mood={args.mood}, location={args.location}, "
        f"light={args.light}, style={args.style}, blackwhite={args.blackwhite}, "
        f"count={args.count}"
    )
    if args.source == "template" and args.seed is not None:
        print(f"Seed: {args.seed}")
    if args.source == "ai":
        print(f"Modell: {args.model}")
    print()

    for index, idea in enumerate(ideas, start=1):
        print(f"{index}. {idea}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
