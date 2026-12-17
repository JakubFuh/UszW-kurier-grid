"""Eksport transkryptu rozmowy z agentem (plik .jsonl) do czytelnego pliku Markdown.

Uruchomienie:
    python ai_transcripts/export_transcript.py <plik_transkryptu.jsonl> <plik_wynikowy.md>
"""

import json
import re
import sys


def export_transcript(source_path, target_path):
    lines = [
        "# Transkrypt rozmowy z agentem AI (Grok Build, model Claude Opus)",
        "",
        "Eksport wiadomości użytkownika i odpowiedzi tekstowych agenta. "
        "Wywołania narzędzi (odczyt plików, polecenia, edycje) zastąpiono krótką adnotacją.",
        "",
    ]
    with open(source_path, encoding="utf-8") as source_file:
        for line in source_file:
            record = json.loads(line)
            content = record.get("message", {}).get("content", [])
            if isinstance(content, str):
                content = [{"type": "text", "text": content}]
            texts = []
            tool_names = []
            for part in content:
                if part.get("type") == "text":
                    texts.append(part["text"])
                elif part.get("type") == "tool_use":
                    tool_names.append(part.get("name", "?"))

            if record.get("role") == "user":
                text = "\n".join(texts)
                timestamp = re.search(r"<timestamp>(.*?)</timestamp>", text)
                query = re.search(r"<user_query>(.*?)</user_query>", text, re.S)
                body = query.group(1).strip() if query else ""
                if not body and "image" in text:
                    body = "(zrzut ekranu z błędami kompilacji Overleaf)"
                if not body:
                    continue
                timestamp_text = timestamp.group(1) if timestamp else ""
                lines += ["---", f"## Użytkownik ({timestamp_text})", "", body, ""]
            else:
                text = "\n".join(part for part in texts if part.strip())
                if text:
                    lines += ["**Agent:**", "", text, ""]
                if tool_names:
                    lines += [f"_[narzędzia: {', '.join(tool_names)}]_", ""]

    with open(target_path, "w", encoding="utf-8") as target_file:
        target_file.write("\n".join(lines))


if __name__ == "__main__":
    export_transcript(sys.argv[1], sys.argv[2])
