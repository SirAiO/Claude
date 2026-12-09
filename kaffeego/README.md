# Kaffeego – Konzeption Werbekampagne

Partnerarbeit, Abgabe als **PDF in Moodle** (Termin: nach Absprache).
Aufgabenstellung: `aufgabe/Konzeption_Kaffeego.pdf`

## Struktur

| Pfad | Zweck |
|---|---|
| `aufgabe/` | Original-Aufgabenstellung, Kundeninformation (PDF), Checkliste (`anforderungen.md`), Fotos eures Briefings (`briefing-fotos/`) |
| `notizen/` | Eigene Arbeitsnotizen je Schwerpunkt (Leitfragen, noch ohne Inhalt) |
| `konzept/index.html`, `konzept/style.css` | Das eigentliche Dokument (A4, Deckblatt + 4 Textseiten) |
| `bilder/` | Logos, Fotos, Personas-Porträts, Grafiken (nur eigene oder lizenzfreie, Quelle notieren) |
| `ki-protokoll.md` | Pflicht-Dokumentation jeder KI-Nutzung |
| `quellen.md` | Alle Quellen, aus denen später das Quellenverzeichnis entsteht |
| `build.mjs` | Erzeugt das PDF und prüft die Seitenzahl |
| `ausgabe/` | Fertiges PDF (`Konzeption_Kaffeego.pdf`) |

## PDF bauen

```bash
npm install          # einmalig (pdf-lib)
node build.mjs
```

Voraussetzung: Node, Playwright mit Chromium (`npm i -D playwright && npx playwright install chromium`, falls noch nicht vorhanden).
Das Skript setzt Deckblatt (`konzept/deckblatt.html`), Inhalt + Quellen (`konzept/inhalt.html`) und die
Kopfzeile (`konzept/kopfzeile.html`, Overlay auf jeder Inhaltsseite) zu `ausgabe/Konzeption_Kaffeego.pdf`
zusammen, zählt die Seiten ab dem ersten Inhaltsblatt und warnt bei mehr als 4 Inhaltsseiten.
Die Quellenseite(n) („A4 - x“ im Figma) stehen immer am Ende; ihre Anzahl ist offen (beliebig viele Quellen, die
Seitenzahl läuft weiter) und zählt nicht zu den 4 Inhaltsseiten.
Bilder zählen laut Aufgabe nicht mit, Bildseiten also separat prüfen.

Hinweis: Änderungen, die ihr im Figma macht, werden **nicht** automatisch ins PDF/Repo übernommen (Wunsch). Der Style Tile (Seite „Style Tile“) ist in `notizen/04-style-tile.md` festgehalten.

Design-Quelle: Figma „Vorlage Style Tile“, Seite „Konzeption (NICHT FERTIG)“. Übernommen sind
Hintergrund `#f1e5cb`, Text `#4d3d2d`, Grün `#c3cea1`, Schriften **Gluten** (Überschriften, Seitenzahl) und
**Inria Sans** (Text), jeweils lokal in `konzept/fonts/` (OFL-Lizenz liegt dabei). Das Flaschenbild `[B1]` ist
laut Figma KI-generiert (siehe `ki-protokoll.md`).

## Arbeitsablauf

1. **Situationsbeschreibung** liegt in `notizen/00-situation.md`, euer Karten-Briefing in `notizen/00b-briefing-karten.md`
   (von euch geprüft und korrigiert).
2. Reihenfolge der Notizen: Situation → Ziele → Zielgruppe → Copy-Strategie. Jedes Kapitel
   baut auf dem vorherigen auf („runde Sache“).
3. Texte dürfen mit KI geschrieben werden (Regel der Lehrkraft). Prompts für Bilder und wichtige Bestandteile sofort in `ki-protokoll.md` (Tabelle B) eintragen.
4. `node build.mjs`, PDF auf A4 ansehen, Rechtschreibung prüfen.

## Bewertungsgewichte (Fokus entsprechend setzen)

Zielgruppen **40 %** · Ziele **25 %** · Copy-Strategie **20 %** · Gesamteindruck **10 %** · Form **5 %**

## Regeln zur KI-Nutzung (aktualisiert nach Rückmeldung der Lehrkraft)

- **Erlaubt:** KI darf die Texte schreiben. Die Prompts der Fließtexte müssen nicht dokumentiert werden.
- **Pflicht:** Für **Bilder** und **wichtige Bestandteile** (bei uns vorsorglich: Personas, Slogan/Kernbotschaft,
  Copy-Strategie-Kern, Grafiken) wird der **vollständige Prompt** dokumentiert, mit Modell + Version, Anbieter, Datum
  (`ki-protokoll.md`, Tabelle B, und Verweis auf der Quellenseite).
- **Weiterhin:** KI-Inhalte sind keine zitierfähige Primärquelle. Zahlen und Fakten mit echten Quellen belegen.
- Die ursprüngliche Aufgabe verbot überwiegendes KI-Schreiben. Die Lockerung stammt aus einer mündlichen/neuen
  Auskunft: **schriftlich bestätigen lassen** (z. B. Moodle-Nachricht), falls die Aufgabenstellung nicht angepasst wird.
