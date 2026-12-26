"""Small offline scheduler. Due times are Unix seconds, displayed in local time."""
from datetime import datetime, timedelta
import re

EXAMPLE = "Beispiel: Erinnere mich morgen um 9:15 Uhr an den Einkauf."
REL = re.compile(r"in (\d{1,5}) (min(?:ute[n]?)?|std|stunde[n]?) an (.+)", re.I)
CLOCK = re.compile(r"(?:(heute|morgen|übermorgen) )?um (\d{1,2})(?:[:.](\d\d))?(?: uhr)? an (.+)",re.I)


def local_stamp(value):
    stamp = int(value.timestamp())
    if datetime.fromtimestamp(stamp) != value:
        raise ValueError("Diese Ortszeit existiert nicht. Wähle eine andere Uhrzeit.")
    return stamp


def parse(text, now):
    rest = " ".join(text.split())[len("erinnere mich "):].rstrip(".")
    match = REL.fullmatch(rest)
    if match:
        n, unit, title = match.groups()
        due = now + int(n) * (60 if unit.lower().startswith("min") else 3600)
    else:
        match = CLOCK.fullmatch(rest)
        if not match:
            raise ValueError(EXAMPLE)
        day, hour, minute, title = match.groups()
        if int(hour)>23 or int(minute or 0)>59:
            raise ValueError("Ungültige Uhrzeit. " + EXAMPLE)
        offset = {"heute":0, "morgen":1, "übermorgen":2}.get((day or "").lower(),0)
        value = datetime.fromtimestamp(now).replace(hour=int(hour),minute=int(minute or 0),second=0,microsecond=0)
        due = local_stamp(value+timedelta(days=offset))
        if not day and due<=now:
            due=local_stamp(value+timedelta(days=1))
    return validate(due,title,now)


def validate(due,title,now):
    if type(due) is not int or not now < due <= now+366*86400:
        raise ValueError("Wähle einen Zeitpunkt in der Zukunft, höchstens 366 Tage im Voraus.")
    if not 1<=len(title.strip())<=200 or not title.isprintable():
        raise ValueError("Gib einen einzeiligen Text mit bis zu 200 Zeichen ein.")
    return due,title.strip()


def schedule(db,due,title,now):
    due,title=validate(due,title,now)
    with db:
        db.execute("INSERT INTO reminders(due,title) VALUES(?,?)",(due,title))
    return datetime.fromtimestamp(due).strftime("Erinnerung gespeichert für %d.%m.%Y um %H:%M Uhr.\n")+title


def briefing(db,now):
    day=datetime.fromtimestamp(now)
    tasks=db.execute("SELECT id,title FROM tasks WHERE done=0 ORDER BY id").fetchall()
    rows=db.execute("SELECT due,title FROM reminders ORDER BY due,id")
    lines=[day.strftime("Heute, %d.%m.%Y"),"","Heute und überfällig"]
    for due,title in rows:
        date=datetime.fromtimestamp(due)
        if date.date()>day.date():
            break
        label=date.strftime("%H:%M") if due>now else date.strftime("Fällig seit %d.%m. %H:%M")
        lines.append(f"{label}  {title}")
    if len(lines)==3:
        lines.append("Keine Erinnerungen für heute.")
    lines.extend(["",f"Offene Aufgaben ({len(tasks)})"])
    lines.extend(f"{i}. {title}" for i,title in tasks)
    if not tasks:
        lines.append("Alles erledigt, Master.")
    return "\n".join(lines)
