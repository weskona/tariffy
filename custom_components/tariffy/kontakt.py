"""Kontaktdaten eines Vertrags (Vertragsnummer, Kundenportal, Kuendigung, Telefon, Notiz) und ihre Pruefung.

Alles ist freiwillig und nur zur Dokumentation. Die Pruefung gilt im Formular und beim Einlesen einer Sicherung:
eine Sicherung ist eine Datei von aussen und darf keinen Link einschleusen, der kein https ist.
"""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlsplit

from .const import (
    CONF_KUENDIGUNG_EMAIL,
    CONF_KUENDIGUNG_POST,
    CONF_NOTIZ,
    CONF_PORTAL_URL,
    CONF_TELEFON,
    CONF_VERTRAGSNUMMER,
)

# Hoechstlaenge je Feld (Zeichen)
MAX_LAENGE = {
    CONF_VERTRAGSNUMMER: 100,
    CONF_PORTAL_URL: 500,
    CONF_KUENDIGUNG_EMAIL: 200,
    CONF_KUENDIGUNG_POST: 500,
    CONF_TELEFON: 50,
    CONF_NOTIZ: 1000,
}
KONTAKT_FELDER = tuple(MAX_LAENGE)

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def portal_url_ok(value: str) -> bool:
    """Nur ein https-Link mit Rechnernamen, ohne Leerzeichen (kein javascript:, data:, http:)."""
    if not value or len(value) > MAX_LAENGE[CONF_PORTAL_URL] or re.search(r"\s", value):
        return False
    try:
        teile = urlsplit(value)
    except ValueError:
        return False
    return teile.scheme == "https" and bool(teile.hostname)


def email_ok(value: str) -> bool:
    return len(value) <= MAX_LAENGE[CONF_KUENDIGUNG_EMAIL] and bool(_EMAIL.match(value))


def _text(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def kontakt_fehler(user_input: dict[str, Any]) -> dict[str, str]:
    """Fehlercodes (siehe strings.json) fuer ungueltige Kontaktdaten eines Formulars."""
    fehler: dict[str, str] = {}
    for feld, grenze in MAX_LAENGE.items():
        wert = _text(user_input.get(feld))
        if not wert:
            continue
        if len(wert) > grenze:
            fehler[feld] = "kontakt_zu_lang"
        elif feld == CONF_PORTAL_URL and not portal_url_ok(wert):
            fehler[feld] = "portal_url_https"
        elif feld == CONF_KUENDIGUNG_EMAIL and not email_ok(wert):
            fehler[feld] = "email_ungueltig"
    return fehler


def kontakt_bereinigen(daten: dict[str, Any]) -> dict[str, Any]:
    """Kopie der Daten, in der die Kontaktfelder getrimmt und leere entfernt sind (andere Felder unveraendert)."""
    ergebnis = dict(daten)
    for feld in KONTAKT_FELDER:
        if feld not in ergebnis:
            continue
        wert = _text(ergebnis[feld])
        if wert:
            ergebnis[feld] = wert
        else:
            del ergebnis[feld]
    return ergebnis


def kontakt_pruefen_import(daten: dict[str, Any]) -> dict[str, Any]:
    """Fuer eine Sicherung: ungueltige Kontaktfelder werden verworfen, der Rest des Vertrags bleibt."""
    ergebnis = kontakt_bereinigen(daten)
    for feld in kontakt_fehler(ergebnis):
        del ergebnis[feld]
    return ergebnis
