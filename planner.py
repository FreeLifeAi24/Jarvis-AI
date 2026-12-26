"""Plan German task requests with local rules or an optional model."""
import json
import re

RULES = (
    (r"(?:zeige? (?:mir )?(?:alle )?)?(?:offene aufgaben|liste)", "liste"),
    (r"(?:zeige? (?:mir )?)?alle(?: aufgaben)?", "alle"),
    (r"(?:suche? (?:nach )?|finde )(.+)", "suche"),
    (r"(?:erinnere mich an |notiere |merke dir |erstelle (?:eine )?aufgabe:? |\+ )(.+)", "+"),
    (r"(?:erledige |fertig |markiere )(?:aufgabe )?(\d+)(?: als erledigt)?", "fertig"),
    (r"(?:öffne |offen |reaktiviere )(?:aufgabe )?(\d+)(?: wieder)?", "offen"),
)
PROMPT = """Wähle passende Werkzeuge für den Auftrag. Antworte nur mit einer JSON-Liste
von 1 bis 10 Zeichenketten. Erlaubt sind "+ Titel", "liste", "alle", "suche Text",
"fertig 3", "offen 3". Verwende nur explizit genannte Aufgabennummern.
Wenn unmöglich, antworte mit []. Beispiel: ["+ Milch kaufen", "liste"].
Auftrag: """


def plan(text, ask=None):
    if not text or len(text) > 2000:
        raise ValueError
    if ask is None:
        steps = []
        for part in re.split(r"\s*(?:;|\bund dann\b|\bdanach\b)\s*", text, flags=re.I):
            for pattern, op in RULES:
                match = re.fullmatch(pattern, part.strip(), re.I)
                if match:
                    steps.append(op + (" " + match[1] if match.groups() else ""))
                    break
            else:
                raise ValueError
    else:
        steps = json.loads(ask(PROMPT + json.dumps(text, ensure_ascii=False)))
    if not isinstance(steps, list) or not 1 <= len(steps) <= 10:
        raise ValueError
    result = []
    for step in steps:
        if not isinstance(step, str) or not step.isprintable():
            raise ValueError
        step = step.strip()
        op, _, arg = step.partition(" ")
        arg = arg.strip()
        if op in ("fertig", "offen"):
            if not re.fullmatch(r"[1-9][0-9]{0,17}", arg) or not re.search(rf"\b{arg}\b", text):
                raise ValueError
        elif op in ("+", "suche"):
            if not 1 <= len(arg) <= 300:
                raise ValueError
        elif op not in ("liste", "alle") or arg:
            raise ValueError
        result.append((op, arg))
    return result


def workflow(db, op, arg, handle, ask):
    # Pending plans belong to this connection only. Never persist user prompts.
    db.execute("CREATE TEMP TABLE IF NOT EXISTS pending (steps TEXT)")
    if op in ("auftrag", "ki-auftrag", "abbrechen"):
        with db:
            db.execute("DELETE FROM pending")
        if op == "abbrechen":
            return "Vorschau verworfen."
        steps = plan(arg, ask if op == "ki-auftrag" else None)
        preview = []
        for tool, value in steps:
            line = (tool + " " + value).strip()
            if tool in ("fertig", "offen"):
                row = db.execute("SELECT title FROM tasks WHERE id=?", (value,)).fetchone()
                if not row:
                    return f"Aufgabe {value} fehlt. Kein Plan gespeichert."
                line += "  (" + row[0] + ")"
            preview.append(f"{len(preview)+1}. {line}")
        with db:
            db.execute("INSERT INTO pending VALUES (?)", (json.dumps(steps),))
        return "Vorschau\n" + "\n".join(preview) + "\nWeiter mit ausführen oder abbrechen."
    if arg:
        return "Tippe ausführen ohne Zusatz."
    with db:
        row = db.execute("SELECT steps FROM pending").fetchone()
        if not row:
            return "Keine Vorschau vorhanden."
        db.execute("DELETE FROM pending")
        output = []
        for tool, value in json.loads(row[0]):
            if tool in ("fertig", "offen") and not db.execute(
                    "SELECT 1 FROM tasks WHERE id=?", (value,)).fetchone():
                raise ValueError
            output.append(handle(db, (tool + " " + value).strip()))
    return "\n".join(output)
