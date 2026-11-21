# Flos Testranking

Inoffizielle Auswertung der Produkttests von TikTok `@florganized` (Waschmittel, Spültabs, Reiniger).
Die Noten sind Flos eigene Wertung (0 bis 10), keine Tests dieser Seite. Bei jedem Produkt sind die Videos verlinkt.

## Ansehen
`index.html` und `data.json` (bzw. `data.js`) im selben Ordner lassen. Per Doppelklick geht es über `data.js`,
über einen lokalen Server (`python3 -m http.server`) über `data.json`.

## Abdeckung
402 von 945 Videos sind ausgewertet: alle seit Dezember 2024 sowie ältere Videos mit Bezug zu Tests oder Produkten.
Nicht ausgewertet sind ältere Restock-, Organizing- und Koch-Clips (2021 bis 2024).

## Wie die Daten entstanden sind
1. Videoliste und Audio mit `yt-dlp` (`pipeline/download.py`). Für das Audio wird die Tonspur des Videos selbst genutzt, nicht der separate TikTok-Sound.
2. Transkription mit `faster-whisper` (Modell `small`, Deutsch) in `pipeline/transcribe.py`. Zusätzlich werden die letzten 30 Sekunden ohne Sprachfilter erneut transkribiert, wenn im Haupttext keine Note erkennbar ist.
3. Auswertung der Transkripte zu Produkt, Kategorie, Note, Fazit und Zitat nach `pipeline/EXTRACT_PROMPT.md`.
4. Stumme Videos (nur Musik): Text im Bild per OCR (`pipeline/visual.py`, `frameocr.py`, `endcard.py`). So wurden zwei weitere Noten gefunden (Domol Colorwaschpulver, Denkmit Pro Climate Color, jeweils 4/10).
5. Zusammenführen mehrfach getesteter Produkte in `pipeline/merge.py` (mit `pipeline/merge_map.json`).

`analysis/` enthält die Rohdaten: `transcripts.json`, `extraction.json`, `all_videos.json`.

## Grenzen
- Transkripte sind automatisch und verhören Produktnamen. Im Zweifel gilt das Video.
- Videos ohne gesprochene Bewertung (nur Musik oder Text im Bild) haben keine Note.
- Noten mit ≈ sind aus dem Zusammenhang erschlossen.
- Rückblick-Videos ("Shop or Drop") zählen nur, wenn es zum Produkt kein eigenes Testvideo gibt.
