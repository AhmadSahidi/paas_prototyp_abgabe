# PaaS-Prototyp zur Bachelorarbeit

## Beschreibung

Dieser Prototyp entstand im Rahmen der Bachelorarbeit „Vendor Lock-In in PaaS Umgebungen: Eine Untersuchung im Kontext des Sky Computings“.

Die Anwendung dient der Untersuchung von Anbieterabhängigkeiten bei der Übertragung einer Webanwendung zwischen Google App Engine, AWS Elastic Beanstalk und Azure App Service.

## Branches und Tags

| Branch / Tag | Beschreibung |
|---|---|
| `main` | Implementierung für Google App Engine |
| `baseline` (Tag) | Referenzstand für die Übertragungen |
| `aws` | Implementierung für AWS Elastic Beanstalk |
| `azure` | Implementierung für Azure App Service |
| `messung-aws`, `messung-azure` (Tags) | Stände, auf denen die Kennzahlen in Kapitel 6.2 beruhen |
| `lokal` (Tag) | Vorstufe ohne Cloud-Dienste, an der die Smoke-Tests vor der Baseline geprüft wurden (Kapitel 5.1) |

## Dateistruktur

| Datei | Beschreibung |
|---|---|
| `main.py` | Anwendungskern und HTTP-Endpunkte |
| `storage.py` | Adapter für den Datenspeicher |
| `tasks.py` | Adapter für Hintergrundaufgaben |
| `webjob/webjob.py` | Verarbeitung der Hintergrundaufgaben bei Azure |
| `app.yaml`, `.gcloudignore` | Konfiguration für Google App Engine |
| `Procfile` | Startbefehl für AWS Elastic Beanstalk |
| `requirements.txt` | Benötigte Python-Bibliotheken |
| `requirements-dev.txt` | Bibliotheken für die Smoke-Tests |
| `smoke_test.py` | Prüfung der grundlegenden Anwendungsfunktionen |
| `collect_metrics.py` | Erfassung der Kennzahlen zum Übertragungsaufwand |
| `logs_geschwaerzt/` | Terminal- und Plattformprotokolle aller drei Varianten |

## Voraussetzungen

- Python 3.12
- Git
- Anbieterspezifische Python-Bibliotheken
- Cloud-Konto und eingerichtete Ressourcen für die jeweilige Plattform

## Durchführung der Untersuchung

Google App Engine dient als Baseline. Die Übertragungen auf AWS und Azure erfolgen unabhängig voneinander auf Grundlage dieses Referenzstands.

Dieselben sechs Smoke-Tests prüfen die Funktionsabdeckung. Die Änderungen am Quellcode erfasst Git. Die Werte aus Kapitel 6.2 lassen sich so nachrechnen:

```bash
git diff -w --numstat baseline messung-aws
git diff -w --numstat baseline messung-azure
```

## Protokolle

Der Ordner `logs_geschwaerzt/` im Branch `main` enthält die Protokolle, auf die sich die Messungen stützen. Persönliche und kontobezogene Angaben sind durch Platzhalter wie `<KONTO-ID>`, `<IP>` oder `<APP-NAME>` ersetzt.

## Einschränkungen

Die Anwendung dient ausschließlich wissenschaftlichen Untersuchungszwecken und ist nicht für den produktiven Einsatz vorgesehen.

Die ausführliche Beschreibung der Einrichtung, Durchführung, Messungen und Ergebnisse befindet sich in der Bachelorarbeit.
