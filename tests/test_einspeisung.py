"""Einspeisung (Sparte feed_in, Issue 200): Berechnung, Satz-Absicherung, Jahreswechsel, Konfiguration, Panel."""

from __future__ import annotations

from datetime import date
from unittest.mock import patch

import pytest
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er

from custom_components.tariffy import einspeisung as ei
from custom_components.tariffy import panel
from custom_components.tariffy.const import DOMAIN

from .test_coordinator import SENSOR
from .test_panel import frontend_env  # noqa: F401  (fixture)

SATZ = "sensor.einspeise_satz"
FEED = {
    "sparte": "feed_in", "anbieter": "Netzbetreiber", "tarif": "EEG", "beginn": "2024-03-15", "ende": "2044-12-31",
    "einspeise_sensor": SENSOR, "verguetung": 0.0803, "messstelle_tag": 0.274, "abrechnungsjahr": "kalenderjahr",
    "ohne_abschlag": True, "erinnerung_monate": "0",
}


async def _setup(contract, data=None, **kw):
    kw.setdefault("today", "2026-07-12")
    kw.setdefault("latest", (5820.0, 5820.0))
    kw.setdefault("offset", (0.0, 0.0))
    kw.setdefault("sensor_states", {SENSOR: "5820"})
    return await contract.setup({**FEED, **(data or {})}, **kw)


# ---------- reine Rechnung ----------

def test_the_simple_rate_gives_amount_times_rate_and_signs():
    w = ei.abrechnung(5820.0, 0.0803, 0.274, 193, 0.0, 0.0)
    assert w["verguetung"] == 467.35 and w["messstelle"] == 52.88 and w["saldo"] == 414.47


def test_a_negative_saldo_means_you_pay():
    w = ei.abrechnung(10.0, 0.08, 0.274, 365, 0.0, 0.0)
    assert w["saldo"] < 0


def test_unknown_rate_or_amount_gives_none_never_zero():
    assert ei.abrechnung(None, 0.08, 0.274, 10, 0.0, 0.0)["saldo"] is None
    assert ei.abrechnung(100.0, None, 0.274, 10, 0.0, 0.0)["saldo"] is None


def test_two_tiers_are_weighted_by_kwp():
    data = {"verguetung": 0.08, "anlage_kwp": 15.0, "stufe_grenze_kwp": 10.0, "verguetung_2": 0.07}
    assert ei.satz_gewichtet(data) == pytest.approx((10 * 0.08 + 5 * 0.07) / 15, abs=1e-5)
    assert ei.satz_gewichtet({"verguetung": 0.08, "anlage_kwp": 8.0, "verguetung_2": 0.07}) == pytest.approx(0.08)
    assert ei.satz_gewichtet({"verguetung": 0.08}) == 0.08


@pytest.mark.parametrize("bad", [None, "", "unavailable", "unknown", "nan", float("nan"), float("inf"), -0.01, 1.01, 5, "abc"])
def test_an_invalid_rate_is_rejected(bad):
    assert ei.satz_pruefen(bad) is None


def test_rate_fallback_order_sensor_last_fixed_unknown():
    assert ei.satz_bestimmen("0.09", 0.07, 0.08) == (0.09, ei.QUELLE_SENSOR)
    assert ei.satz_bestimmen("unavailable", 0.07, 0.08) == (0.07, ei.QUELLE_LETZTER)
    assert ei.satz_bestimmen("unavailable", None, 0.08) == (0.08, ei.QUELLE_FEST)
    assert ei.satz_bestimmen("unavailable", None, None) == (None, None)


def test_plausibility_uses_the_plant_size():
    assert ei.plausibel(1e9, {}, 10)  # ohne Anlagengroesse keine Grenze
    assert not ei.plausibel(10 * 24 * 10 + 1, {"anlage_kwp": 10.0}, 10)
    assert ei.plausibel(500.0, {"anlage_kwp": 10.0}, 10)


def test_calendar_and_contract_years():
    assert ei.perioden(date(2026, 3, 15), date(2028, 12, 31), date(2027, 6, 1), "kalenderjahr") == [
        (date(2026, 3, 15), date(2026, 12, 31)), (date(2027, 1, 1), date(2027, 12, 31))]
    assert ei.aktuelle_periode(date(2026, 3, 15), None, date(2027, 6, 1), "vertragsjahr") == (date(2027, 3, 15), date(2028, 3, 14))
    # das letzte Vertragsjahr kommt nicht automatisch in die Historie
    assert ei.abzuschliessen(date(2026, 1, 1), date(2027, 12, 31), date(2028, 2, 1), "kalenderjahr") == [
        (date(2026, 1, 1), date(2026, 12, 31))]


# ---------- Koordinator ----------

async def test_values_of_a_simple_contract(contract):
    _, d = await _setup(contract)
    assert d["einspeisung_bisher"] == 5820.0
    assert d["verguetung_bisher"] == 467.35
    assert d["einspeisung_saldo"] == pytest.approx(467.35 - d["messstelle_bisher"])
    assert d["verguetung_quelle"] == "fest" and d["kosten_bisher"] is None
    assert d["verlaengerbar"] is False
    assert d["einspeisung_hochgerechnet"] > d["einspeisung_bisher"]


async def test_rate_sensor_safeguards(hass, contract):
    entry, d = await _setup(contract, {"verguetung_sensor": SATZ}, sensor_states={SENSOR: "5820", SATZ: "0.1"})
    assert d["verguetung_satz"] == 0.1 and d["verguetung_quelle"] == "sensor"
    for bad in ("unavailable", "unknown", "", "nan", "inf", "-0.5", "1.5"):
        hass.states.async_set(SATZ, bad)
        d = await contract.advance_to("2026-07-13")
        assert d["verguetung_satz"] == 0.1 and d["verguetung_quelle"] == "letzter", bad
        assert d["verguetung_hinweis"] == "satz_ersatz"


async def test_without_any_valid_rate_the_values_are_unknown_not_zero(contract):
    _, d = await _setup(contract, {"verguetung": None, "verguetung_sensor": SATZ}, sensor_states={SENSOR: "5820", SATZ: "unavailable"})
    assert d["verguetung_satz"] is None and d["verguetung_hinweis"] == "satz_unbekannt"
    assert d["verguetung_bisher"] is None and d["einspeisung_saldo"] is None


async def test_implausible_meter_is_not_used(contract):
    _, d = await _setup(contract, {"anlage_kwp": 1.0}, latest=(900000.0, 900000.0))
    assert d["einspeisung_bisher"] is None and d["verguetung_hinweis"] == "implausible_meter"


async def test_unavailable_meter_uses_statistics(contract):
    _, d = await _setup(contract, sensor_states={SENSOR: "unavailable"})
    assert d["einspeisung_bisher"] == 5820.0


async def test_meter_reset_is_safe(contract):
    # Zaehler nach Reset: Summe wuchs weiter, Stand fiel auf 20
    _, d = await _setup(contract, latest=(5820.0, 20.0), offset=(5000.0, 4980.0))
    from .test_coordinator import STROM
    _, strom = await contract.setup({**STROM}, latest=(5820.0, 20.0), offset=(5000.0, 4980.0))
    assert d["einspeisung_bisher"] == strom["verbrauch_bisher"]  # wie jeder andere Zaehler
    assert d["einspeisung_bisher"] > 0


async def test_year_rollover_archives_once_and_keeps_running(hass, contract):
    entry, d = await _setup(contract)
    assert not d["historie"]
    d = await contract.advance_to("2027-01-05")
    jahre = [e for e in (d.get("historie") or d.get("_historie") or []) if e.get("feed_in_jahr")]
    assert [e["feed_in_jahr"] for e in jahre] == ["2026-01-01"] and jahre[0]["automatisch"] is True
    assert d["archiviert"] is False and str(d["abrechnungsjahr_von"]) == "2027-01-01"
    await contract.advance_to("2027-01-06")
    d = await contract.advance_to("2027-02-01")
    assert len([e for e in (d.get("historie") or d.get("_historie") or []) if e.get("feed_in_jahr")]) == 1  # nie doppelt


async def test_catch_up_of_missed_years_with_real_values(contract):
    entry, _ = await _setup(contract)

    async def historic(_hass, _eid, at):  # 1000 kWh pro Jahr, seit 2026-01-01 gezaehlt
        n = max(0, at.year - 2026) * 1000.0
        return (n, n)

    with patch("custom_components.tariffy.coordinator._get_historic_value", historic):
        d = await contract.advance_to("2029-02-01")
    jahre = {e["feed_in_jahr"]: e for e in (d.get("historie") or d.get("_historie") or []) if e.get("feed_in_jahr")}
    assert set(jahre) == {"2026-01-01", "2027-01-01", "2028-01-01"}
    assert jahre["2027-01-01"]["eingespeist"] == 1000.0 and jahre["2027-01-01"]["verguetung"] == 80.3


async def test_old_years_before_the_first_run_are_not_invented(contract):
    _, d = await _setup(contract, {"beginn": "2012-06-01"})
    assert not [e for e in (d.get("historie") or d.get("_historie") or []) if e.get("feed_in_jahr")]


async def test_saldo_can_be_carried_over_or_not(contract):
    entry, _ = await _setup(contract, {"saldo_uebernehmen": True})
    d = await contract.advance_to("2027-01-05")
    assert any(p.get("uebertrag") for p in d["einmalposten"])


async def test_saldo_not_carried_by_default(contract):
    await _setup(contract)
    d = await contract.advance_to("2027-01-05")
    assert not d.get("einmalposten")


async def test_contract_year_variant(contract):
    await _setup(contract, {"abrechnungsjahr": "vertragsjahr"})
    d = await contract.advance_to("2027-03-20")
    assert [e["feed_in_jahr"] for e in (d.get("historie") or d.get("_historie") or []) if e.get("feed_in_jahr")] == ["2026-03-15"]


async def test_last_contract_year_is_left_to_the_normal_archive(contract):
    await _setup(contract, {"ende": "2026-12-31"})
    d = await contract.advance_to("2027-01-05")
    assert not [e for e in (d.get("historie") or d.get("_historie") or []) if e.get("feed_in_jahr")]
    assert d["archivierbar"] is True


async def test_other_sparten_are_unchanged_by_feed_in_sensors(hass, contract):
    from .test_coordinator import STROM
    entry, d = await contract.setup(STROM, latest=(100.0, 100.0), offset=(0.0, 0.0))
    ids = {e.unique_id for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)}
    assert not any(i.endswith(("einspeisung_bisher", "verguetung_satz", "einspeisung_saldo")) for i in ids)
    assert "einspeisung_bisher" not in d


async def test_entities_and_no_identifier_sensors(hass, contract):
    entry, _ = await _setup(contract, {"zaehlernummer": "Z-9", "marktlokation": "DE99", "kundennummer": "K-9"})
    reg = er.async_get(hass)
    ids = {e.unique_id for e in er.async_entries_for_config_entry(reg, entry.entry_id)}
    for key in ("einspeisung_bisher", "einspeisung_hochgerechnet", "verguetung_satz", "verguetung_bisher", "einspeisung_saldo"):
        assert f"{entry.entry_id}_{key}" in ids
    for key in ("zaehlernummer", "marktlokation", "kundennummer"):
        assert f"{entry.entry_id}_{key}" not in ids
    text = " ".join(f"{s.state} {dict(s.attributes)}" for s in hass.states.async_all())
    assert "Z-9" not in text and "DE99" not in text and "K-9" not in text


async def test_panel_payload_has_feed_in_fields_only_for_feed_in(hass, contract):
    from .test_coordinator import STROM
    await _setup(contract, {"zaehlernummer": "Z-9"})
    await contract.setup(STROM, latest=(100.0, 100.0), offset=(0.0, 0.0))
    rows = {c["sparte"]: c for c in panel.async_contracts(hass)}
    assert "einspeisung_saldo" in rows["feed_in"] and "einspeisung_saldo" not in rows["electricity"]
    assert "oekostrom" in rows["electricity"] and "oekostrom" in rows["feed_in"]


# ---------- Konfiguration ----------

async def test_create_flow_and_errors(hass):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"name": "PV", "sparte": "feed_in", "anbieter": "NB", "tarif": "EEG", "beginn": "2024-03-15", "ende": "2044-12-31"})
    assert result["step_id"] == "einspeisung"
    bad = await hass.config_entries.flow.async_configure(result["flow_id"], {"einspeise_sensor": SENSOR, "abrechnungsjahr": "kalenderjahr"})
    assert bad["errors"] == {"verguetung": "verguetung_fehlt"}
    bad = await hass.config_entries.flow.async_configure(result["flow_id"], {"einspeise_sensor": SENSOR, "verguetung": 5, "abrechnungsjahr": "kalenderjahr"})
    assert bad["errors"] == {"verguetung": "verguetung_ungueltig"}
    bad = await hass.config_entries.flow.async_configure(result["flow_id"], {"einspeise_sensor": SENSOR, "verguetung": 0.08, "verguetung_2": 0.07, "abrechnungsjahr": "kalenderjahr"})
    assert bad["errors"] == {"anlage_kwp": "stufen_unvollstaendig"}
    ok = await hass.config_entries.flow.async_configure(result["flow_id"], {"einspeise_sensor": SENSOR, "verguetung": 0.08, "abrechnungsjahr": "kalenderjahr"})
    assert ok["type"] is FlowResultType.CREATE_ENTRY and ok["data"]["sparte"] == "feed_in"


async def test_the_rate_is_prefilled_from_a_single_strom_contract(hass, contract):
    from .test_coordinator import STROM
    await contract.setup({**STROM, "einspeiseverguetung": 0.0786}, latest=(100.0, 100.0), offset=(0.0, 0.0))
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"name": "PV", "sparte": "feed_in", "anbieter": "NB", "tarif": "EEG", "beginn": "2024-03-15", "ende": "2044-12-31"})
    default = next(k.description["suggested_value"] for k in result["data_schema"].schema if str(k) == "verguetung")
    assert default == 0.0786


async def test_options_flow_is_the_annual_reading_form_not_a_next_contract(hass, contract):
    entry, _ = await _setup(contract)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM and result["step_id"] == "jahresablesung"
    hass.config_entries.options.async_abort(result["flow_id"])


async def test_reconfigure_keeps_internal_state(hass, contract):
    entry, _ = await _setup(contract, {"_verguetung_letzter": 0.09, "_einspeisung_ab": "2025-01-01"})
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "reconfigure", "entry_id": entry.entry_id})
    assert result["type"] is FlowResultType.FORM
    hass.config_entries.flow.async_abort(result["flow_id"])


async def test_backup_roundtrip_keeps_feed_in_fields():
    from custom_components.tariffy.backup import sanitize_contract
    raw = {"title": "PV", "data": {**FEED, "_verguetung_letzter": 0.09, "_einspeisung_ab": "2025-01-01", "saldo_uebernehmen": True}, "options": {}}
    out = sanitize_contract(raw)["data"]
    for key in ("einspeise_sensor", "verguetung", "_verguetung_letzter", "_einspeisung_ab", "saldo_uebernehmen", "abrechnungsjahr"):
        assert out[key] == raw["data"][key]


# ---------- Jahresablesung ----------

def _meter(day: date) -> float:
    """Ein Zaehler, der seit 2026-01-01 jeden Tag 3 kWh zaehlt."""
    return 3.0 * (day - date(2026, 1, 1)).days


async def _historic(_hass, _eid, at):
    return (_meter(at), _meter(at))


class _Live:
    """Der neueste Stand folgt der (eingefrorenen) Uhr."""

    def __init__(self, freezer):
        self.freezer = freezer

    async def __call__(self, _hass, _eid):
        from homeassistant.util import dt as dt_util

        v = _meter(dt_util.now().date())
        return (v, v)


def _patches(freezer):
    return (
        patch("custom_components.tariffy.coordinator._get_historic_value", _historic),
        patch("custom_components.tariffy.coordinator._get_latest_sum", _Live(freezer)),
    )


async def _abl_setup(contract, hass, data=None):
    with_ = _patches(contract.freezer)
    for p in with_:
        p.start()
    entry, _ = await _setup(contract, data, latest=(0.0, 0.0), offset=(0.0, 0.0))
    return entry, with_


def _stop(patches):
    for p in patches:
        p.stop()


def _jahre(d):
    return {e["feed_in_jahr"]: e for e in (d.get("historie") or d.get("_historie") or []) if e.get("feed_in_jahr")}


async def test_reading_before_year_end_closes_the_year_there_and_the_rest_counts_next_year(hass, contract):
    entry, ps = await _abl_setup(contract, hass)
    try:
        await contract.advance_to("2026-12-09")
        assert await entry.runtime_data.async_jahresablesung_setzen(date(2026, 12, 9), _meter(date(2026, 12, 9))) is None
        d = await contract.advance_to("2026-12-10")
        jahr = _jahre(d)["2026-01-01"]
        assert jahr["ende"] == "2026-12-09" and jahr["eingespeist"] == 1026.0 and jahr["ablesung_datum"] == "2026-12-09"
        assert str(d["abrechnungsjahr_von"]) == "2026-12-10" and str(d["abrechnungsjahr_bis"]) == "2027-12-31"
        d = await contract.advance_to("2026-12-31")
        assert d["einspeisung_bisher"] == 66.0  # 3 kWh * 22 Tage nach dem Ablesetag
        d = await contract.advance_to("2027-01-05")
        assert len(_jahre(d)) == 1 and d["einspeisung_bisher"] == 3.0 * (date(2027, 1, 5) - date(2026, 12, 9)).days
    finally:
        _stop(ps)


async def test_reading_after_the_year_change_corrects_the_booked_year_idempotently(hass, contract):
    entry, ps = await _abl_setup(contract, hass, {"saldo_uebernehmen": True})
    try:
        d = await contract.advance_to("2027-01-10")
        assert _jahre(d)["2026-01-01"]["ende"] == "2026-12-31" and _jahre(d)["2026-01-01"]["eingespeist"] == 1095.0
        assert await entry.runtime_data.async_jahresablesung_setzen(date(2026, 12, 9), 1026.0) is None
        d = await contract.advance_to("2027-01-10")
        jahr = _jahre(d)["2026-01-01"]
        assert len(_jahre(d)) == 1 and jahr["ende"] == "2026-12-09" and jahr["eingespeist"] == 1026.0
        assert d["einspeisung_bisher"] == 3.0 * (date(2027, 1, 10) - date(2026, 12, 9)).days
        posten = [p for p in d["einmalposten"] if p.get("uebertrag")]
        assert len(posten) == 1 and str(posten[0]["datum"]).startswith("2026-12-10")  # der Uebertrag zieht mit um
        d = await contract.advance_to("2027-01-11")
        assert len(_jahre(d)) == 1 and len([p for p in d["einmalposten"] if p.get("uebertrag")]) == 1
    finally:
        _stop(ps)


async def test_reading_without_entry_changes_nothing(hass, contract):
    entry, ps = await _abl_setup(contract, hass)
    try:
        d = await contract.advance_to("2027-01-10")
        assert _jahre(d)["2026-01-01"]["ende"] == "2026-12-31" and str(d["abrechnungsjahr_von"]) == "2027-01-01"
    finally:
        _stop(ps)


async def test_invalid_readings_are_rejected(hass, contract):
    entry, ps = await _abl_setup(contract, hass, {"anlage_kwp": 10.0})
    try:
        await contract.advance_to("2027-03-01")
        run = entry.runtime_data.async_jahresablesung_setzen
        assert await run(date(2027, 3, 2), 100.0) == "invalid_date"  # Zukunft
        assert await run(date(2020, 1, 1), 100.0) == "invalid_date"  # in keinem Abrechnungsjahr
        assert "unter_anfang" in (await run(date(2027, 2, 1), 100.0))["rueckfrage"]["gruende"]  # weit unter dem Jahresanfang: Rueckfrage
        assert "zu_viel" in (await run(date(2027, 2, 1), 99999999.0))["rueckfrage"]["gruende"]  # unplausibel hoch: Rueckfrage
        assert await run(date(2027, 2, 1), -5.0) == "invalid_stand"  # sicher falsch: gesperrt
        assert await run(date(2027, 2, 1), None) == "invalid_stand"
        assert "jahresablesungen" not in entry.data
        assert await run(date(2027, 2, 1), _meter(date(2027, 2, 1))) is None
        assert await run(None, None) is None and "jahresablesungen" not in entry.data  # loeschen
    finally:
        _stop(ps)


async def test_reading_is_due_from_december_first_until_entered(hass, contract):
    entry, ps = await _abl_setup(contract, hass)
    try:
        assert (await contract.advance_to("2026-11-29"))["ablesung_faellig"] is False
        assert (await contract.advance_to("2026-12-01"))["ablesung_faellig"] is True
        await entry.runtime_data.async_jahresablesung_setzen(date(2026, 12, 1), _meter(date(2026, 12, 1)))
        assert (await contract.advance_to("2026-12-02"))["ablesung_faellig"] is False
        assert (await contract.advance_to("2026-12-02"))["jahresablesung"]["datum"] == "2026-12-01"
    finally:
        _stop(ps)


async def test_contract_year_variant_with_a_reading(hass, contract):
    entry, ps = await _abl_setup(contract, hass, {"abrechnungsjahr": "vertragsjahr", "beginn": "2025-03-15"})
    try:
        await contract.advance_to("2027-03-01")
        assert await entry.runtime_data.async_jahresablesung_setzen(date(2027, 3, 1), _meter(date(2027, 3, 1))) is None
        d = await contract.advance_to("2027-03-05")
        jahr = _jahre(d)["2026-03-15"]
        assert jahr["ende"] == "2027-03-01"
        assert str(d["abrechnungsjahr_von"]) == "2027-03-02"
    finally:
        _stop(ps)


async def test_meter_value_prefill_comes_from_a_valid_sensor_in_kwh(contract):
    _, d = await _setup(contract)
    assert d["einspeisung_zaehlerstand"] == 5820.0
    _, d = await _setup(contract, sensor_states={SENSOR: "unavailable"})
    assert d["einspeisung_zaehlerstand"] is None


async def test_options_form_prefills_today_and_the_sensor_value(hass, contract):
    entry, _ = await _setup(contract)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    defaults = {str(k): k.default() for k in result["data_schema"].schema if hasattr(k, "default") and callable(k.default)}
    assert defaults["ablese_datum"] == "2026-07-12" and defaults["ablese_stand"] == 5820.0
    hass.config_entries.options.async_abort(result["flow_id"])


async def test_websocket_saves_and_deletes_the_reading(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    from .test_preisverlauf import _call

    client = await hass_ws_client()
    entry, _ = await _setup(contract)
    ok = await _call(client, "jahresablesung_save", entry_id=entry.entry_id, datum="2026-07-01", stand=5000)
    assert ok["success"] and entry.data["jahresablesungen"][0]["datum"] == "2026-07-01"
    bad = await _call(client, "jahresablesung_save", entry_id=entry.entry_id, datum="2099-01-01", stand=5000)
    assert not bad["success"] and bad["error"]["code"] == "invalid_date"
    ok = await _call(client, "jahresablesung_save", entry_id=entry.entry_id)
    assert ok["success"] and "jahresablesungen" not in entry.data


# ---------- Vorjahre aus der Sensor-Historie, Ablesetag für Vorjahre ----------

STAT_AB = date(2023, 3, 2)


def _m2(day: date) -> float | None:
    """Ein Zaehler, der seit 2023-03-02 jeden Tag 3 kWh zaehlt (davor gibt es keine Statistik)."""
    return None if day < STAT_AB else 3.0 * (day - STAT_AB).days


async def _historic2(_hass, _eid, at):
    v = _m2(at)
    return (v, v)


async def _latest2(_hass, _eid):
    from homeassistant.util import dt as dt_util

    v = _m2(dt_util.now().date())
    return (v, v)


async def _first2(_hass, _eid, seit):
    return STAT_AB


async def _first_none(_hass, _eid, seit):
    return None


def _p2(first=_first2):
    return (
        patch("custom_components.tariffy.coordinator._get_historic_value", _historic2),
        patch("custom_components.tariffy.coordinator._get_latest_sum", _latest2),
        patch("custom_components.tariffy.coordinator._get_first_stat_day", first),
    )


async def _vj_setup(contract, data=None, first=_first2):
    ps = _p2(first)
    for p in ps:
        p.start()
    entry, _ = await _setup(contract, {"beginn": "2022-06-01", **(data or {})}, latest=(0.0, 0.0), offset=(0.0, 0.0))
    return entry, ps


def _rows(vs):
    return {r["key"][:4]: r for r in vs["jahre"]}


async def test_preview_lists_covered_years_and_marks_the_partial_and_uncovered_ones(contract):
    entry, ps = await _vj_setup(contract)
    try:
        vs = await entry.runtime_data.async_vorjahre_vorschau()
        r = _rows(vs)
        assert set(r) == {"2022", "2023", "2024", "2025"}
        assert r["2022"]["status"] == "keine_statistik" and r["2022"]["eingespeist"] is None
        assert r["2023"]["status"] == "neu" and r["2023"]["ab"] == "2023-03-02" and r["2023"]["eingespeist"] == 915.0
        assert r["2024"]["eingespeist"] == 1098.0 and r["2025"]["eingespeist"] == 1095.0 and r["2025"]["ab"] is None
        assert r["2025"]["verguetung"] == 87.93 and r["2025"]["messstelle"] == 100.01
        assert r["2025"]["saldo"] == pytest.approx(87.93 - 100.01)
        assert r["2023"]["messstelle"] == pytest.approx(round(305 * 0.274, 2))  # nur die Tage mit Statistik
        assert vs["satz"] == 0.0803 and vs["statistik_ab"] == "2023-03-02"
        assert not entry.data.get("_historie")  # nichts gespeichert
    finally:
        _stop(ps)


async def test_apply_saves_chosen_years_once_and_never_overwrites(contract):
    entry, ps = await _vj_setup(contract)
    try:
        run = entry.runtime_data
        assert await run.async_vorjahre_uebernehmen(["2023-01-01", "2024-01-01", "2022-06-01"]) == 2  # 2022 hat keine Statistik
        assert await run.async_vorjahre_uebernehmen(["2023-01-01", "2024-01-01"]) == 0  # idempotent
        hist = _jahre(entry.data)
        assert set(hist) == {"2023-01-01", "2024-01-01"}
        assert hist["2023-01-01"]["berechnet"] is True and hist["2023-01-01"]["teil_ab"] == "2023-03-02"
        assert hist["2024-01-01"]["abschlag"] is None and hist["2024-01-01"]["saldo"] == pytest.approx(1098 * 0.0803 - 366 * 0.274, abs=0.01)
        r = _rows(await run.async_vorjahre_vorschau())
        assert r["2023"]["status"] == "vorhanden" and r["2023"]["art"] == "berechnet" and r["2025"]["status"] == "neu"
        before = [dict(e) for e in entry.data["_historie"]]
        await contract.advance_to("2026-07-13")  # ein neuer Lauf aendert gespeicherte Jahre nicht
        assert [dict(e) for e in entry.data["_historie"]] == before
        assert [e["beginn"] for e in entry.data["_historie"]] == sorted(e["beginn"] for e in entry.data["_historie"])
    finally:
        _stop(ps)


async def test_existing_automatic_years_are_never_replaced_by_the_calculation(contract):
    entry, ps = await _vj_setup(contract)
    try:
        await contract.advance_to("2027-01-05")  # 2026 wird automatisch abgeschlossen
        r = _rows(await entry.runtime_data.async_vorjahre_vorschau())
        assert r["2026"]["status"] == "vorhanden" and r["2026"]["art"] == "automatisch"
        assert await entry.runtime_data.async_vorjahre_uebernehmen(["2026-01-01"]) == 0
    finally:
        _stop(ps)


async def test_no_statistics_and_missing_sensor_give_a_hint_not_an_error(hass, contract):
    entry, ps = await _vj_setup(contract, first=_first_none)
    try:
        r = _rows(await entry.runtime_data.async_vorjahre_vorschau())
        assert r["2024"]["status"] == "neu"  # der Zaehler hat Statistik, nur der erste Tag ist unbekannt
        assert r["2022"]["status"] == "keine_statistik" and r["2023"]["status"] == "keine_statistik"
    finally:
        _stop(ps)
    entry2, _ = await _setup(contract, {"einspeise_sensor": None})
    assert await entry2.runtime_data.async_vorjahre_vorschau() == "no_sensor"


async def test_preview_uses_the_secured_rate(hass, contract):
    entry, ps = await _vj_setup(contract, {"verguetung_sensor": SATZ})
    try:
        hass.states.async_set(SATZ, "0.1")
        await contract.advance_to("2026-07-13")
        hass.states.async_set(SATZ, "unavailable")
        vs = await entry.runtime_data.async_vorjahre_vorschau()
        assert vs["satz"] == 0.1 and vs["satz_quelle"] == "letzter"
    finally:
        _stop(ps)


async def test_contract_year_variant_preview(contract):
    entry, ps = await _vj_setup(contract, {"abrechnungsjahr": "vertragsjahr", "beginn": "2023-03-02"})
    try:
        r = (await entry.runtime_data.async_vorjahre_vorschau())["jahre"]
        assert [x["key"] for x in r] == ["2023-03-02", "2024-03-02", "2025-03-02"]
        assert all(x["status"] == "neu" and x["ab"] is None for x in r)
        assert r[0]["eingespeist"] == 3.0 * 366
    finally:
        _stop(ps)


async def test_reading_day_for_a_past_year_chains_into_the_following_years(contract):
    entry, ps = await _vj_setup(contract)
    try:
        run = entry.runtime_data
        await run.async_vorjahre_uebernehmen(["2023-01-01", "2024-01-01", "2025-01-01"])
        stand = _m2(date(2024, 12, 6))  # Stand am Ende des Ablesetags 2024-12-05
        assert await run.async_ablesung_vorschlag(date(2024, 12, 5)) == stand
        assert await run.async_jahresablesung_setzen(date(2024, 12, 5), stand) is None
        d = await contract.advance_to("2026-07-13")
        jahre = _jahre(d)
        assert jahre["2024-01-01"]["ende"] == "2024-12-05" and jahre["2024-01-01"]["ablesung_datum"] == "2024-12-05"
        assert "berechnet" not in jahre["2024-01-01"] and jahre["2024-01-01"]["eingespeist"] == _m2(date(2024, 12, 6)) - _m2(date(2024, 1, 1))
        assert jahre["2025-01-01"]["beginn"] == "2024-12-06" and jahre["2025-01-01"]["eingespeist"] == _m2(date(2026, 1, 1)) - stand
        assert jahre["2023-01-01"]["berechnet"] is True and jahre["2023-01-01"]["teil_ab"] == "2023-03-02"
        before = [dict(e) for e in d["historie"]]
        d = await contract.advance_to("2026-07-14")
        assert [dict(e) for e in d["historie"]] == before  # idempotent
        r = _rows(await run.async_vorjahre_vorschau())
        assert r["2024"]["art"] == "abgelesen"
    finally:
        _stop(ps)


async def test_reading_day_for_a_past_year_is_validated(contract):
    entry, ps = await _vj_setup(contract)
    try:
        run = entry.runtime_data
        r = await run.async_jahresablesung_setzen(date(2024, 12, 5), _m2(date(2024, 1, 1)) - 500)  # weit unter dem Jahresanfang
        assert r["rueckfrage"]["gruende"] == ["unter_anfang"]
        r = await run.async_jahresablesung_setzen(date(2024, 12, 5), _m2(date(2025, 1, 1)) + 500)  # weit ueber dem Ende des Jahres
        assert "ueber_ende" in r["rueckfrage"]["gruende"]
        assert await run.async_jahresablesung_setzen(date(2027, 1, 1), 1.0) == "invalid_date"
        assert "jahresablesungen" not in entry.data
        assert await run.async_jahresablesung_setzen(date(2024, 12, 5), _m2(date(2024, 12, 6))) is None
    finally:
        _stop(ps)


async def test_websocket_commands_are_admin_only_and_work(frontend_env, contract, hass, hass_ws_client, hass_read_only_access_token):  # noqa: F811
    from .test_preisverlauf import _call

    client = await hass_ws_client()
    viewer = await hass_ws_client(access_token=hass_read_only_access_token)
    entry, ps = await _vj_setup(contract)
    try:
        vs = await _call(client, "vorjahre_vorschau", entry_id=entry.entry_id)
        assert vs["success"] and len(vs["result"]["jahre"]) == 4
        ok = await _call(client, "vorjahre_uebernehmen", entry_id=entry.entry_id, keys=["2024-01-01"])
        assert ok["success"] and ok["result"]["gespeichert"] == 1
        sug = await _call(client, "ablesung_vorschlag", entry_id=entry.entry_id, datum="2024-12-05")
        assert sug["result"]["stand"] == _m2(date(2024, 12, 6))
        for kind, extra in (("vorjahre_vorschau", {}), ("vorjahre_uebernehmen", {"keys": []}), ("ablesung_vorschlag", {"datum": "2024-12-05"})):
            res = await _call(viewer, kind, entry_id=entry.entry_id, **extra)
            assert not res["success"] and res["error"]["code"] == "unauthorized"
    finally:
        _stop(ps)


async def test_other_sparten_have_no_calculated_years_and_backup_keeps_the_new_keys(contract):
    from custom_components.tariffy.backup import sanitize_contract
    from .test_coordinator import STROM

    entry, _ = await contract.setup(STROM, latest=(100.0, 100.0), offset=(0.0, 0.0))
    assert await entry.runtime_data.async_vorjahre_vorschau() == "not_available"
    out = sanitize_contract({"title": "PV", "data": {**FEED, "jahresablesungen": [{"jahr": "2025-01-01", "datum": "2025-12-05", "stand": 1.0}]}})
    assert out["data"]["jahresablesungen"][0]["datum"] == "2025-12-05"


# ---------- Korrekturen nach Rueckmeldung zu 1.36.0-rc.1 (Issue 200) ----------

U_BEGINN = date(2025, 4, 9)
U_ERSTE_STAT = date(2025, 6, 20)
USER_DATA = {
    "beginn": "2025-04-09", "ende": None, "einspeise_start_wert": 0.0, "verguetung": 0.0794, "verguetung_2": 0.0688,
    "anlage_kwp": 12.015, "stufe_grenze_kwp": 10.0, "messstelle_tag": 0.137, "ohne_abschlag": False, "abschlag": 41.0,
    "_abschlag_verlauf": [{"ab": "2025-04-09", "betrag": 66.0}, {"ab": "2026-01-01", "betrag": 41.0}],
}


def _lin(day: date, a: date, va: float, b: date, vb: float) -> float:
    return va + (vb - va) * (day - a).days / (b - a).days


def _u_meter(day: date) -> float:
    """Der Zaehler des Nutzers: 0 am Vertragsbeginn, 3175.74 bei Start der Statistik, 4611.57 am 31.12.2025, 9787.29 am 18.12.2026."""
    if day <= U_ERSTE_STAT:
        return _lin(day, U_BEGINN, 0.0, U_ERSTE_STAT, 3175.74)
    if day <= date(2026, 1, 1):
        return _lin(day, U_ERSTE_STAT, 3175.74, date(2026, 1, 1), 4611.57)
    return _lin(day, date(2026, 1, 1), 4611.57, date(2026, 12, 18), 9787.29)


async def _u_hist(_hass, _eid, at):
    # wie das echte _get_historic_value: vor der Statistik kommt (fehlerhaft) der erste spaetere Wert zurueck
    v = round(_u_meter(max(at, U_ERSTE_STAT)), 2)
    return (v, v)


async def _u_latest(_hass, _eid):
    from homeassistant.util import dt as dt_util

    v = round(_u_meter(dt_util.now().date()), 2)
    return (v, v)


async def _u_first(_hass, _eid, seit):
    return max(seit, U_ERSTE_STAT)


def _u_patches(first=_u_first):
    return (
        patch("custom_components.tariffy.coordinator._get_historic_value", _u_hist),
        patch("custom_components.tariffy.coordinator._get_latest_sum", _u_latest),
        patch("custom_components.tariffy.coordinator._get_first_stat_day", first),
    )


async def _u_setup(contract, data=None, today="2026-12-18", first=_u_first):
    ps = _u_patches(first)
    for p in ps:
        p.start()
    entry, d = await _setup(contract, {**USER_DATA, **(data or {})}, today=today, latest=(0.0, 0.0), offset=(0.0, 0.0),
                            sensor_states={SENSOR: "9787.29"})
    return entry, d, ps


async def test_contract_without_end_runs_and_has_no_reminder_or_remaining_term(contract):
    entry, d, ps = await _u_setup(contract)
    try:
        assert d["restlaufzeit"] is None and d["erinnerung_datum"] is None and d["erinnerung_aktiv"] is False
        assert d["abrechnungsjahr_von"] == date(2026, 1, 1) and d["abrechnungsjahr_bis"] == date(2026, 12, 31)
        assert d["einspeisung_bisher"] == pytest.approx(5175.72, abs=0.05)
    finally:
        _stop(ps)


async def test_the_flow_accepts_a_feed_in_contract_without_end_and_minimum_term(hass):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"name": "PV", "sparte": "feed_in", "anbieter": "NB", "tarif": "EEG", "beginn": "2025-04-09"})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"einspeise_sensor": SENSOR, "verguetung": 0.08, "abrechnungsjahr": "kalenderjahr"})
    assert result["type"] == FlowResultType.CREATE_ENTRY
    assert "ende" not in result["data"] or not result["data"]["ende"]


async def test_the_payment_history_decides_the_balance_of_the_running_year(contract):
    entry, d, ps = await _u_setup(contract)
    try:
        assert d["ausgezahlt_bisher"] == pytest.approx(41.0 * ei.monate(date(2026, 1, 1), date(2026, 12, 18)), abs=0.05)
        assert -125 < d["einspeisung_saldo"] < -118
        assert d["zahlweise"] == "monthly" and d["abschlag_je_zahlung"] == 41.0 and d["abschlag_geplant"] is None
        assert [(x["ab"], x["betrag_je_zahlung"]) for x in d["abschlagsverlauf"]] == [("2025-04-09", 66.0), ("2026-01-01", 41.0)]
    finally:
        _stop(ps)


async def test_preview_uses_the_start_value_and_the_payment_history_for_the_first_year(contract):
    entry, d, ps = await _u_setup(contract)
    try:
        vs = await entry.runtime_data.async_vorjahre_vorschau()
        z = vs["jahre"][0]
        assert z["key"] == "2025-04-09" and z["status"] == "neu"
        assert z["eingespeist"] == 4611.57 and z["ab"] is None  # Stand am Jahresende minus Startwert, nicht die Statistik
        assert z["hinweis"] == "statistik_weicht_ab" and vs["hinweis"] == "statistik_weicht_ab"
        soll = round(66.0 * ei.monate(date(2025, 4, 9), date(2025, 12, 31)), 2)
        assert z["ausgezahlt"] == soll and vs["abschlaege"] is True
        assert z["saldo"] == pytest.approx(z["verguetung"] - z["messstelle"] - soll, abs=0.01)
        assert await entry.runtime_data.async_vorjahre_uebernehmen(["2025-04-09"]) == 1
        e = _jahre(entry.data)["2025-04-09"]
        assert e["eingespeist"] == 4611.57 and e["ausgezahlt"] == soll and "teil_ab" not in e and e["berechnet"] is True
    finally:
        _stop(ps)


async def test_a_late_statistic_is_never_taken_for_the_start_of_the_year(contract):
    """Ohne Startwert: die Statistik beginnt am 20.06., der Fallback von _get_historic_value liefert dann den Wert vom 20.06.
    als 'Jahresanfang' (so kam im Feld 1435,83 statt 4611,57 heraus). Das Jahr zaehlt nur ab dem ersten Statistiktag."""
    entry, d, ps = await _u_setup(contract, {"einspeise_start_wert": None})
    try:
        z = (await entry.runtime_data.async_vorjahre_vorschau())["jahre"][0]
        assert z["status"] == "neu" and z["ab"] == "2025-06-20"
        assert z["eingespeist"] == pytest.approx(4611.57 - 3175.74, abs=0.05)
        assert await entry.runtime_data.async_vorjahre_uebernehmen(["2025-04-09"]) == 1
        assert _jahre(entry.data)["2025-04-09"]["teil_ab"] == "2025-06-20"
    finally:
        _stop(ps)


async def test_a_year_entirely_before_the_statistic_has_no_statistic(contract):
    entry, d, ps = await _u_setup(contract, {"einspeise_start_wert": None, "beginn": "2024-02-01", "_abschlag_verlauf": None})
    try:
        rows = {r["key"]: r for r in (await entry.runtime_data.async_vorjahre_vorschau())["jahre"]}
        assert rows["2024-02-01"]["status"] == "keine_statistik" and rows["2024-02-01"]["eingespeist"] is None
        assert rows["2025-01-01"]["ab"] == "2025-06-20"
    finally:
        _stop(ps)


async def test_rollover_closes_the_year_with_the_start_value_and_the_payment_history(contract):
    entry, d, ps = await _u_setup(contract, today="2025-12-20")
    try:
        d = await contract.advance_to("2026-01-02")
        e = _jahre(d)["2025-04-09"]
        assert e["eingespeist"] == 4611.57 and "teil_ab" not in e
        assert e["ausgezahlt"] == round(66.0 * ei.monate(date(2025, 4, 9), date(2025, 12, 31)), 2)
        assert e["automatisch"] is True
    finally:
        _stop(ps)


async def _u_gebucht(contract, **kw):
    entry, d, ps = await _u_setup(contract, **kw)
    assert await entry.runtime_data.async_vorjahre_uebernehmen(["2025-04-09"]) == 1
    return entry, ps


async def test_values_from_the_statement_override_and_are_never_overwritten(contract):
    entry, ps = await _u_gebucht(contract)
    try:
        run = entry.runtime_data
        r = await run.async_jahr_abrechnung_setzen("2025-04-09", {"eingespeist": 4611, "verguetung": "357.92", "messstelle": 29.32, "ausgezahlt": 471.0})
        assert r == {}
        e = _jahre(entry.data)["2025-04-09"]
        assert e["abrechnung"] is True and e["verguetung"] == 357.92 and e["ausgezahlt"] == 471.0
        assert e["saldo"] == pytest.approx(357.92 - 29.32 - 471.0, abs=0.005)
        before = dict(e)
        d = await contract.advance_to("2027-01-05")  # Jahreswechsel und eine Ablesung aendern die Werte nicht
        assert await run.async_jahresablesung_setzen(date(2025, 12, 4), _u_meter(date(2025, 12, 5))) is None
        d = await contract.advance_to("2027-01-06")
        e2 = _jahre(d)["2025-04-09"]
        assert (e2["verguetung"], e2["messstelle"], e2["ausgezahlt"], e2["saldo"], e2["eingespeist"]) == (
            before["verguetung"], before["messstelle"], before["ausgezahlt"], before["saldo"], before["eingespeist"])
        assert e2["abrechnung"] is True and e2["ende"] == "2025-12-04" and e2["ablesung_datum"] == "2025-12-04"
        assert _jahre(d)["2026-01-01"]["beginn"] == "2025-12-05"  # das Folgejahr zieht nach
    finally:
        _stop(ps)


async def test_empty_fields_stay_and_the_amount_alone_recalculates_the_remuneration(contract):
    entry, ps = await _u_gebucht(contract)
    try:
        run = entry.runtime_data
        vorher = dict(_jahre(entry.data)["2025-04-09"])
        assert await run.async_jahr_abrechnung_setzen("2025-04-09", {"messstelle": 30.0, "verguetung": ""}) == {}
        e = _jahre(entry.data)["2025-04-09"]
        assert e["messstelle"] == 30.0 and e["verguetung"] == vorher["verguetung"] and e["eingespeist"] == vorher["eingespeist"]
        assert await run.async_jahr_abrechnung_setzen("2025-04-09", {"eingespeist": 4000}) == {}
        e = _jahre(entry.data)["2025-04-09"]
        assert e["eingespeist"] == 4000.0 and e["verguetung"] == round(4000 * e["arbeitspreis"], 2)
    finally:
        _stop(ps)


async def test_statement_values_are_validated(contract):
    entry, ps = await _u_gebucht(contract)
    try:
        run = entry.runtime_data
        for bad in ({"eingespeist": -1}, {"verguetung": "abc"}, {"messstelle": float("nan")}, {"ausgezahlt": float("inf")}, {}, {"eingespeist": ""}):
            assert await run.async_jahr_abrechnung_setzen("2025-04-09", bad) == "invalid_value", bad
        assert await run.async_jahr_abrechnung_setzen("1999-01-01", {"eingespeist": 1}) == "invalid_date"
        assert "abrechnung" not in _jahre(entry.data)["2025-04-09"]
        # eine unmoegliche Menge wird gespeichert, aber gemeldet
        assert await run.async_jahr_abrechnung_setzen("2025-04-09", {"eingespeist": 99999}) == {"warnung": "menge_unplausibel"}
    finally:
        _stop(ps)


async def test_reset_returns_the_year_to_the_calculation(contract):
    entry, ps = await _u_gebucht(contract)
    try:
        run = entry.runtime_data
        await run.async_jahr_abrechnung_setzen("2025-04-09", {"eingespeist": 1000, "verguetung": 10, "messstelle": 1, "ausgezahlt": 1})
        assert await run.async_jahr_abrechnung_setzen("2025-04-09", None, True) == {}
        d = await contract.advance_to("2026-12-19")
        e = _jahre(d)["2025-04-09"]
        assert "abrechnung" not in e and "neu_rechnen" not in e and e["eingespeist"] == 4611.57 and e["berechnet"] is True
        assert e["ausgezahlt"] == round(66.0 * ei.monate(date(2025, 4, 9), date(2025, 12, 31)), 2)
    finally:
        _stop(ps)


async def test_carry_over_follows_a_corrected_statement(contract):
    entry, d, ps = await _u_setup(contract, {"saldo_uebernehmen": True, "beginn": "2024-01-01", "einspeise_start_wert": None, "_abschlag_verlauf": None})
    try:
        run = entry.runtime_data
        assert await run.async_vorjahre_uebernehmen(["2025-01-01"]) == 1
        assert await run.async_jahr_abrechnung_setzen("2025-01-01", {"verguetung": 400.0, "messstelle": 50.0, "ausgezahlt": 100.0}) == {}
        posten = [x for x in entry.data["_einmalposten"] if x.get("uebertrag")]
        assert [(x["datum"], x["betrag"]) for x in posten] == [("2026-01-01", 250.0)]
    finally:
        _stop(ps)


async def test_statement_websocket_is_admin_only(frontend_env, contract, hass, hass_ws_client, hass_read_only_access_token):  # noqa: F811
    from .test_preisverlauf import _call

    client = await hass_ws_client()
    viewer = await hass_ws_client(access_token=hass_read_only_access_token)
    entry, ps = await _u_gebucht(contract)
    try:
        ok = await _call(client, "jahr_abrechnung_save", entry_id=entry.entry_id, jahr="2025-04-09", values={"eingespeist": 99999})
        assert ok["success"] and ok["result"]["warnung"] == "menge_unplausibel"
        res = await _call(client, "jahr_abrechnung_save", entry_id=entry.entry_id, jahr="2025-04-09", reset=True)
        assert res["success"]
        no = await _call(viewer, "jahr_abrechnung_save", entry_id=entry.entry_id, jahr="2025-04-09", values={"eingespeist": 1})
        assert not no["success"] and no["error"]["code"] == "unauthorized"
        bad = await _call(client, "jahr_abrechnung_save", entry_id=entry.entry_id, jahr="2025-04-09", values={"eingespeist": -5})
        assert not bad["success"] and bad["error"]["code"] == "invalid_value"
    finally:
        _stop(ps)


async def test_the_other_sparten_have_no_statement_correction(contract):
    from .test_coordinator import STROM

    entry, _ = await contract.setup(STROM, latest=(100.0, 100.0), offset=(0.0, 0.0))
    assert await entry.runtime_data.async_jahr_abrechnung_setzen("2025-01-01", {"eingespeist": 1}) == "not_available"


# ---------- Gesamtzahlen seit Beginn ----------

def test_totals_add_booked_years_and_the_running_year():
    hist = [
        {"feed_in_jahr": "2025-04-09", "eingespeist": 4611.57, "verguetung": 357.92, "messstelle": 29.32, "ausgezahlt": 471.0, "saldo": -142.4, "abrechnung": True},
        {"feed_in_jahr": "2024-01-01", "eingespeist": 1128.0, "verguetung": 91.44, "messstelle": 0.0, "ausgezahlt": None, "saldo": 91.44},
        {"sparte": "feed_in", "bezeichnung": "ohne Jahr"},  # kein Abrechnungsjahr: wird nicht mitgezaehlt
    ]
    g = ei.gesamt(hist, {"eingespeist": 5175.72, "verguetung": 401.7, "messstelle": 48.22, "ausgezahlt": 473.9})
    assert g["jahre_gesamt"] == 3 and g["jahre_ohne_menge"] == 0
    assert g["einspeisung_gesamt_kwh"] == pytest.approx(4611.57 + 1128.0 + 5175.72, abs=0.01)
    assert g["verguetung_gesamt"] == pytest.approx(357.92 + 91.44 + 401.7, abs=0.01)
    assert g["messstelle_gesamt"] == pytest.approx(29.32 + 48.22, abs=0.01)
    assert g["saldo_gesamt"] == pytest.approx(357.92 - 29.32 - 471.0 + 91.44 + 401.7 - 48.22 - 473.9, abs=0.02)


def test_totals_skip_unknown_values_and_count_years_without_amount():
    g = ei.gesamt([{"feed_in_jahr": "2023-01-01", "eingespeist": None, "verguetung": None, "messstelle": 10.0, "ausgezahlt": 5.0},
                   {"feed_in_jahr": "2024-01-01", "eingespeist": 100.0, "verguetung": 8.0, "messstelle": 1.0, "ausgezahlt": 0.0}], None)
    assert g["jahre_gesamt"] == 2 and g["jahre_ohne_menge"] == 1
    assert g["einspeisung_gesamt_kwh"] == 100.0 and g["saldo_gesamt"] == 7.0  # ein Jahr ohne Verguetung geht nicht in den Saldo ein


def test_totals_carry_overs_do_not_count_twice():
    # der Saldo eines Jahres enthaelt den Uebertrag des Vorjahres; die Gesamtsumme rechnet aus den Einzelwerten
    hist = [{"feed_in_jahr": "2024-01-01", "eingespeist": 100.0, "verguetung": 10.0, "messstelle": 0.0, "ausgezahlt": 0.0, "saldo": 10.0},
            {"feed_in_jahr": "2025-01-01", "eingespeist": 100.0, "verguetung": 10.0, "messstelle": 0.0, "ausgezahlt": 0.0, "saldo": 20.0}]
    assert ei.gesamt(hist, None)["saldo_gesamt"] == 20.0


def test_totals_without_any_year_are_unknown():
    g = ei.gesamt([], None)
    assert g["einspeisung_gesamt_kwh"] is None and g["saldo_gesamt"] is None and g["jahre_gesamt"] == 0


async def test_totals_in_the_coordinator_data_and_the_sensor(hass, contract):
    entry, d, ps = await _u_setup(contract)
    try:
        assert await entry.runtime_data.async_vorjahre_uebernehmen(["2025-04-09"]) == 1
        assert await entry.runtime_data.async_jahr_abrechnung_setzen(
            "2025-04-09", {"eingespeist": 4611.57, "verguetung": 357.92, "messstelle": 29.32, "ausgezahlt": 471.0}) == {}
        d = await contract.advance_to("2026-12-19")
        assert d["jahre_gesamt"] == 2
        assert d["einspeisung_gesamt_kwh"] == pytest.approx(4611.57 + d["einspeisung_bisher"], abs=0.01)
        assert d["verguetung_gesamt"] == pytest.approx(357.92 + d["verguetung_bisher"], abs=0.01)
        reg = er.async_get(hass)
        sid = next(e.entity_id for e in er.async_entries_for_config_entry(reg, entry.entry_id) if e.unique_id.endswith("_einspeisung_gesamt"))
        st = hass.states.get(sid)
        assert float(st.state) == pytest.approx(d["einspeisung_gesamt_kwh"], abs=0.01)
        assert st.attributes["unit_of_measurement"] == "kWh" and "state_class" in st.attributes
        assert st.attributes["verguetung_gesamt"] == d["verguetung_gesamt"] and st.attributes["saldo_gesamt"] == d["saldo_gesamt"]
        assert "identifier" not in str(st.attributes).lower()
    finally:
        _stop(ps)


async def test_other_sparten_get_no_total_sensor_or_fields(hass, contract):
    from .test_coordinator import STROM

    entry, d = await contract.setup(STROM, latest=(100.0, 100.0), offset=(0.0, 0.0))
    assert "jahre_gesamt" not in d and "einspeisung_gesamt_kwh" not in d
    reg = er.async_get(hass)
    assert not [e for e in er.async_entries_for_config_entry(reg, entry.entry_id) if e.unique_id.endswith("einspeisung_gesamt")]


# ---------- Jahresablesung: der Sensor ist nur eine Gegenprobe ----------

def _user_sensor(day: date) -> float:
    """Der Sensor des Nutzers: 0 zum 2024-01-01, 1127,60 zum 2025-01-01, 3692,13 zum 2026-01-01, danach 7,3 kWh pro Tag."""
    pts = [(date(2024, 1, 1), 0.0), (date(2025, 1, 1), 1127.60), (date(2026, 1, 1), 3692.13)]
    if day <= pts[0][0]:
        return 0.0
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        if day <= d1:
            return v0 + (v1 - v0) * (day - d0).days / (d1 - d0).days
    return pts[-1][1] + 7.3 * (day - pts[-1][0]).days


async def _historic_user(_hass, _eid, at):
    v = _user_sensor(at)
    return (v, v)


async def _latest_user(_hass, _eid):
    from homeassistant.util import dt as dt_util

    v = _user_sensor(dt_util.now().date())
    return (v, v)


async def _first_user(_hass, _eid, seit):
    return date(2024, 1, 1)


async def _user_setup(contract, data=None):
    ps = (
        patch("custom_components.tariffy.coordinator._get_historic_value", _historic_user),
        patch("custom_components.tariffy.coordinator._get_latest_sum", _latest_user),
        patch("custom_components.tariffy.coordinator._get_first_stat_day", _first_user),
    )
    for p in ps:
        p.start()
    entry, _ = await _setup(contract, {"beginn": "2024-01-01", **(data or {})}, latest=(0.0, 0.0), offset=(0.0, 0.0))
    return entry, ps


async def test_grid_meter_readings_that_differ_slightly_from_the_sensor_are_accepted_in_both_directions(contract):
    entry, ps = await _user_setup(contract)
    try:
        await contract.advance_to("2026-01-15")
        await entry.runtime_data.async_vorjahre_uebernehmen(["2024-01-01", "2025-01-01"])
        run = entry.runtime_data.async_jahresablesung_setzen
        # 2024: der Sensor steht 16,6 kWh HOEHER als der Zaehler des Netzbetreibers (29.12.: ca. 1127, gemeldet 1111)
        assert await run(date(2024, 12, 29), 1111.0) is None
        # 2025: der Sensor steht 23,9 kWh NIEDRIGER als der gemeldete Stand (3692,13 gegen 3716)
        assert await run(date(2025, 12, 31), 3716.0) is None
        assert sorted(e["jahr"] for e in entry.data["jahresablesungen"]) == ["2024-01-01", "2025-01-01"]
        d = await contract.advance_to("2026-02-01")
        jahre = _jahre(d)
        assert jahre["2024-01-01"]["eingespeist"] == 1111.0  # Stand - Stand zum Jahresanfang (Sensor 0)
        assert jahre["2025-01-01"]["beginn"] == "2024-12-30" and jahre["2025-01-01"]["eingespeist"] == 2605.0  # 3716 - 1111: das Folgejahr startet beim gemeldeten Stand
        # nur Anzeige: Sensor am Ablesetag und Abweichung, Jahresmenge laut Sensor zwischen zwei Ablesungen
        s24, s25 = round(_user_sensor(date(2024, 12, 30)), 2), round(_user_sensor(date(2026, 1, 1)), 2)
        assert jahre["2024-01-01"]["sensor_stand"] == s24 and "sensor_menge" not in jahre["2024-01-01"]
        assert jahre["2025-01-01"]["sensor_stand"] == s25 == 3692.13
        assert jahre["2025-01-01"]["zaehler_menge"] == 2605.0 and jahre["2025-01-01"]["sensor_menge"] == round(s25 - s24, 2)
        assert d["jahresablesung"]["stand"] == 3716.0 and d["jahresablesung"]["sensor_stand"] == 3692.13
    finally:
        _stop(ps)


async def test_large_differences_to_the_sensor_ask_with_the_numbers_and_save_on_confirmation(contract):
    entry, ps = await _user_setup(contract)
    try:
        run = entry.runtime_data.async_jahresablesung_setzen
        r = await run(date(2025, 12, 31), 3692.13 + 500.0)  # weit ueber dem Sensor am Jahresende
        q = r["rueckfrage"]
        assert q["gruende"] == ["ueber_ende"] and q["stand"] == 4192.13
        assert q["ende"] == pytest.approx(3692.13, abs=0.01) and q["ende_datum"] == "2026-01-01" and q["toleranz"] == 50.0
        assert q["anfang"] == pytest.approx(1127.60, abs=0.01) and q["anfang_datum"] == "2025-01-01"
        assert "jahresablesungen" not in entry.data  # nichts gespeichert
        assert await run(date(2025, 12, 31), 3692.13 + 500.0, True) is None  # bestaetigt
        assert entry.data["jahresablesungen"][0]["stand"] == 4192.13
    finally:
        _stop(ps)


async def test_the_tolerance_is_the_larger_of_50_kwh_and_3_percent_of_the_sensor(contract):
    entry, ps = await _user_setup(contract)
    try:
        run = entry.runtime_data.async_jahresablesung_setzen
        ende = 3692.13
        assert "rueckfrage" in await run(date(2025, 12, 31), ende + 0.03 * ende + 2.0)  # knapp ueber 3 %
        assert await run(date(2025, 12, 31), ende + 0.03 * ende - 2.0) is None  # knapp darunter
        # unter dem Jahresanfang (Sensor 1127,60): bis 50 kWh drunter ist in Ordnung
        assert await run(date(2025, 12, 31), 1127.60 - 40.0) is None
        assert "unter_anfang" in (await run(date(2025, 12, 31), 1127.60 - 60.0))["rueckfrage"]["gruende"]
    finally:
        _stop(ps)


async def test_clearly_wrong_readings_stay_blocked_even_when_confirmed(contract):
    entry, ps = await _user_setup(contract)
    try:
        run = entry.runtime_data.async_jahresablesung_setzen
        assert await run(date(2025, 12, 31), -1.0, True) == "invalid_stand"
        assert await run(date(2025, 12, 31), float("nan"), True) == "invalid_stand"
        assert await run(date(2099, 1, 1), 100.0, True) == "invalid_date"
        assert await run(date(2020, 1, 1), 100.0, True) == "invalid_date"
        assert "jahresablesungen" not in entry.data
    finally:
        _stop(ps)


async def test_websocket_jahresablesung_save_asks_with_numbers_and_saves_on_confirmation(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    from .test_preisverlauf import _call

    client = await hass_ws_client()
    entry, ps = await _user_setup(contract)
    try:
        await contract.advance_to("2026-01-15")
        res = await _call(client, "jahresablesung_save", entry_id=entry.entry_id, datum="2025-12-31", stand=4192.13)
        assert not res["success"] and res["error"]["code"] == "stand_abweichung"
        import json

        q = json.loads(res["error"]["message"])
        assert q["gruende"] == ["ueber_ende"] and q["ende"] == pytest.approx(3692.13, abs=0.01)
        res = await _call(client, "jahresablesung_save", entry_id=entry.entry_id, datum="2025-12-31", stand=4192.13, bestaetigt=True)
        assert res["success"]
    finally:
        _stop(ps)


async def test_reading_entered_later_for_an_already_booked_year_recalculates_it(contract):
    entry, ps = await _vj_setup(contract)
    try:
        run = entry.runtime_data
        await run.async_vorjahre_uebernehmen(["2023-01-01", "2024-01-01", "2025-01-01"])
        d = await contract.advance_to("2026-07-13")
        vorher = _jahre(d)["2025-01-01"]
        assert "ablesung_datum" not in vorher
        stand = _m2(date(2026, 1, 1)) - 25.0  # der Netzbetreiber meldet 25 kWh weniger als der Sensor zeigt
        assert await run.async_jahresablesung_setzen(date(2025, 12, 31), stand, True) is None
        d = await contract.advance_to("2026-07-14")
        jahr = _jahre(d)["2025-01-01"]
        assert jahr["ablesung_datum"] == "2025-12-31" and jahr["ablesung_stand"] == round(stand, 2)
        assert jahr["eingespeist"] != vorher["eingespeist"]
        before = [dict(e) for e in d["historie"]]
        d = await contract.advance_to("2026-07-15")
        assert [dict(e) for e in d["historie"]] == before  # danach idempotent
    finally:
        _stop(ps)
