"""Sammelt die Kennzahlen einer Migration und schreibt sie in einen Markdown-Bericht.

Aufruf (im Ordner prototyp, unter Windows und Linux gleich):
    python collect_metrics.py --von baseline --nach aws --plattform "AWS Elastic Beanstalk"
    python collect_metrics.py --von baseline --nach aws --plattform "AWS Elastic Beanstalk" --url https://...

--von    Git-Referenz des Ausgangsstands (z. B. Tag "baseline" oder "lokal")
--nach   Git-Referenz des Zielstands (z. B. Branch "aws")
--url    optional: Adresse des Deployments, dann laufen die Smoke-Tests dagegen
"""
import argparse
import datetime
import os
import platform
import re
import shutil
import subprocess
import sys

# Dateien, die als Konfiguration bzw. Deployment gezählt werden (bei Bedarf ergänzen)
KONFIG_MUSTER = [
    r"^app\.yaml$", r"^\.gcloudignore$", r"^Procfile$", r"^\.ebextensions/", r"^\.platform/",
    r"^\.ebignore$", r"^startup\.sh$", r"^\.deployment$", r"^web\.config$", r"\.bicep$",
    r"^requirements\.txt$",
]
# Anbieterspezifische Pakete bzw. Importe
ANBIETER_MUSTER = r"(google|boto3|botocore|aws|azure)"
KERN = {"main.py"}
ADAPTER = {"storage.py", "tasks.py"}


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def kategorie(pfad):
    name = pfad.split("/")[-1]
    if pfad in KERN:
        return "Anwendungskern"
    if pfad in ADAPTER:
        return "Adapter"
    if any(re.search(m, pfad) for m in KONFIG_MUSTER):
        return "Konfiguration/Deployment"
    if name.startswith("test") or name.endswith("_test.py"):
        return "Tests"
    return "Sonstiges"


def dateien_im_stand(ref):
    return [p for p in git("ls-tree", "-r", "--name-only", ref).splitlines() if p]


def anbieter_pakete(ref):
    try:
        inhalt = git("show", f"{ref}:requirements.txt")
    except subprocess.CalledProcessError:
        return []
    pakete = [z.strip() for z in inhalt.splitlines() if z.strip() and not z.startswith("#")]
    return [p for p in pakete if re.search(ANBIETER_MUSTER, p, re.I)]


def anbieter_importe(ref):
    treffer = []
    for pfad in dateien_im_stand(ref):
        if not pfad.endswith(".py") or pfad == "collect_metrics.py":
            continue
        for nr, zeile in enumerate(git("show", f"{ref}:{pfad}").splitlines(), 1):
            z = zeile.strip()
            if (z.startswith("import ") or z.startswith("from ")) and re.search(ANBIETER_MUSTER, z, re.I):
                treffer.append(f"{pfad}:{nr}: {z}")
    return treffer


def zeilen_gesamt(ref):
    summe = 0
    for pfad in dateien_im_stand(ref):
        if pfad.endswith(".py") and kategorie(pfad) in ("Anwendungskern", "Adapter", "Sonstiges") \
                and pfad != "collect_metrics.py":
            summe += len(git("show", f"{ref}:{pfad}").splitlines())
    return summe


def werkzeug_version(befehl):
    pfad = shutil.which(befehl)
    if not pfad:
        return "nicht installiert"
    try:
        aus = subprocess.run([pfad, "--version"], capture_output=True, text=True, timeout=60)
        return (aus.stdout or aus.stderr).strip().splitlines()[0]
    except Exception as e:  # nur Information, kein Abbruch
        return f"Fehler: {e}"


def smoke_tests(url):
    env = dict(os.environ, BASE_URL=url)
    aus = subprocess.run([sys.executable, "-m", "pytest", "-q", "smoke_test.py"],
                         capture_output=True, text=True, env=env)
    letzte = [z for z in aus.stdout.strip().splitlines() if z.strip()]
    return letzte[-1] if letzte else aus.stderr.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--von", required=True)
    ap.add_argument("--nach", required=True)
    ap.add_argument("--plattform", required=True)
    ap.add_argument("--url")
    a = ap.parse_args()

    numstat = [z.split("\t") for z in git("diff", "--numstat", a.von, a.nach).splitlines() if z]
    zeilen = []
    for plus, minus, pfad in numstat:
        if pfad == "collect_metrics.py":
            continue
        plus = int(plus) if plus.isdigit() else 0
        minus = int(minus) if minus.isdigit() else 0
        zeilen.append((pfad, kategorie(pfad), plus, minus))

    gesamt_von = zeilen_gesamt(a.von)
    geaendert_py = sum(p + m for pfad, k, p, m in zeilen if pfad.endswith(".py") and k != "Tests")
    kern_geaendert = any(k == "Anwendungskern" for _, k, _, _ in zeilen)
    konfig_dateien = [p for p in dateien_im_stand(a.nach) if kategorie(p) == "Konfiguration/Deployment"]

    out = []
    out.append(f"# Messbericht: {a.plattform}\n")
    out.append(f"- Erstellt: {datetime.datetime.now():%Y-%m-%d %H:%M}")
    out.append(f"- Vergleich: `{a.von}` -> `{a.nach}` (Commit {git('rev-parse', '--short', a.nach).strip()})")
    out.append(f"- Rechner: {platform.system()} {platform.release()}, Python {platform.python_version()}")
    for w in ("git", "gcloud", "aws", "eb", "az"):
        out.append(f"- {w}: {werkzeug_version(w)}")

    out.append("\n## Geänderte Dateien\n")
    out.append("| Datei | Kategorie | + Zeilen | - Zeilen |")
    out.append("|---|---|---|---|")
    for pfad, kat, p, m in zeilen:
        out.append(f"| {pfad} | {kat} | {p} | {m} |")
    out.append(f"\n- Geänderte Dateien: {len(zeilen)}")
    out.append(f"- Python-Zeilen im Ausgangsstand (ohne Tests): {gesamt_von}")
    out.append(f"- Geänderte Python-Zeilen ohne Tests (hinzugefügt + entfernt): {geaendert_py}")
    if gesamt_von:
        out.append(f"- Anteil geänderter Python-Zeilen: {100 * geaendert_py / gesamt_von:.1f} % "
                   "(kann über 100 % liegen, wenn mehr hinzukommt als vorher da war)")
    out.append(f"- Anwendungskern (main.py) geändert: {'ja' if kern_geaendert else 'nein'}")

    out.append("\n## Konfigurations- und Deployment-Dateien im Zielstand\n")
    out += [f"- {p}" for p in konfig_dateien] or ["- keine"]

    out.append("\n## Anbieterspezifische Abhängigkeiten\n")
    out.append(f"- Pakete in requirements.txt ({a.von}): {', '.join(anbieter_pakete(a.von)) or 'keine'}")
    out.append(f"- Pakete in requirements.txt ({a.nach}): {', '.join(anbieter_pakete(a.nach)) or 'keine'}")
    out.append("- Importe im Zielstand:")
    out += [f"  - `{t}`" for t in anbieter_importe(a.nach)] or ["  - keine"]

    if a.url:
        out.append("\n## Smoke-Tests\n")
        out.append(f"- Ziel: {a.url}")
        out.append(f"- Ergebnis: {smoke_tests(a.url)}")

    out.append("\n## Von Hand ergänzen\n")
    out.append("- Manuelle Deployment-Schritte (Anzahl, siehe Transcript):")
    out.append("- Was war anders als erwartet:")
    out.append("- Welche Funktion fehlte oder brauchte einen anderen Mechanismus:")
    out.append("- Entscheidungen und Begründung:")
    out.append("- Genutzte Dokumentation (Link + Abrufdatum):")
    out.append("- Screenshots (Dateinamen):")

    datei = f"bericht_{a.nach}.md"
    with open(datei, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"Bericht geschrieben: {datei}")


if __name__ == "__main__":
    main()
