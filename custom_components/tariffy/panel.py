"""Sidebar panel: serves the panel and the contract data it displays.

The panel only reads. Everything here is best effort: if the panel cannot be
set up (no frontend, http not loaded, ...) a warning is logged and the
integration continues exactly as without a panel.
"""

from __future__ import annotations

import asyncio
import json
import logging
import math
from datetime import date, datetime
from functools import partial
from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.components import frontend, panel_custom, websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import (
    async_dispatcher_connect,
    async_dispatcher_send,
)
from homeassistant.helpers.storage import Store
from homeassistant.loader import async_get_integration
from homeassistant.util import dt as dt_util

from . import backup, history, loan, steuer
from .const import (
    CONF_GAS_EINHEIT,
    CONF_SPARTE,
    CONF_VERBRAUCH_SENSOR,
    DOMAIN,
    GAS_SPARTE,
    NEXT_PREFIX,
    SPARTE_FEED_IN,
    STEUER_POSTEN_FELDER,
)

_LOGGER = logging.getLogger(__name__)

# Das Panel ist die Glow-Karte (frontend/tariffy-glow.js, urspruenglich von deepblue120, jetzt hier gepflegt,
# Aenderungen in docs/glow-card/CHANGELOG.md), eingebettet ueber einen kleinen Wrapper. Das fruehere Standard-Panel
# gibt es nicht mehr. Seine Adresse /tariffy bleibt als Alias ohne Sidebar-Eintrag erhalten (Lesezeichen, Links).
PANEL_URL_PATH = "tariffy"  # alias of the Glow panel, hidden from the sidebar
STATIC_URL = "/tariffy_static"
GLOW_URL_PATH = "tariffy-glow"
GLOW_ELEMENT = "tariffy-glow-panel"
GLOW_TITLE = "Tariffy"
GLOW_ICON = "mdi:view-dashboard-variant"
GLOW_FILE = "tariffy-glow-panel.js"
SIGNAL_CONTRACTS = f"{DOMAIN}_contracts_updated"

# Actions of the panel. Same coordinator methods and same preconditions as the
# button entities (see button.py), so the panel can never do more than the
# buttons can. "Switch now" is deliberately not offered: the next contract
# switches in by itself on its start date.
ACTION_CONFIRM_CANCELLATION = "confirm_cancellation"
ACTION_CONFIRM_WARNING = "confirm_abschlag_warning"
# Archive an expired contract / bring it back. Panel only: it stores a flag in the
# contract data and changes no entity.
ACTION_ARCHIVE = "archive_contract"
ACTION_RESTORE = "restore_contract"
ACTIONS = (
    ACTION_CONFIRM_CANCELLATION,
    ACTION_CONFIRM_WARNING,
    ACTION_ARCHIVE,
    ACTION_RESTORE,
)
DATA_KEY = f"{DOMAIN}_panel"
SETTINGS_STORE_KEY = f"{DOMAIN}.settings"
GLOW_CARD_FILE = "tariffy-glow.js"  # the card itself; the wrapper above imports the same URL

# Values shown by the panel. Deliberately a whitelist: the panel is visible to
# every user, so customer number, meter numbers, MaLo-ID, notification target
# and internal flags are not sent.
# Nur mit einer gewaehlten Prognose-Methode oder einem Preiswechsel Teil der Nutzdaten (Bestandsvertraege behalten
# genau ihre bisherigen Felder).
PROGNOSE_FELDER = (
    "prognose_methode",
    "prognose_methode_verwendet",
    "prognose_monate",
    "prognose_verteilung",
    "prognose_preiswechsel",
)

# Nur bei einer Einspeisung (Sparte feed_in) Teil der Nutzdaten; alle anderen Vertraege behalten genau ihre bisherigen Felder.
FEED_IN_FELDER = (
    "einspeisung_gesamt_kwh",
    "verguetung_gesamt",
    "messstelle_gesamt",
    "ausgezahlt_gesamt",
    "saldo_gesamt",
    "jahre_gesamt",
    "jahre_ohne_menge",
    "einspeise_sensor",
    "verguetung_sensor",
    "verguetung",
    "verguetung_2",
    "anlage_kwp",
    "stufe_grenze_kwp",
    "messstelle_tag",
    "abrechnungsjahr",
    "saldo_uebernehmen",
    "verguetung_satz",
    "verguetung_quelle",
    "verguetung_hinweis",
    "verguetung_stufen",
    "einspeisung_bisher",
    "einspeisung_hochgerechnet",
    "einspeisung_methode",
    "verguetung_bisher",
    "messstelle_bisher",
    "ausgezahlt_bisher",
    "einspeisung_saldo",
    "verguetung_prognose",
    "messstelle_prognose",
    "einspeisung_saldo_prognose",
    "einspeisung_abschlag_empfohlen",
    "abrechnungsjahr_von",
    "abrechnungsjahr_bis",
    "abrechnungsjahr_tage",
    "ablesung_faellig",
    "jahresablesung",
    "einspeisung_zaehlerstand",
    "uebertrag",
)

CONTRACT_FIELDS = (
    "jahresverbrauch_ht",
    "jahresverbrauch_nt",
    "ht_nt_jahreskosten",
    "sparte",
    "anbieter",
    "oekostrom",
    "tarif",
    "icon",
    "versicherungsart",
    "hauskostenart",
    "km_start",
    "km_pro_jahr",
    "sf_haftpflicht",
    "kasko",
    "sf_kasko",
    "sb_teilkasko",
    "sb_vollkasko",
    "km_sensor",
    "km_aktuell",
    "km_gesamt",
    "km_toleranz_oben",
    "km_toleranz_unten",
    "preis_mehrkm",
    "preis_minderkm",
    "leasing_km_erlaubt",
    "leasing_km_stand",
    "leasing_km_gefahren",
    "leasing_km_soll",
    "leasing_km_abweichung",
    "leasing_km_rest",
    "leasing_km_rest_je_tag",
    "leasing_km_je_tag",
    "leasing_km_prozent",
    "leasing_km_hochgerechnet",
    "leasing_km_abweichung_ende",
    "leasing_mehr_km",
    "leasing_minder_km",
    "leasing_nachzahlung",
    "leasing_gutschrift",
    "leasing_km_kosten",
    "currency",
    "beginn",
    "ende",
    "restlaufzeit",
    "arbeitspreis",
    "arbeitspreis_ht",
    "arbeitspreis_nt",
    "arbeitspreis_nacht",
    "effektiver_arbeitspreis",
    "arbeitspreis_gesamt_wasser",
    "arbeitspreis_abwasser",
    "wasserpreis_voll",
    "grundpreis",
    "abschlag",
    "abschlag_bisher_gezahlt",
    "zahlweise",
    "abschlag_jahr",
    "abschlag_je_zahlung",
    "kosten_jahr",
    "erste_zahlung",
    "naechste_zahlung",
    "jahreskosten",
    "verbrauch_bisher",
    "verbrauch_bisher_ht",
    "verbrauch_bisher_nt",
    "verbrauch_hochgerechnet",
    "verbrauch_letzte_laufzeit",
    "verbrauch_letzte_laufzeit_monate",
    "kosten_bisher",
    "ohne_abschlag",
    "kosten_monat",
    "prognose_monat",
    "kosten_ht_bisher",
    "kosten_nt_bisher",
    "guthaben_bisher",
    "prognose_real",
    "abschlag_anpassung_empfohlen",
    "abschlag_kurz_vor_ende",
    "abschlag_naechste_laufzeit",
    "empfohlener_abschlag",
    "erinnerung_datum",
    "erinnerung_aktiv",
    "erinnerung_bestaetigt",
    "erinnerung_monate",
    "gruppe",
    "kuendigungsfrist",
    "kuendigungsfrist_tage",
    "erinnerung_uhrzeit",
    "kuendigung_bis",
    "mindestlaufzeit",
    "mindestlaufzeit_bis",
    "abschlag_warnung_aktiv",
    "abschlag_warnung_zu_bestaetigen",
    "wechsel",
    "archiviert",
    "archiviert_am",
    "archivierbar",
    "verlaengerbar",
    "historie",
    "einmalposten",
    "preisverlauf",
    "preisverlauf_wirksam", "preisverlauf_prognose", "preisverlauf_startwert",
    "abschlagsverlauf",
    "aussenzaehler",
    "autarkie_aktiv",
    "autarkie_variante",
    "autarkie_bisher",
    "autarkie_bisher_nt",
    "autarkie_naeherung",
    "verbrauch_gesamt_bisher",
    "verbrauch_gesamt_hochgerechnet",
    "verbrauch_pv_gedeckt_bisher",
    "verbrauch_pv_gedeckt_hochgerechnet",
    "prognose_ohne_autarkie",
    "laufzeit_monate",
    "kredit_summe",
    "kredit_sollzins",
    "kredit_effektivzins",
    "kredit_rate",
    "kredit_rate_berechnet",
    "kredit_rate_abweichung",
    "kredit_rate_passt",
    "kredit_zahlungen_gesamt",
    "kredit_zahlungen_geleistet",
    "kredit_restschuld",
    "kredit_zinsen_bisher",
    "kredit_tilgung_bisher",
    "kredit_gezahlt",
    "kredit_restsumme",
    "kredit_zinsen_gesamt",
    "kredit_gesamtkosten",
    "kredit_schlussrate",
    "kredit_tilgung_prozent",
    "kredit_erste_zahlung",
    "kredit_naechste_zahlung",
    "kredit_naechste_betrag",
    "kredit_zins_anteil",
    "kredit_tilgung_anteil",
    "kredit_sondertilgung_summe",
    "kredit_sondertilgung_anzahl",
    "kredit_tilgungsende",
    "kredit_tilgungsende_ohne_sonder",
    "kredit_tilgungsende_frueher_monate",
    "kredit_zinsen_ersparnis",
    "kredit_tilgungsende_prognose",
    "kredit_zinsbindung_ende",
    "kredit_restschuld_zinsbindung",
    "kredit_sonder_geplant",
    "kredit_sonder_stichtag",
    "sondertilgungen",
    "gutschrift_aktiv",
    "gutschrift_bisher",
    "gutschrift_menge",
    "gutschrift_gekappt",
    "gutschrift_satz",
    "gutschrift_prognose",
    "gutschrift_menge_prognose",
    "gutschrift_saetze",
    "garten_verbrauch",
    "garten_kosten",
    "abwasserpflichtiger_verbrauch",
    "abwasser_kosten",
    "einmal_summe",
    "kosten_gesamt",
    "kosten_gesamt_vollstaendig",
    "laufzeiten_anzahl",
    "seit",
)
# Persoenliche Angaben: gehen nur an Administratoren (siehe contract_payload); das Benachrichtigungsziel nie
PERSOENLICH = (
    "kundennummer", "zaehlernummer", "zaehlernummer_nt", "marktlokation",
    "vertragsnummer", "portal_url", "kuendigung_email", "kuendigung_post", "telefon", "notiz",
)
NEXT_FIELDS = ("beginn", "ende", "anbieter", "tarif", "arbeitspreis", "abschlag")


def _json_safe(value: Any) -> Any:
    """Make a coordinator value safe for JSON (dates, NaN, nested containers)."""
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_json_safe(v) for v in value]
    return value


def contract_payload(hass: HomeAssistant, entry: ConfigEntry, admin: bool = False) -> dict[str, Any]:
    """Data of one contract as shown by the panel. The personal details (customer number, meter numbers,
    market location) are only part of it for an administrator: everyone else's browser never receives them."""
    data = entry.runtime_data.data or {}
    payload: dict[str, Any] = {"entry_id": entry.entry_id, "title": entry.title}
    for key in CONTRACT_FIELDS:
        payload[key] = _json_safe(data.get(key))
    if data.get("sparte") == SPARTE_FEED_IN:
        for key in FEED_IN_FELDER:
            payload[key] = _json_safe(data.get(key))
    if data.get("verbrauch_rollierend"):  # nur bei offenen Vertraegen ueber ein Jahr (Bestandsvertraege behalten ihre Felder)
        payload["verbrauch_rollierend"] = True
    if data.get("abschlag_geplant"):  # nur mit einer geplanten Aenderung (Bestandsvertraege behalten ihre Felder)
        payload["abschlag_geplant"] = _json_safe(data["abschlag_geplant"])
    if data.get("prognose_monate"):
        for key in PROGNOSE_FELDER:
            payload[key] = _json_safe(data.get(key))
    if admin:
        for key in PERSOENLICH:
            payload[key] = _json_safe(entry.data.get(key)) or None
        if (markierung := steuer.vertrag_steuer(entry.data)) is not None:  # nur markierte Vertraege bekommen den Schluessel
            payload["steuer"] = markierung
    elif isinstance(payload.get("einmalposten"), list):  # Thema, absetzbarer Anteil und Beleg sind nur fuer Administratoren
        payload["einmalposten"] = [
            {k: v for k, v in e.items() if k not in STEUER_POSTEN_FELDER} if isinstance(e, dict) else e
            for e in payload["einmalposten"]
        ]

    nxt = data.get("next") or {}
    payload["next"] = (
        {key: _json_safe(nxt.get(NEXT_PREFIX + key)) for key in NEXT_FIELDS}
        if nxt
        else None
    )

    # Unit of the raw consumption values: the unit of the user's meter sensor.
    sensor_id = entry.data.get(CONF_VERBRAUCH_SENSOR)
    state = hass.states.get(sensor_id) if sensor_id else None
    unit = state.attributes.get("unit_of_measurement") if state else None
    # a meter reporting Wh or MWh is calculated in kWh (see coordinator._einheit_faktor)
    payload["verbrauch_einheit"] = "kWh" if str(unit or "").strip().lower() in ("wh", "mwh") else unit
    # without a meter sensor (values typed in by hand) a gas contract uses the unit chosen in its settings (#169)
    if not payload["verbrauch_einheit"] and entry.data.get(CONF_SPARTE) == GAS_SPARTE:
        payload["verbrauch_einheit"] = entry.data.get(CONF_GAS_EINHEIT) or None
    return payload


@callback
def async_contracts(hass: HomeAssistant, admin: bool = False) -> list[dict[str, Any]]:
    """All loaded contracts."""
    contracts = []
    for entry in hass.config_entries.async_entries(DOMAIN):
        # A contract that is being set up counts: it tells the panel about itself from inside async_setup_entry, when
        # its state is not yet LOADED. Leaving it out sent an empty list after every creation and every reload (Issue
        # 102). One that is being unloaded or failed has no coordinator to show.
        if entry.state not in (ConfigEntryState.LOADED, ConfigEntryState.SETUP_IN_PROGRESS):
            continue
        if getattr(entry, "runtime_data", None) is None:
            continue
        contracts.append(contract_payload(hass, entry, admin))
    return contracts


@callback
def async_notify(hass: HomeAssistant) -> None:
    """Tell open panels that the contract data changed."""
    async_dispatcher_send(hass, SIGNAL_CONTRACTS)


@callback
def async_attach_entry(hass: HomeAssistant, entry: ConfigEntry, coordinator) -> None:
    """Push a new snapshot to open panels whenever the coordinator updates."""
    entry.async_on_unload(coordinator.async_add_listener(partial(async_notify, hass)))


@websocket_api.websocket_command({vol.Required("type"): "tariffy/contracts"})
@callback
def ws_contracts(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Return all contracts."""
    connection.send_result(msg["id"], {"contracts": async_contracts(hass, connection.user.is_admin)})


@websocket_api.websocket_command({vol.Required("type"): "tariffy/subscribe"})
@callback
def ws_subscribe(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Send all contracts now and again after every change."""

    @callback
    def _push() -> None:
        connection.send_message(
            websocket_api.event_message(msg["id"], {"contracts": async_contracts(hass, connection.user.is_admin)})
        )

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(
        hass, SIGNAL_CONTRACTS, _push
    )
    connection.send_result(msg["id"])
    _push()


def _action_available(action: str, data: dict[str, Any]) -> bool:
    """Whether an action is currently possible, like the button's `available`."""
    if action == ACTION_CONFIRM_CANCELLATION:
        return bool(data.get("erinnerung_aktiv"))
    if action == ACTION_CONFIRM_WARNING:
        return bool(data.get("abschlag_warnung_zu_bestaetigen"))
    if action == ACTION_ARCHIVE:
        return bool(data.get("archivierbar"))
    if action == ACTION_RESTORE:
        return bool(data.get("archiviert"))
    return False


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/action",
        vol.Required("entry_id"): str,
        vol.Required("action"): vol.In(ACTIONS),
    }
)
@websocket_api.async_response
async def ws_action(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Run one of the contract actions (administrators only)."""
    entry = hass.config_entries.async_get_entry(msg["entry_id"])
    if (
        entry is None
        or entry.domain != DOMAIN
        or entry.state is not ConfigEntryState.LOADED
        or getattr(entry, "runtime_data", None) is None
    ):
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return

    coordinator = entry.runtime_data
    action = msg["action"]
    if not _action_available(action, coordinator.data or {}):
        connection.send_error(
            msg["id"], "not_available", f"Action {action} is not available right now"
        )
        return

    if action == ACTION_CONFIRM_CANCELLATION:
        await coordinator.async_confirm_kuendigung()
    elif action == ACTION_CONFIRM_WARNING:
        await coordinator.async_confirm_abschlag_warnung()
    elif action == ACTION_ARCHIVE:
        await coordinator.async_archive()
    else:
        await coordinator.async_restore()
    connection.send_result(msg["id"], {"ok": True})


def _loaded_entry(hass: HomeAssistant, entry_id: str) -> ConfigEntry | None:
    entry = hass.config_entries.async_get_entry(entry_id)
    if (
        entry is None
        or entry.domain != DOMAIN
        or entry.state is not ConfigEntryState.LOADED
        or getattr(entry, "runtime_data", None) is None
    ):
        return None
    return entry


HISTORY_VALUES = vol.Schema({str: vol.Any(None, str, int, float)})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/history_calc",
        vol.Required("entry_id"): str,
        vol.Required("values"): HISTORY_VALUES,
        vol.Optional("rows"): [HISTORY_VALUES],
    }
)
@websocket_api.async_response
async def ws_history_calc(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Berechnet die automatisch ermittelbaren Werte einer alten Laufzeit (nur Vorschau)."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        result = await history.async_calc(hass, entry, msg["values"], msg.get("rows"))
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    connection.send_result(msg["id"], result)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/history_save",
        vol.Required("entry_id"): str,
        vol.Required("values"): HISTORY_VALUES,
        vol.Optional("index"): vol.All(int, vol.Range(min=0)),
        vol.Optional("rows"): [HISTORY_VALUES],
    }
)
@websocket_api.async_response
async def ws_history_save(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Legt eine alte Laufzeit an oder ersetzt eine vorhandene."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        index = await history.async_save_term(hass, entry, msg["values"], msg.get("index"), msg.get("rows"))
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"index": index})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/renew",
        vol.Required("entry_id"): str,
        vol.Required("values"): HISTORY_VALUES,
    }
)
@websocket_api.async_response
async def ws_renew(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Verlaengert einen Pauschalvertrag mit neuem Betrag und Ende."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        await history.async_renew(hass, entry, msg["values"])
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/history_delete",
        vol.Required("entry_id"): str,
        vol.Required("index"): vol.All(int, vol.Range(min=0)),
    }
)
@websocket_api.async_response
async def ws_history_delete(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Loescht eine Laufzeit aus der Historie."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        history.delete_term(hass, entry, msg["index"])
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/abschlag_geplant_save",
        vol.Required("entry_id"): str,
        vol.Optional("row"): vol.Any(None, HISTORY_VALUES),
    }
)
@websocket_api.async_response
async def ws_abschlag_geplant_save(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Merkt eine geplante Aenderung des Abschlags ab einem Datum in der Zukunft (ohne `row`: entfernt sie)."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        history.save_abschlag_geplant(hass, entry, msg.get("row"))
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/abschlag_verlauf_save",
        vol.Required("entry_id"): str,
        vol.Required("rows"): [HISTORY_VALUES],
    }
)
@websocket_api.async_response
async def ws_abschlag_verlauf_save(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Setzt den Abschlagsverlauf eines Vertrags (was wann tatsaechlich gezahlt wurde)."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        history.save_abschlag_verlauf(hass, entry, msg["rows"])
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/jahresablesung_save",
        vol.Required("entry_id"): str,
        vol.Optional("datum"): vol.Any(None, str),
        vol.Optional("stand"): vol.Any(None, int, float),
        vol.Optional("bestaetigt"): bool,
    }
)
@websocket_api.async_response
async def ws_jahresablesung_save(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Traegt die Jahresablesung einer Einspeisung ein (Tag und Zaehlerstand in kWh); ohne Tag wird die letzte geloescht."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    datum = None
    if msg.get("datum"):
        try:
            datum = date.fromisoformat(str(msg["datum"])[:10])
        except ValueError:
            connection.send_error(msg["id"], "invalid_date", "invalid_date")
            return
    stand = float(msg["stand"]) if msg.get("stand") is not None else None
    code = await entry.runtime_data.async_jahresablesung_setzen(datum, stand, bool(msg.get("bestaetigt")))
    if isinstance(code, dict):
        # Sensor und gemeldeter Stand passen nicht zusammen: die Zahlen gehen als JSON im Fehlertext mit, die Karte fragt nach
        connection.send_error(msg["id"], "stand_abweichung", json.dumps(code.get("rueckfrage") or {}))
        return
    if code:
        connection.send_error(msg["id"], code, code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "tariffy/vorjahre_vorschau", vol.Required("entry_id"): str})
@websocket_api.async_response
async def ws_vorjahre_vorschau(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Einspeisung: die Vorjahre, die sich aus der Sensor-Historie berechnen lassen (nichts wird gespeichert)."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    ergebnis = await entry.runtime_data.async_vorjahre_vorschau()
    if isinstance(ergebnis, str):
        connection.send_error(msg["id"], ergebnis, ergebnis)
        return
    connection.send_result(msg["id"], _json_safe(ergebnis))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): "tariffy/vorjahre_uebernehmen", vol.Required("entry_id"): str, vol.Required("keys"): [str]}
)
@websocket_api.async_response
async def ws_vorjahre_uebernehmen(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Einspeisung: speichert die gewaehlten berechneten Vorjahre in der Historie (nie ein gebuchtes Jahr)."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    ergebnis = await entry.runtime_data.async_vorjahre_uebernehmen(msg["keys"][:200])
    if isinstance(ergebnis, str):
        connection.send_error(msg["id"], ergebnis, ergebnis)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True, "gespeichert": ergebnis})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/jahr_abrechnung_save",
        vol.Required("entry_id"): str,
        vol.Required("jahr"): str,
        vol.Optional("values"): {vol.Optional(k): vol.Any(None, str, int, float) for k in ("eingespeist", "verguetung", "messstelle", "ausgezahlt")},
        vol.Optional("reset"): bool,
    }
)
@websocket_api.async_response
async def ws_jahr_abrechnung_save(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Einspeisung: Werte der Jahresabrechnung des Netzbetreibers fuer ein gebuchtes Jahr (oder zurueck auf berechnet)."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    ergebnis = await entry.runtime_data.async_jahr_abrechnung_setzen(msg["jahr"], msg.get("values"), bool(msg.get("reset")))
    if isinstance(ergebnis, str):
        connection.send_error(msg["id"], ergebnis, ergebnis)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True, **ergebnis})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): "tariffy/ablesung_vorschlag", vol.Required("entry_id"): str, vol.Required("datum"): str}
)
@websocket_api.async_response
async def ws_ablesung_vorschlag(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Einspeisung: der Zaehlerstand eines Tages aus der Sensor-Historie (Vorschlag fuer die Jahresablesung)."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        datum = date.fromisoformat(msg["datum"][:10])
    except ValueError:
        connection.send_error(msg["id"], "invalid_date", "invalid_date")
        return
    connection.send_result(msg["id"], {"stand": await entry.runtime_data.async_ablesung_vorschlag(datum)})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/preisverlauf_save",
        vol.Required("entry_id"): str,
        vol.Required("values"): HISTORY_VALUES,
        vol.Optional("index"): vol.All(int, vol.Range(min=0)),
    }
)
@websocket_api.async_response
async def ws_preisverlauf_save(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Legt eine Zeile des Preisverlaufs an oder ersetzt sie (nur festhalten, keine Rechnung nutzt sie)."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        history.save_preisverlauf(hass, entry, msg["values"], msg.get("index"))
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/preisverlauf_delete",
        vol.Required("entry_id"): str,
        vol.Required("index"): vol.All(int, vol.Range(min=0)),
    }
)
@websocket_api.async_response
async def ws_preisverlauf_delete(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Loescht eine Zeile des Preisverlaufs."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        history.delete_preisverlauf(hass, entry, msg["index"])
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "tariffy/steuer_uebersicht"})
@callback
def ws_steuer_uebersicht(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Der Reiter Steuer: Positionen je Jahr und Thema, dazu die Vertraege zum Markieren."""
    connection.send_result(msg["id"], _json_safe(steuer.uebersicht(hass, dt_util.now().date())))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/steuer_vertrag_save",
        vol.Required("entry_id"): str,
        vol.Required("thema"): vol.Any(None, str),
        vol.Optional("prozent"): vol.Any(None, str, int, float),
    }
)
@websocket_api.async_response
async def ws_steuer_vertrag_save(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Markiert einen Vertrag mit einem Steuer-Thema (leeres Thema entfernt die Markierung)."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        daten = steuer.vertrag_speichern(entry.data, msg["thema"], msg.get("prozent"))
    except steuer.SteuerError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    hass.config_entries.async_update_entry(entry, data=daten)
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/einmal_save",
        vol.Required("entry_id"): str,
        vol.Required("values"): HISTORY_VALUES,
        vol.Optional("index"): vol.All(int, vol.Range(min=0)),
    }
)
@websocket_api.async_response
async def ws_einmal_save(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Legt einen Einmalposten (Bonus oder Rechnung) an oder ersetzt ihn."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        history.save_einmal(hass, entry, msg["values"], msg.get("index"))
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/einmal_delete",
        vol.Required("entry_id"): str,
        vol.Required("index"): vol.All(int, vol.Range(min=0)),
    }
)
@websocket_api.async_response
async def ws_einmal_delete(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Loescht einen Einmalposten."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        history.delete_einmal(hass, entry, msg["index"])
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/gutschrift_save",
        vol.Required("entry_id"): str,
        vol.Required("values"): HISTORY_VALUES,
        vol.Optional("index"): vol.All(int, vol.Range(min=0)),
    }
)
@websocket_api.async_response
async def ws_gutschrift_save(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Legt einen Satz der Gutschrift je kWh (ab Datum) an oder ersetzt ihn."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        history.save_gutschrift(hass, entry, msg["values"], msg.get("index"))
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/gutschrift_delete",
        vol.Required("entry_id"): str,
        vol.Required("index"): vol.All(int, vol.Range(min=0)),
    }
)
@websocket_api.async_response
async def ws_gutschrift_delete(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Loescht einen Satz der Gutschrift je kWh."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        history.delete_gutschrift(hass, entry, msg["index"])
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/sondertilgung_save",
        vol.Required("entry_id"): str,
        vol.Required("values"): HISTORY_VALUES,
        vol.Optional("index"): vol.All(int, vol.Range(min=0)),
    }
)
@websocket_api.async_response
async def ws_sondertilgung_save(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Legt eine Sondertilgung eines Kredits an oder ersetzt sie."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        history.save_sondertilgung(hass, entry, msg["values"], msg.get("index"))
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/sondertilgung_delete",
        vol.Required("entry_id"): str,
        vol.Required("index"): vol.All(int, vol.Range(min=0)),
    }
)
@websocket_api.async_response
async def ws_sondertilgung_delete(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Loescht eine Sondertilgung eines Kredits."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        history.delete_sondertilgung(hass, entry, msg["index"])
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/sondertilgung_vorschau",
        vol.Required("entry_id"): str,
        vol.Required("values"): HISTORY_VALUES,
        vol.Optional("index"): vol.All(int, vol.Range(min=0)),
    }
)
@websocket_api.async_response
async def ws_sondertilgung_vorschau(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Rechnet vorab, was eine Sondertilgung bewirkt (Restschuld danach, Tilgungsende); speichert nichts."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        posten = history._sonder_posten(entry, msg["values"])
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    ergebnis = loan.vorschau(
        dict(entry.data), dt_util.now().date(), date.fromisoformat(posten["datum"]), posten["betrag"], msg.get("index")
    )
    connection.send_result(msg["id"], _json_safe(ergebnis))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/aussen_save",
        vol.Required("entry_id"): str,
        vol.Required("values"): HISTORY_VALUES,
        vol.Optional("index"): vol.All(int, vol.Range(min=0)),
    }
)
@websocket_api.async_response
async def ws_aussen_save(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Legt einen Aussenzaehler (Garten, Pool, ...) eines Wasservertrags an oder ersetzt ihn."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        first = history.save_aussenzaehler(hass, entry, msg["values"], msg.get("index"))
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    if first:  # the extra sensors exist only for a contract with an outdoor meter: set up again
        hass.config_entries.async_schedule_reload(entry.entry_id)
    else:
        await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/aussen_delete",
        vol.Required("entry_id"): str,
        vol.Required("index"): vol.All(int, vol.Range(min=0)),
    }
)
@websocket_api.async_response
async def ws_aussen_delete(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Loescht einen Aussenzaehler."""
    entry = _loaded_entry(hass, msg["entry_id"])
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Contract not found or not loaded")
        return
    try:
        last = history.delete_aussenzaehler(hass, entry, msg["index"])
    except history.HistoryError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    if last:
        hass.config_entries.async_schedule_reload(entry.entry_id)
    else:
        await entry.runtime_data.async_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "tariffy/backup_export"})
@websocket_api.async_response
async def ws_backup_export(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Alle Vertraege als Sicherung (enthaelt persoenliche Daten, nur fuer Administratoren)."""
    connection.send_result(msg["id"], {"backup": await backup.async_build_backup(hass)})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): "tariffy/backup_preview", vol.Required("backup"): dict}
)
@callback
def ws_backup_preview(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Zeigt, was das Wiederherstellen taete (legt nichts an)."""
    try:
        contracts = backup.sanitize_backup(msg["backup"])
    except backup.BackupError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    connection.send_result(msg["id"], {"contracts": backup.plan(hass, contracts)})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): "tariffy/backup_restore", vol.Required("backup"): dict}
)
@websocket_api.async_response
async def ws_backup_restore(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Legt die fehlenden Vertraege einer Sicherung an, vorhandene bleiben unberuehrt."""
    try:
        result = await backup.async_restore(hass, msg["backup"])
    except backup.BackupError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    connection.send_result(msg["id"], result)


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "tariffy/deleted_list"})
@websocket_api.async_response
async def ws_deleted_list(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Die geloeschten Vertraege, die sich noch zurueckholen lassen."""
    connection.send_result(msg["id"], {"deleted": await backup.async_deleted(hass)})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): "tariffy/deleted_restore", vol.Required("item_id"): str}
)
@websocket_api.async_response
async def ws_deleted_restore(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Holt einen geloeschten Vertrag zurueck."""
    try:
        title = await backup.async_restore_deleted(hass, msg["item_id"])
    except backup.BackupError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    connection.send_result(msg["id"], {"title": title})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): "tariffy/deleted_discard", vol.Required("item_id"): str}
)
@websocket_api.async_response
async def ws_deleted_discard(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Vergisst einen geloeschten Vertrag endgueltig."""
    try:
        await backup.async_discard_deleted(hass, msg["item_id"])
    except backup.BackupError as err:
        connection.send_error(msg["id"], err.code, err.code)
        return
    connection.send_result(msg["id"], {"ok": True})


# ------------------------------------------------ Glow-Karte in Dashboards
def _settings_store(hass: HomeAssistant) -> Store:
    return Store(hass, 1, SETTINGS_STORE_KEY)


GLOW_TITLE_MAX = 40


def _clean_title(value: Any) -> str:
    """The sidebar name: plain text, one line, at most GLOW_TITLE_MAX characters; empty means the default."""
    return " ".join(str(value or "").split())[:GLOW_TITLE_MAX]


async def async_get_settings(hass: HomeAssistant) -> dict[str, Any]:
    """The panel settings; everything is off or default until somebody changes it."""
    try:
        data = await _settings_store(hass).async_load()
    except Exception as err:  # noqa: BLE001 - a broken file means "defaults"
        _LOGGER.warning("Tariffy: settings could not be read (%s)", err)
        data = None
    data = data if isinstance(data, dict) else {}
    return {"glow_card": bool(data.get("glow_card")), "glow_title": _clean_title(data.get("glow_title"))}


async def _card_url(hass: HomeAssistant) -> str:
    version = (await async_get_integration(hass, DOMAIN)).version
    return f"{STATIC_URL}/{GLOW_CARD_FILE}?v={version}"


async def _apply_glow_card(hass: HomeAssistant, state: dict[str, Any], enabled: bool) -> None:
    """Load the Glow card on every dashboard page (or stop doing so). Never raises."""
    try:
        if enabled and not state.get("card"):
            frontend.add_extra_js_url(hass, await _card_url(hass))
            state["card"] = True
        elif not enabled and state.get("card"):
            frontend.remove_extra_js_url(hass, await _card_url(hass))
            state["card"] = False
    except Exception as err:  # noqa: BLE001 - the card must never break the integration
        _LOGGER.warning("Tariffy: Glow card could not be switched (%s)", err)


@websocket_api.websocket_command({vol.Required("type"): "tariffy/settings_get"})
@websocket_api.async_response
async def ws_settings_get(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """The panel settings (readable by everyone, changeable by admins only)."""
    connection.send_result(msg["id"], await async_get_settings(hass))


async def _register_glow(hass: HomeAssistant, state: dict[str, Any], *, rename: bool = False) -> None:
    """Register the Glow panel under the name from the settings (or rename it). Never raises.

    If the panel was removed for a rename but cannot be registered under the new name, it is
    registered again under the default name, so the sidebar entry does not vanish until a restart.
    """
    try:
        if rename:
            if not state.get("glow"):
                return  # no Glow panel registered (no frontend): nothing to rename
            frontend.async_remove_panel(hass, GLOW_URL_PATH, warn_if_unknown=False)
            state["glow"] = False
        title = (await async_get_settings(hass))["glow_title"] or GLOW_TITLE
        version = (await async_get_integration(hass, DOMAIN)).version
        for name in (title, GLOW_TITLE) if title != GLOW_TITLE else (title,):
            try:
                await panel_custom.async_register_panel(
                    hass,
                    frontend_url_path=GLOW_URL_PATH,
                    webcomponent_name=GLOW_ELEMENT,
                    sidebar_title=name,
                    sidebar_icon=GLOW_ICON,
                    module_url=f"{STATIC_URL}/{GLOW_FILE}?v={version}",
                    embed_iframe=False,
                    require_admin=False,
                )
            except Exception:  # noqa: BLE001 - retry once with the default name (only after a rename)
                if not rename or name == GLOW_TITLE:
                    raise
                _LOGGER.warning("Tariffy: Glow panel could not be renamed, using the default name")
                continue
            state["glow"] = True
            return
    except Exception as err:  # noqa: BLE001 - the second panel must not take the first one down
        _LOGGER.warning("Tariffy: Glow panel could not be set up (%s)", err)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "tariffy/settings_set",
        vol.Optional("glow_card"): bool,
        vol.Optional("glow_title"): vol.All(str, vol.Length(max=200)),
    }
)
@websocket_api.async_response
async def ws_settings_set(hass: HomeAssistant, connection, msg: dict[str, Any]) -> None:
    """Change panel settings: the Glow card for dashboards (live, the browser loads it at once; switching it off takes effect on the next page load) and the Glow sidebar name."""
    if "glow_card" not in msg and "glow_title" not in msg:
        connection.send_error(msg["id"], "invalid_format", "nothing to change")
        return
    # one change at a time: two quick calls (card + name) must not overwrite each other's half of the file
    async with hass.data.setdefault(f"{DATA_KEY}_settings_lock", asyncio.Lock()):
        current = await async_get_settings(hass)
        new = dict(current)
        if "glow_card" in msg:
            new["glow_card"] = msg["glow_card"]
        if "glow_title" in msg:
            new["glow_title"] = _clean_title(msg["glow_title"])
        await _settings_store(hass).async_save(new)
        state = hass.data.get(DATA_KEY)
        if state is not None:
            await _apply_glow_card(hass, state, new["glow_card"])
            if new["glow_title"] != current["glow_title"]:
                await _register_glow(hass, state, rename=True)
        result = await async_get_settings(hass)
    connection.send_result(msg["id"], result)


async def async_setup_panel(hass: HomeAssistant) -> None:
    """Register the panel once per Home Assistant. Never raises."""
    state = hass.data.setdefault(
        DATA_KEY, {"commands": False, "static": False, "panel": False, "glow": False, "card": False}
    )
    try:
        if getattr(hass, "http", None) is None or "frontend" not in hass.config.components:
            _LOGGER.debug("Tariffy: no frontend available, panel not registered")
            return

        if not state["commands"]:
            websocket_api.async_register_command(hass, ws_contracts)
            websocket_api.async_register_command(hass, ws_subscribe)
            websocket_api.async_register_command(hass, ws_action)
            websocket_api.async_register_command(hass, ws_history_calc)
            websocket_api.async_register_command(hass, ws_history_save)
            websocket_api.async_register_command(hass, ws_history_delete)
            websocket_api.async_register_command(hass, ws_renew)
            websocket_api.async_register_command(hass, ws_abschlag_verlauf_save)
            websocket_api.async_register_command(hass, ws_abschlag_geplant_save)
            websocket_api.async_register_command(hass, ws_preisverlauf_save)
            websocket_api.async_register_command(hass, ws_jahresablesung_save)
            websocket_api.async_register_command(hass, ws_vorjahre_vorschau)
            websocket_api.async_register_command(hass, ws_vorjahre_uebernehmen)
            websocket_api.async_register_command(hass, ws_ablesung_vorschlag)
            websocket_api.async_register_command(hass, ws_jahr_abrechnung_save)
            websocket_api.async_register_command(hass, ws_preisverlauf_delete)
            websocket_api.async_register_command(hass, ws_einmal_save)
            websocket_api.async_register_command(hass, ws_steuer_uebersicht)
            websocket_api.async_register_command(hass, ws_steuer_vertrag_save)
            websocket_api.async_register_command(hass, ws_einmal_delete)
            websocket_api.async_register_command(hass, ws_gutschrift_save)
            websocket_api.async_register_command(hass, ws_gutschrift_delete)
            websocket_api.async_register_command(hass, ws_sondertilgung_save)
            websocket_api.async_register_command(hass, ws_sondertilgung_delete)
            websocket_api.async_register_command(hass, ws_sondertilgung_vorschau)
            websocket_api.async_register_command(hass, ws_aussen_save)
            websocket_api.async_register_command(hass, ws_aussen_delete)
            for command in (
                ws_backup_export,
                ws_backup_preview,
                ws_backup_restore,
                ws_deleted_list,
                ws_deleted_restore,
                ws_deleted_discard,
                ws_settings_get,
                ws_settings_set,
            ):
                websocket_api.async_register_command(hass, command)
            state["commands"] = True

        if not state["static"]:
            await hass.http.async_register_static_paths(
                [
                    StaticPathConfig(
                        STATIC_URL, str(Path(__file__).parent / "frontend"), True
                    )
                ]
            )
            state["static"] = True

        if not state["panel"]:
            version = (await async_get_integration(hass, DOMAIN)).version
            await panel_custom.async_register_panel(
                hass,
                frontend_url_path=PANEL_URL_PATH,
                webcomponent_name=GLOW_ELEMENT,
                sidebar_title=None,
                sidebar_icon=None,
                module_url=f"{STATIC_URL}/{GLOW_FILE}?v={version}",
                embed_iframe=False,
                require_admin=False,
            )
            state["panel"] = True

        if not state.get("glow"):
            await _register_glow(hass, state)

        if (await async_get_settings(hass))["glow_card"]:
            await _apply_glow_card(hass, state, True)
    except Exception as err:  # noqa: BLE001 - the panel must never break the integration
        _LOGGER.warning("Tariffy: panel could not be set up (%s)", err)


async def async_unload_panel(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove the panel when the last contract is unloaded. Never raises."""
    state = hass.data.get(DATA_KEY)
    if not state or not (state["panel"] or state.get("glow") or state.get("card")):
        return
    try:
        others_loaded = [
            e
            for e in hass.config_entries.async_entries(DOMAIN)
            if e.entry_id != entry.entry_id and e.state is ConfigEntryState.LOADED
        ]
        if not others_loaded:
            frontend.async_remove_panel(hass, PANEL_URL_PATH, warn_if_unknown=False)
            frontend.async_remove_panel(hass, GLOW_URL_PATH, warn_if_unknown=False)
            state["panel"] = False
            state["glow"] = False
            await _apply_glow_card(hass, state, False)
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Tariffy: panel could not be removed (%s)", err)


__all__ = [
    "async_attach_entry",
    "async_contracts",
    "async_notify",
    "async_setup_panel",
    "async_unload_panel",
    "contract_payload",
]
