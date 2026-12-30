"""Konstanten für die Tariffy-Integration."""

from __future__ import annotations

from homeassistant.const import Platform

DOMAIN = "tariffy"
PLATFORMS = [Platform.SENSOR, Platform.BUTTON]

# Allgemeine Schlüssel
CONF_SPARTE = "sparte"
CONF_ANBIETER = "anbieter"
CONF_KUNDENNUMMER = "kundennummer"
CONF_TARIF = "tarif"
CONF_BEGINN = "beginn"
CONF_ENDE = "ende"

# Kosten
CONF_ARBEITSPREIS = "arbeitspreis"
CONF_GRUNDPREIS = "grundpreis"
CONF_ABSCHLAG = "abschlag"
# Strom ohne Abschlag: der Anbieter bucht jeden Monat genau den Verbrauch ab (z. B. Tibber,
# Rabot, Octopus). Dann gibt es weder Abschlag noch Guthaben/Nachzahlung, dafuer die Kosten
# des laufenden Monats und eine Prognose der Monatsrechnung.
CONF_OHNE_ABSCHLAG = "ohne_abschlag"

# Energie-spezifisch (Strom/Gas)
CONF_JAHRESVERBRAUCH = "jahresverbrauch"
CONF_GAS_EINHEIT = "gas_einheit"
CONF_ZAEHLERNUMMER = "zaehlernummer"
CONF_MARKTLOKATION = "marktlokation"
CONF_PREISGARANTIE = "preisgarantie"
CONF_BONUS = "bonus"
CONF_OEKOSTROM = "oekostrom"
# Kontaktdaten und Unterlagen (alle Sparten, freiwillig, nur zur Dokumentation; siehe kontakt.py)
CONF_VERTRAGSNUMMER = "vertragsnummer"
CONF_PORTAL_URL = "portal_url"
CONF_KUENDIGUNG_EMAIL = "kuendigung_email"
CONF_KUENDIGUNG_POST = "kuendigung_post"
CONF_TELEFON = "telefon"
CONF_NOTIZ = "notiz"
# Zweitarif (HT/NT): Jahresverbrauch je Tarif; CONF_JAHRESVERBRAUCH bleibt der Gesamtwert
CONF_JAHRESVERBRAUCH_HT = "jahresverbrauch_ht"
CONF_JAHRESVERBRAUCH_NT = "jahresverbrauch_nt"

# Gas-spezifisch
CONF_BRENNWERT = "brennwert"
CONF_ZUSTANDSZAHL = "zustandszahl"

# Wasser-spezifisch
CONF_ARBEITSPREIS_ABWASSER = "arbeitspreis_abwasser"
CONF_ABWASSER_TYP = "abwasser_typ"
CONF_WASSER_EINHEIT = "wasser_einheit"

# Abwasser-Berechnungstypen
ABWASSER_TYP_PREIS = "price_per_unit"    # fixer Preis pro Einheit (DE/AT/CH)
ABWASSER_TYP_PROZENT = "percentage"      # % des Frischwasserpreises (US/UK/AU)
ABWASSER_TYP_PAUSCHAL = "flat_rate"      # Pauschal pro Monat (FR/BE)
ABWASSER_TYPEN = [ABWASSER_TYP_PREIS, ABWASSER_TYP_PROZENT, ABWASSER_TYP_PAUSCHAL]

# Tiered / gestaffelte Preise (Strom, Gas, Wasser)
CONF_TIERED = "tiered"                   # aktiviert Staffelpreise
CONF_TIER_LIMITS = "tier_limits"         # Liste von Obergrenzen je Block [5, 10, 20]
CONF_TIER_PRICES = "tier_prices"         # Liste von Preisen je Block [0.5, 0.8, 1.2]
MAX_TIERS = 5                            # max. Anzahl Blöcke

# Tag/Nacht-Tarif (Time-of-Use)
CONF_ARBEITSPREIS_NACHT = "arbeitspreis_nacht"
CONF_JAHRESVERBRAUCH_NACHT = "jahresverbrauch_nacht"
CONF_JAHRESVERBRAUCH_TAG = "jahresverbrauch_tag"

# Länder mit Tag/Nacht-Tarifen (Economy 7, TOU)
LAENDER_TAG_NACHT = {"GB", "US", "CA", "AU", "NZ", "IE"}

# Länder mit gestaffelten Preisen (Tiered)
LAENDER_TIERED = {"US", "CA", "AU", "NZ", "ES", "PT", "IT", "GR", "IL", "IN", "BR", "MX", "ZA", "CN", "JP", "KR"}

# Länder mit Abwasser als % (water sewerage percentage)
LAENDER_ABWASSER_PROZENT = {"US", "CA", "AU", "NZ", "GB", "IE"}

# Länder mit Abwasser-Pauschale
LAENDER_ABWASSER_PAUSCHAL = {"FR", "BE", "LU"}

# Echte Verbrauchsmessung
CONF_VERBRAUCH_SENSOR = "verbrauch_sensor"
CONF_VERBRAUCH_LETZTE_LAUFZEIT = "verbrauch_letzte_laufzeit"
CONF_VERBRAUCH_LETZTE_LAUFZEIT_MONATE = "verbrauch_letzte_laufzeit_monate"
# Optionaler manueller Fallback/Override fuer den Zaehlerstand bei
# Vertragsbeginn -- deckt den Fall ab, dass die Recorder-Statistik des
# verbrauch_sensor nicht bis zum Vertragsbeginn zurueckreicht (z.B. weil der
# Sensor zwischenzeitlich umbenannt oder neu angelegt wurde). Bewusst NICHT
# in BASIS_FELDER, da ein Vertragswechsel ein neues Beginn-Datum hat, fuer
# das die automatische Erkennung normalerweise funktioniert.
CONF_VERBRAUCH_START_WERT = "verbrauch_start_wert"

# Versicherung (nur Sparte "insurance"): Art der Versicherung und, fuer eine
# Kfz-Versicherung, Kennzeichen, Kilometerstand bei Vertragsbeginn und die
# vereinbarten Kilometer pro Jahr. Nur zur Dokumentation, es wird nichts
# berechnet. Das Kennzeichen gilt wie die Kundennummer als persoenlich.
# Hauskosten (Issue 121): Abfallgebuehren, Strassenreinigung, Niederschlagswasser usw. Ein Pauschalvertrag wie
# jeder andere (zaehlt in den Summen mit); dazu die freiwillige "Art" aus einer festen Liste oder frei getippt.
SPARTE_HAUSKOSTEN = "hauskosten"
CONF_HAUSKOSTENART = "hauskostenart"
HAUSKOSTENARTEN = [
    "waste",
    "street_cleaning",
    "rainwater",
    "property_tax",
    "chimney_sweep",
    "winter_service",
    "caretaker",
]
SPARTE_INSURANCE = "insurance"
CONF_VERSICHERUNGSART = "versicherungsart"
CONF_KENNZEICHEN = "kennzeichen"
CONF_KM_START = "km_start"
CONF_KM_PRO_JAHR = "km_pro_jahr"
# Kfz-Versicherung (Issue 189): Schadenfreiheitsklassen, Kasko und Selbstbeteiligung, nur zur Dokumentation
CONF_SF_HAFTPFLICHT = "sf_haftpflicht"
CONF_SF_KASKO = "sf_kasko"
CONF_KASKO = "kasko"
CONF_SB_TEILKASKO = "sb_teilkasko"
CONF_SB_VOLLKASKO = "sb_vollkasko"
KASKO_ARTEN = ["none", "partial", "full"]
KFZ_FELDER = (CONF_SF_HAFTPFLICHT, CONF_KASKO, CONF_SF_KASKO, CONF_SB_TEILKASKO, CONF_SB_VOLLKASKO)
VERSICHERUNGSART_KFZ = "car"
VERSICHERUNGSARTEN = [
    VERSICHERUNGSART_KFZ,
    "house",
    "household",
    "liability",
    "health",
    "life",
    "legal",
    "accident",
    "other",
]

# Eigenes Icon eines Vertrags (mdi:...): gilt im Panel und fuer die Sensoren des Vertrags
CONF_ICON = "icon"
# Optional: Name einer Gruppe; Vertraege mit demselben Namen werden im Panel (Tab Kosten) zusammengerechnet.
CONF_GRUPPE = "gruppe"

# Leasing (Sparte "leasing"): ein Pauschalvertrag (Rate, Beginn, Ende) mit Kilometern. Der Kilometerstand
# kommt aus einem Sensor oder wird von Hand eingetragen; die erlaubten Kilometer ergeben sich aus
# km_pro_jahr (mit Laufzeit) oder aus dem Gesamtwert. Mehr-/Minderkilometer ausserhalb der Toleranz
# werden mit den Preisen je Kilometer zu einer erwarteten Nach- bzw. Gutschrift hochgerechnet.
SPARTE_LEASING = "leasing"
CONF_KM_SENSOR = "km_sensor"
CONF_KM_AKTUELL = "km_aktuell"
CONF_KM_GESAMT = "km_gesamt"
CONF_KM_TOL_OBEN = "km_toleranz_oben"
CONF_KM_TOL_UNTEN = "km_toleranz_unten"
CONF_PREIS_MEHRKM = "preis_mehrkm"
CONF_PREIS_MINDERKM = "preis_minderkm"

# Einspeisung (Sparte "feed_in", Issue 200): der Netzbetreiber verguetet die ins Netz eingespeiste Menge (kWh) mit einem
# festen Satz, ueber die Laufzeit der Festschreibung (oft 20 Jahre). Abgerechnet wird je Abrechnungsjahr (Kalenderjahr
# oder Vertragsjahr); das Jahr wechselt im selben Vertrag, das fertige Jahr kommt automatisch in die Historie.
# Vorzeichen: Verguetung = +, Messstellenbetrieb = -, Saldo = Verguetung - Messstelle - ausgezahlte Abschlaege
# (+ = ich bekomme noch Geld, - = ich muss zahlen).
SPARTE_FEED_IN = "feed_in"
CONF_EINSPEISE_SENSOR = "einspeise_sensor"  # Zaehler der eingespeisten Energie (kWh)
CONF_EINSPEISE_START_WERT = "einspeise_start_wert"  # Zaehlerstand zum Vertragsbeginn (optional)
CONF_VERGUETUNG = "verguetung"  # Satz 1 in Waehrung je kWh
CONF_VERGUETUNG_SENSOR = "verguetung_sensor"  # Satz live aus einer Entitaet (hat Vorrang, wenn gueltig)
CONF_VERGUETUNG_2 = "verguetung_2"  # Satz 2 (ueber der Grenze)
CONF_ANLAGE_KWP = "anlage_kwp"
CONF_STUFE_GRENZE_KWP = "stufe_grenze_kwp"
CONF_MESSSTELLE_TAG = "messstelle_tag"  # Messstellenbetrieb je Tag
CONF_ABRECHNUNGSJAHR = "abrechnungsjahr"
ABRECHNUNG_KALENDERJAHR = "kalenderjahr"
ABRECHNUNG_VERTRAGSJAHR = "vertragsjahr"
ABRECHNUNGSJAHRE = [ABRECHNUNG_KALENDERJAHR, ABRECHNUNG_VERTRAGSJAHR]
# EEG-Saetze liegen bei wenigen Cent; alles ueber dieser Grenze (je kWh) ist ein Fehler (Cent/Euro verwechselt)
VERGUETUNG_MAX = 1.0
# interner Zustand: der letzte gueltige Wert des Satz-Sensors (bleibt beim Bearbeiten erhalten)
CONF_VERGUETUNG_LETZTER = "_verguetung_letzter"
# interner Zustand: ab diesem Tag verfolgt Tariffy die Einspeisung; Jahre davor werden nicht nachgebucht
CONF_EINSPEISUNG_AB = "_einspeisung_ab"
# Jahresablesungen der Einspeisung: Liste von {"jahr": Beginn des Abrechnungsjahres, "datum": Ablesetag, "stand": kWh}
CONF_JAHRESABLESUNGEN = "jahresablesungen"
ABLESUNGEN_MAX = 50
STUFE_GRENZE_STANDARD = 10.0

# Einspeiseverguetung (nur Strom)
CONF_EINSPEISEVERGUETUNG = "einspeiseverguetung"

# Zweizaehlertarif (Hoch-/Niedertarif, zwei echte Zaehler-Register) --
# eigene Sparte "electricity_ht_nt" statt Zusatzfelder auf "electricity",
# da die Kombination aus zweitem Arbeitspreis + zweitem Verbrauchssensor +
# eigener Kosten-Aufschluesselung eigene Sensoren braucht (siehe sensor.py).
# Die vorhandenen CONF_ARBEITSPREIS/CONF_VERBRAUCH_SENSOR/CONF_ZAEHLERNUMMER
# werden dabei implizit als Hochtarif-Register weiterverwendet.
SPARTE_ELECTRICITY = "electricity"
SPARTE_ELECTRICITY_HT_NT = "electricity_ht_nt"
CONF_ARBEITSPREIS_NT = "arbeitspreis_nt"
CONF_VERBRAUCH_SENSOR_NT = "verbrauch_sensor_nt"
CONF_ZAEHLERNUMMER_NT = "zaehlernummer_nt"
# Analog CONF_VERBRAUCH_START_WERT, aber fuer das Niedertarif-Register --
# aus demselben Grund bewusst NICHT in BASIS_FELDER.
CONF_VERBRAUCH_START_WERT_NT = "verbrauch_start_wert_nt"

# Feed-in tariff: available worldwide, no country restriction

# Dynamischer Tarif (Boersen-/Spotpreis, z.B. Tibber, aWATTar, Nordpool):
# statt eines festen Arbeitspreises wird ein externer HA-Sensor referenziert,
# der den aktuellen Spotpreis liefert, plus ein optionaler fester Aufschlag.
CONF_ARBEITSPREIS_SENSOR = "arbeitspreis_sensor"
CONF_ARBEITSPREIS_AUFSCHLAG = "arbeitspreis_aufschlag"
# Kosten-Statistik des Anbieters (z. B. Tibber: tibber:energy_totalcost_...), Summe in Waehrung je Stunde
CONF_KOSTEN_STATISTIK = "kosten_statistik"

ENERGIE_SPARTEN = ("electricity", "gas", SPARTE_ELECTRICITY_HT_NT)
GAS_SPARTE = "gas"
WASSER_SPARTE = "water"
ENERGIE_SPARTEN_MIT_WASSER = ("strom", "gas", "wasser")

# Kündigungs-Erinnerung
CONF_ERINNERUNG_MONATE = "erinnerung_monate"
# Optional, in Monaten: Kuendigungsfrist (die Erinnerung bezieht sich dann auf den letzten
# Kuendigungstag statt auf das Vertragsende) und Mindestvertragslaufzeit (nur Anzeige).
CONF_KUENDIGUNGSFRIST = "kuendigungsfrist"
# Optional: Kuendigungsfrist zusaetzlich in Tagen (zu den Monaten addiert), eigener Titel/Text der
# Erinnerung (Platzhalter [vertrag], [ende], [kuendigung_bis]) und Uhrzeit, ab der sie kommt.
CONF_KUENDIGUNGSFRIST_TAGE = "kuendigungsfrist_tage"
CONF_ERINNERUNG_TITEL = "erinnerung_titel"
CONF_ERINNERUNG_TEXT = "erinnerung_text"
CONF_ERINNERUNG_UHRZEIT = "erinnerung_uhrzeit"

# PV-Autarkie in der Prognose (nur Strom, optional, standardmaessig aus): der Gesamtverbrauch des Hauses
# (und beim Zweizaehlertarif der des Niedertarifs) ergibt mit dem Bezugssensor des Vertrags die Autarkie je Monat.
CONF_PV_AUTARKIE = "pv_autarkie"
# Prognose-Methode (Issue 155, Strom und Gas, optional): "linear" (wie bisher, Standard) oder "historie" (der Rest der
# Laufzeit aus demselben Zeitraum des Vorjahres, siehe forecast.py). Fehlt der Schluessel, gilt linear.
CONF_PROGNOSE_METHODE = "prognose_methode"
PROGNOSE_LINEAR = "linear"
PROGNOSE_HISTORIE = "historie"
PROGNOSE_HISTORIE_2 = "historie_2"  # Mittel der letzten zwei Jahre
PROGNOSE_HISTORIE_3 = "historie_3"  # Mittel der letzten drei Jahre
PROGNOSE_PROFIL = "profil"  # Jahresverbrauch verteilt auf zwoelf Monatsanteile
CONF_PROGNOSE_PROFIL = "prognose_profil"  # eigene zwoelf Monatsanteile (Text)
CONF_PREIS_AENDERUNG_DATUM = "preis_aenderung_datum"  # Preisaenderung innerhalb der Laufzeit: ab diesem Tag
CONF_ARBEITSPREIS_NEU = "arbeitspreis_neu"  # ... gilt dieser Arbeitspreis
CONF_GESAMTVERBRAUCH_SENSOR = "gesamtverbrauch_sensor"
CONF_GESAMTVERBRAUCH_SENSOR_NT = "gesamtverbrauch_sensor_nt"
# Variante 2: Sensor mit dem Autarkiegrad in % (Monatsmittel der Statistik); Variante 3: manuelle Werte in %
CONF_AUTARKIE_SENSOR = "autarkie_sensor"
CONF_AUTARKIE_MANUELL = "autarkie_manuell"
CONF_MINDESTLAUFZEIT = "mindestlaufzeit"
CONF_NOTIFY_TARGET = "notify_target"
ERINNERUNG_OPTIONS = ["0", "1", "2", "3", "4"]

# Interne Statusflags
CONF_KUENDIGUNG_BESTAETIGT = "_kuendigung_bestaetigt"
CONF_NOTIFY_GESENDET = "_notify_gesendet"

NOTIFY_ID_PREFIX = "tariffy_kuendigung_"

# Sparten, die nach Verbrauch abgerechnet werden (wie im Panel); alles andere ist eine Pauschale.
METERED_SPARTEN = frozenset({"electricity", "electricity_ht_nt", "gas", "water"})

# Zahlweise bei Pauschalvertraegen (Versicherung usw.): der Betrag pro Zahlung wird in einen
# Monatsbetrag umgerechnet; `abschlag` bleibt immer der Betrag pro Monat.
CONF_ZAHLWEISE = "zahlweise"
ZAHLWEISE_MONATE = {"monthly": 1, "quarterly": 3, "halfyearly": 6, "yearly": 12}
DEFAULT_ZAHLWEISE = "monthly"
# Datum der ersten Abbuchung bei nicht monatlicher Zahlweise (leer = am Vertragsbeginn)
CONF_ERSTE_ZAHLUNG = "erste_zahlung"

# Vertragshistorie: beim Tarifwechsel wird die alte Laufzeit als Eintrag in
# `_historie` gesichert (die Vertragsdaten werden dabei ueberschrieben); ein
# abgelaufener Vertrag ohne Folgevertrag kann archiviert werden (`_archiviert`
# = Datum). Beides sind interne Schluessel: kein neuer Sensor, keine neue
# Entitaet, und beim Bearbeiten (Neu konfigurieren) bleiben sie erhalten.
CONF_HISTORIE = "_historie"
CONF_ARCHIVIERT = "_archiviert"
HISTORIE_MAX = 50

# Einmalposten pro Vertrag (interner Schluessel, kein neuer Sensor): Liste aus
# {bezeichnung, betrag, datum}; positiv = Gutschrift/Bonus, negativ = Rechnung/Honorar.
CONF_EINMALPOSTEN = "_einmalposten"
# Folgevertrag: den Saldo (Guthaben/Nachzahlung) der Vorlaufzeit als Einmalposten "Uebertrag" mitnehmen.
# Gespeichert wird nur die Option next_saldo_uebernehmen; der Posten traegt das Kennzeichen "uebertrag".
CONF_SALDO_UEBERNEHMEN = "saldo_uebernehmen"
UEBERTRAG_KENNZEICHEN = "uebertrag"
EINMALPOSTEN_MAX = 50

# Steuer-Helfer (Issue 225): Tariffy rechnet keine Steuerregeln, es sammelt nur, was der Nutzer eintraegt.
# Einmalposten koennen optional `thema`, `absetzbar` (+ `absetzbar_art` "betrag"/"prozent") und `beleg` tragen;
# ein Vertrag kann mit `_steuer` = {"thema": ..., "prozent": ...} (Prozent der im Kalenderjahr gezahlten Betraege)
# markiert werden. Interner Schluessel, kein Sensor, kein Attribut; beides geht nur an Administratoren.
CONF_STEUER = "_steuer"
STEUER_THEMA_MAX = 60
STEUER_BELEG_MAX = 120
STEUER_POSTEN_FELDER = ("thema", "absetzbar", "absetzbar_art", "beleg")

# Abschlagsverlauf: hat der Versorger den Abschlag selbst geaendert, traegt man hier ein, was wann gezahlt
# wurde. Liste von {"ab": Datum, "betrag": Monatsbetrag}; der Betrag gilt ab diesem Tag, bis der naechste
# Eintrag beginnt; der letzte Eintrag ist der aktuelle Abschlag. Ohne Liste bleibt alles wie bisher.
CONF_ABSCHLAG_VERLAUF = "_abschlag_verlauf"
ABSCHLAG_VERLAUF_MAX = 60

# Preisverlauf (Stufe 1: wird nur festgehalten und angezeigt, keine Rechnung nutzt ihn): Liste von
# {"ab": Datum, <Preisfeld>: Preis, ...}. Der Preis gilt ab diesem Tag; fehlt ein Feld, bleibt dessen Preis
# unveraendert. Vergangene und kuenftige Tage sind erlaubt (angekuendigte Preisaenderung). Ohne Liste bleibt alles
# wie bisher. Der aktuelle Preis steht weiter im Vertrag (arbeitspreis, grundpreis ...).
CONF_PREISVERLAUF = "_preisverlauf"
PREISVERLAUF_MAX = 40
PREISVERLAUF_FELDER = {
    "electricity": ("arbeitspreis", "grundpreis"),
    "electricity_ht_nt": ("arbeitspreis", "arbeitspreis_nt", "grundpreis"),
    "gas": ("arbeitspreis", "grundpreis"),
    "water": ("arbeitspreis", "arbeitspreis_abwasser", "grundpreis"),
}

# Geplante Aenderung des Abschlags (interner Schluessel): {"ab": Datum in der Zukunft, "betrag": Monatsbetrag}.
# Am Stichtag uebernimmt der Coordinator sie in den Vertrag (Abschlag oder Verlauf, rueckwirkend ab dem Stichtag);
# davor aendert sich nichts. Ohne Eintrag bleibt alles wie bisher.
CONF_ABSCHLAG_GEPLANT = "_abschlag_geplant"

# Aussenzaehler eines Wasservertrags (interner Schluessel, nur Wasser): Liste aus
# {name, sensor, start_wert, preis}. Ihr Verbrauch ist im Hauptzaehler enthalten und ist nicht
# abwasserpflichtig (Garten, Pool, Bewaesserung).
CONF_AUSSENZAEHLER = "_aussenzaehler"
AUSSENZAEHLER_MAX = 10

# Abschlag-Warnung (optional, pro Vertrag): warnt, wenn die Prognose zum
# Vertragsende eine Nachzahlung ueber der Schwelle erwarten laesst.
CONF_ABSCHLAG_WARNUNG = "abschlag_warnung"
CONF_ABSCHLAG_WARNUNG_SCHWELLE = "abschlag_warnung_schwelle"
DEFAULT_ABSCHLAG_WARNUNG_SCHWELLE = 50.0
CONF_ABSCHLAG_WARNUNG_BESTAETIGT = "_abschlag_warnung_bestaetigt"
CONF_ABSCHLAG_WARNUNG_NOTIFY_GESENDET = "_abschlag_warnung_notify_gesendet"
NOTIFY_ID_ABSCHLAG_PREFIX = "tariffy_abschlag_warnung_"

# Abschlags-Historie: wird beim Bearbeiten eines Vertrags automatisch
# nachgefuehrt (siehe config_flow.py::_stamp_abschlag_change), damit
# "Guthaben/Nachzahlung (Bisher)" und "Abschlag (Anpassung empfohlen)"
# nicht rueckwirkend mit dem NEUEN Abschlag rechnen, wenn er erst kuerzlich
# geaendert wurde.
CONF_ABSCHLAG_AB_DATUM = "_abschlag_ab_datum"
CONF_ABSCHLAG_VORHERIGER_WERT = "_abschlag_vorheriger_wert"

# Zukünftiger Vertrag
NEXT_PREFIX = "next_"

# Felder die beim Wechsel übernommen werden
BASIS_FELDER = [
    CONF_ZAHLWEISE,
    CONF_ANBIETER,
    CONF_KUNDENNUMMER,
    CONF_TARIF,
    CONF_ARBEITSPREIS,
    CONF_GRUNDPREIS,
    CONF_ABSCHLAG,
    CONF_OHNE_ABSCHLAG,
    CONF_JAHRESVERBRAUCH,
    CONF_GAS_EINHEIT,
    CONF_BRENNWERT,
    CONF_ZUSTANDSZAHL,
    CONF_ZAEHLERNUMMER,
    CONF_MARKTLOKATION,
    CONF_PREISGARANTIE,
    CONF_BONUS,
    CONF_OEKOSTROM,
    CONF_BEGINN,
    CONF_ENDE,
    CONF_VERBRAUCH_SENSOR,
    CONF_ARBEITSPREIS_ABWASSER,
    CONF_ABWASSER_TYP,
    CONF_WASSER_EINHEIT,
    CONF_TIERED,
    CONF_TIER_LIMITS,
    CONF_TIER_PRICES,
    CONF_ARBEITSPREIS_NACHT,
    CONF_JAHRESVERBRAUCH_NACHT,
    CONF_JAHRESVERBRAUCH_TAG,
    CONF_EINSPEISEVERGUETUNG,
    CONF_ARBEITSPREIS_SENSOR,
    CONF_ARBEITSPREIS_AUFSCHLAG,
    CONF_KOSTEN_STATISTIK,
    CONF_ARBEITSPREIS_NT,
    CONF_VERBRAUCH_SENSOR_NT,
    CONF_ZAEHLERNUMMER_NT,
    CONF_VERSICHERUNGSART,
    CONF_KENNZEICHEN,
    CONF_KM_PRO_JAHR,
    CONF_HAUSKOSTENART,
    # Kfz-Versicherung: bleibt beim Wechsel erhalten, der Folgevertrag kann sie aendern
    *KFZ_FELDER,
]

# Kredit / Finanzierung (Sparte "loan"): getrennt von den Vertraegen, zaehlt nicht in deren Summen.
SPARTE_LOAN = "loan"
SPARTE_STREAMING = "streaming"  # sein Folgevertrag hat ein eigenes, kurzes Formular (siehe config_flow._next_streaming_schema)
CONF_KREDIT_SUMME = "kredit_summe"
CONF_SOLLZINS = "sollzins"
CONF_EFFEKTIVZINS = "effektivzins"
CONF_LAUFZEIT_MONATE = "laufzeit_monate"
CONF_KREDIT_RATE = "kredit_rate"
CONF_SCHLUSSRATE = "schlussrate"
# Sondertilgungen (Issue 214): interne Liste von {datum, betrag} am Kredit; sie senken die Restschuld ab der
# naechsten Rate, die Rate bleibt gleich. Dazu eine optionale geplante jaehrliche Sondertilgung (nur fuer die
# Prognose) und das Ende der Zinsbindung.
CONF_SONDERTILGUNGEN = "_sondertilgungen"
SONDERTILGUNGEN_MAX = 50
CONF_SONDER_GEPLANT = "sondertilgung_geplant"
CONF_SONDER_STICHTAG = "sondertilgung_stichtag"
CONF_ZINSBINDUNG_ENDE = "zinsbindung_ende"

# Gutschrift je kWh (Issue 215, Strom und Strom HT/NT): ein Satz in EUR/kWh, der auf eine gemessene Menge aus einem
# aufsummierenden Sensor gutgeschrieben wird (z. B. Octopus SmartConnect-Bonus). Die Saetze stehen als Verlauf
# "ab Datum" in `_gutschrift_verlauf` ([{ab, satz}]). Die Formularfelder `gutschrift_satz` und `gutschrift_ab`
# sind nur die Eingabe fuer eine Zeile des Verlaufs und werden nie gespeichert.
CONF_GUTSCHRIFT_SATZ = "gutschrift_satz"
CONF_GUTSCHRIFT_AB = "gutschrift_ab"
CONF_GUTSCHRIFT_SENSOR = "gutschrift_sensor"
CONF_GUTSCHRIFT_START_WERT = "gutschrift_start_wert"
CONF_GUTSCHRIFT_VERLAUF = "_gutschrift_verlauf"
GUTSCHRIFT_VERLAUF_MAX = 50
GUTSCHRIFT_SATZ_MAX = 1.0  # EUR/kWh; mehr ist ein Tippfehler

SPARTEN = [
    "electricity",
    SPARTE_ELECTRICITY_HT_NT,
    "gas",
    "water",
    "internet",
    "mobile",
    SPARTE_STREAMING,
    SPARTE_LOAN,
    SPARTE_LEASING,
    SPARTE_FEED_IN,
    SPARTE_INSURANCE,
    SPARTE_HAUSKOSTEN,
    "other",
]

# Rueckwaertskompatibilitaet: alte Sparten-Werte -> neue
SPARTEN_MIGRATION = {
    "strom": "electricity",
    "wasser": "water",
    "mobilfunk": "mobile",
    "versicherung": "insurance",
    "sonstiges": "other",
    # gas, internet bleiben gleich
}

# Wassereinheiten
WASSER_EINHEITEN = ["m³", "L", "gal", "ft³", "CCF"]

# Gas-Verbrauchseinheiten mit Umrechnungsfaktoren zu kWh
# Brennwert wird separat angegeben (nur für m³, CCF, ft³)
GAS_EINHEITEN = ["m³", "CCF", "therm", "ft³", "MBtu", "kWh"]

# Einheiten — dynamisch aus HA-Währung gebaut
# Feste Nicht-Währungs-Einheiten
GRUNDPREIS_SUFFIX = "/month"
ABSCHLAG_SUFFIX = "/month"
JAHRESKOSTEN_SUFFIX = "/year"
VERBRAUCH_KWH_EINHEIT = "kWh"
VERBRAUCH_EINHEIT = "kWh"
VERBRAUCH_M3_EINHEIT = "m³"
BRENNWERT_SUFFIX_M3 = "kWh/m³"
BRENNWERT_SUFFIX_CCF = "kWh/CCF"
BRENNWERT_SUFFIX_FT3 = "kWh/ft³"
