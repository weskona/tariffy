"""Steuer-Helfer (Issue 225): Thema, absetzbarer Anteil und Beleg sammeln und nach Jahr und Thema sortieren."""

from __future__ import annotations

from datetime import date

import pytest

from custom_components.tariffy import panel, steuer
from custom_components.tariffy.diagnostics import TO_REDACT, async_get_config_entry_diagnostics

from .test_coordinator import STROM
from .test_panel import GOLDEN, frontend_env  # noqa: F401  (fixture)
from .test_reconfigure import _contract, _reconfigure
from .test_zahlweise import INSURANCE

HEUTE = date(2026, 7, 12)


async def _call(client, kind, **extra):
    await client.send_json_auto_id({"type": f"tariffy/{kind}", **extra})
    return await client.receive_json()


# ---------------------------------------------------------------- Einmalposten
async def test_an_item_keeps_its_tax_fields(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(STROM, **GOLDEN)
    reply = await _call(
        client, "einmal_save", entry_id=entry.entry_id,
        values={"bezeichnung": "Fliesenleger", "betrag": -500, "datum": "2026-03-14", "thema": " Handwerkerleistungen ",
                "absetzbar": "200,5", "absetzbar_art": "betrag", "beleg": "fliesen.pdf"},
    )
    assert reply["success"] is True
    assert entry.data["_einmalposten"] == [
        {"bezeichnung": "Fliesenleger", "betrag": -500.0, "datum": "2026-03-14", "thema": "Handwerkerleistungen",
         "beleg": "fliesen.pdf", "absetzbar": 200.5, "absetzbar_art": "betrag"}
    ]
    await hass.async_block_till_done()
    assert entry.runtime_data.data["einmalposten"][0]["thema"] == "Handwerkerleistungen"


async def test_an_item_without_tax_fields_is_stored_exactly_as_before(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(STROM, **GOLDEN)
    await _call(client, "einmal_save", entry_id=entry.entry_id,
                values={"bezeichnung": "Bonus", "betrag": 10, "datum": "2026-02-01", "thema": "", "beleg": "", "absetzbar": ""})
    assert entry.data["_einmalposten"] == [{"bezeichnung": "Bonus", "betrag": 10.0, "datum": "2026-02-01"}]


@pytest.mark.parametrize(
    "extra",
    [{"absetzbar": -1}, {"absetzbar": "abc"}, {"absetzbar": 101, "absetzbar_art": "prozent"}, {"absetzbar": 5, "absetzbar_art": "x"}],
)
async def test_bad_deductible_values_are_refused(frontend_env, contract, hass, hass_ws_client, extra):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(STROM, **GOLDEN)
    reply = await _call(client, "einmal_save", entry_id=entry.entry_id,
                        values={"bezeichnung": "X", "betrag": -5, "thema": "T", **extra})
    assert reply["success"] is False and reply["error"]["code"] == "invalid_absetzbar"
    assert "_einmalposten" not in entry.data


async def test_only_administrators_get_theme_and_receipt(frontend_env, contract, hass):  # noqa: F811
    posten = [{"bezeichnung": "Handwerker", "betrag": -90.0, "datum": "2026-02-01", "thema": "Haushalt", "beleg": "r-17.pdf"}]
    entry, _ = await contract.setup({**STROM, "_einmalposten": posten, "_steuer": {"thema": "Strom", "prozent": 20}}, **GOLDEN)
    admin = panel.contract_payload(hass, entry, admin=True)
    gast = panel.contract_payload(hass, entry, admin=False)
    assert admin["einmalposten"][0]["thema"] == "Haushalt" and admin["einmalposten"][0]["beleg"] == "r-17.pdf"
    assert admin["steuer"] == {"thema": "Strom", "prozent": 20.0}
    assert gast["einmalposten"] == [{"bezeichnung": "Handwerker", "betrag": -90.0, "datum": "2026-02-01"}]
    assert "steuer" not in gast
    assert "Haushalt" not in str(gast) and "r-17.pdf" not in str(gast)


async def test_a_contract_without_tax_fields_has_an_unchanged_payload(frontend_env, contract, hass):  # noqa: F811
    posten = [{"bezeichnung": "Bonus", "betrag": 10.0, "datum": "2026-02-01"}]
    entry, base = await contract.setup({**STROM, "_einmalposten": posten}, **GOLDEN)
    for admin in (True, False):
        payload = panel.contract_payload(hass, entry, admin=admin)
        assert "steuer" not in payload
        assert payload["einmalposten"] == posten
    assert base["einmal_summe"] == 10.0 and base["kosten_gesamt"] == pytest.approx(base["kosten_bisher"] - 10.0, abs=0.01)


async def test_theme_receipt_and_marking_never_reach_the_diagnostics(hass, contract):
    posten = [{"bezeichnung": "Handwerker", "betrag": -90.0, "datum": "2026-02-01", "thema": "GeheimesThema", "beleg": "geheim.pdf"}]
    entry, _ = await contract.setup({**STROM, "_einmalposten": posten, "_steuer": {"thema": "NochGeheimer", "prozent": 50}}, **GOLDEN)
    text = str(await async_get_config_entry_diagnostics(hass, entry))
    assert "GeheimesThema" not in text and "geheim.pdf" not in text and "NochGeheimer" not in text
    assert {"beleg", "thema", "_steuer"} <= set(TO_REDACT)


# ---------------------------------------------------------------- Vertrag markieren
async def test_a_contract_can_be_marked_and_unmarked(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, base = await contract.setup(dict(INSURANCE), **GOLDEN)
    reply = await _call(client, "steuer_vertrag_save", entry_id=entry.entry_id, thema="Versicherungen", prozent="20")
    assert reply["success"] is True
    assert entry.data["_steuer"] == {"thema": "Versicherungen", "prozent": 20.0}
    await hass.async_block_till_done()
    assert entry.runtime_data.data["abschlag_bisher_gezahlt"] == base["abschlag_bisher_gezahlt"]  # nothing is recalculated
    reply = await _call(client, "steuer_vertrag_save", entry_id=entry.entry_id, thema="  ")
    assert reply["success"] is True and "_steuer" not in entry.data


async def test_the_percentage_defaults_to_the_whole_amount_and_is_checked(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(dict(INSURANCE), **GOLDEN)
    assert (await _call(client, "steuer_vertrag_save", entry_id=entry.entry_id, thema="V"))["success"]
    assert entry.data["_steuer"]["prozent"] == 100.0
    for bad in (0, -5, 101, "abc"):
        reply = await _call(client, "steuer_vertrag_save", entry_id=entry.entry_id, thema="V", prozent=bad)
        assert reply["success"] is False and reply["error"]["code"] == "invalid_prozent"


async def test_loans_leasing_and_feed_in_cannot_be_marked_yet(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup({**dict(INSURANCE), "sparte": "leasing"}, **GOLDEN)
    reply = await _call(client, "steuer_vertrag_save", entry_id=entry.entry_id, thema="Auto")
    assert reply["success"] is False and reply["error"]["code"] == "not_available"


async def test_the_websocket_commands_are_admin_only(frontend_env, contract, hass, hass_ws_client, hass_read_only_access_token):  # noqa: F811
    viewer = await hass_ws_client(access_token=hass_read_only_access_token)
    entry, _ = await contract.setup(dict(INSURANCE), **GOLDEN)
    for kind, extra in (("steuer_uebersicht", {}), ("steuer_vertrag_save", {"entry_id": entry.entry_id, "thema": "X"})):
        reply = await _call(viewer, kind, **extra)
        assert reply["success"] is False and reply["error"]["code"] == "unauthorized"
    assert "_steuer" not in entry.data


async def test_the_marking_survives_editing_and_a_tariff_switch(frontend_env, contract, hass):  # noqa: F811
    markierung = {"thema": "Internet", "prozent": 20.0}
    entry, _ = await _contract(contract, _steuer=markierung)
    assert (await _reconfigure(hass, entry))["_steuer"] == markierung
    options = {"next_beginn": "2026-07-01", "next_ende": "2027-06-30", "next_anbieter": "Neu", "next_arbeitspreis": 0.25}
    entry, _ = await contract.setup({**STROM, "_steuer": markierung}, options=options, **GOLDEN)
    assert entry.data["anbieter"] == "Neu" and entry.data["_steuer"] == markierung


# ---------------------------------------------------------------- Betrag im Kalenderjahr
async def test_a_flat_contract_counts_the_payments_of_the_year(contract):
    entry, base = await contract.setup({**INSURANCE, "zahlweise": "yearly", "abschlag": 10.0, "beginn": "2025-03-15"}, **GOLDEN)
    # one payment of 120 EUR per year, on 15 March: 2025 and 2026 are paid, 2027 not yet
    assert steuer.vertrag_betraege(entry.data, HEUTE) == {2025: 120.0, 2026: 120.0}
    assert sum(steuer.vertrag_betraege(entry.data, HEUTE).values()) == base["abschlag_bisher_gezahlt"]


async def test_a_flat_contract_pays_monthly_within_the_year(contract):
    entry, base = await contract.setup(dict(INSURANCE), **GOLDEN)
    jahre = steuer.vertrag_betraege(entry.data, HEUTE)
    assert jahre == {2026: base["abschlag_bisher_gezahlt"]} and jahre[2026] == 350.0  # January to July, 7 x 50


async def test_a_metered_contract_counts_the_instalments_by_days(contract):
    entry, base = await contract.setup({**STROM, "beginn": "2025-07-01", "ende": "2026-12-31"}, **GOLDEN)
    jahre = steuer.vertrag_betraege(entry.data, HEUTE)
    assert sum(jahre.values()) == pytest.approx(base["abschlag_bisher_gezahlt"], abs=0.02)  # same figure as "Abschläge gezahlt"
    assert set(jahre) == {2025, 2026} and jahre[2025] == pytest.approx(40.0 * 183 / 30.44, abs=0.05)


async def test_earlier_terms_are_spread_over_the_calendar_years(contract):
    historie = [{"beginn": "2024-07-01", "ende": "2025-06-30", "abschlag_gezahlt": 730.0}]
    entry, _ = await contract.setup({**dict(INSURANCE), "_historie": historie}, **GOLDEN)
    jahre = steuer.vertrag_betraege(entry.data, HEUTE)
    assert jahre[2024] == pytest.approx(730.0 * 184 / 365, abs=0.01) and jahre[2025] == pytest.approx(730.0 * 181 / 365, abs=0.01)
    assert round(jahre[2024] + jahre[2025], 2) == 730.0


async def test_no_instalments_means_no_amount(contract):
    entry, _ = await contract.setup({**STROM, "ohne_abschlag": True}, **GOLDEN)
    assert steuer.vertrag_betraege(entry.data, HEUTE) == {}


# ---------------------------------------------------------------- Der Reiter
async def test_the_overview_groups_by_year_and_theme(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    posten = [
        {"bezeichnung": "Fliesenleger", "betrag": -500.0, "datum": "2026-03-14", "thema": "Handwerkerleistungen",
         "absetzbar": 200.0, "absetzbar_art": "betrag", "beleg": "f.pdf"},
        {"bezeichnung": "Maler", "betrag": -300.0, "datum": "2026-04-01", "thema": "handwerkerleistungen",
         "absetzbar": 50, "absetzbar_art": "prozent"},
        {"bezeichnung": "Stuhl", "betrag": -89.0, "datum": "2025-05-02", "thema": "Arbeitsmittel"},
        {"bezeichnung": "Ohne Datum", "betrag": -10.0, "thema": "Arbeitsmittel"},
        {"bezeichnung": "Kein Thema", "betrag": -10.0, "datum": "2026-02-02"},
        {"bezeichnung": "Übertrag", "betrag": 5.0, "datum": "2026-01-01", "uebertrag": True, "thema": "Arbeitsmittel"},
    ]
    entry, _ = await contract.setup({**dict(INSURANCE), "_einmalposten": posten, "_steuer": {"thema": "Versicherungen", "prozent": 20}}, **GOLDEN)
    reply = await _call(client, "steuer_uebersicht")
    assert reply["success"] is True
    uebersicht = reply["result"]
    assert uebersicht["ohne_datum"] == 1
    assert list(uebersicht["jahre"]) == ["2025", "2026"]
    j26 = uebersicht["jahre"]["2026"]
    assert [t["thema"] for t in j26["themen"]] == ["Handwerkerleistungen", "Versicherungen"]
    hw = j26["themen"][0]
    assert (hw["summe"], hw["absetzbar"]) == (800.0, 350.0)  # 200 fixed + 50 % of 300
    assert [p["titel"] for p in hw["positionen"]] == ["Fliesenleger", "Maler"] and hw["positionen"][0]["beleg"] == "f.pdf"
    vs = j26["themen"][1]
    assert (vs["summe"], vs["absetzbar"]) == (350.0, 70.0)  # seven payments of 50 EUR, 20 %
    assert vs["positionen"][0]["art"] == "vertrag" and vs["positionen"][0]["prozent"] == 20.0
    assert j26["absetzbar"] == 420.0
    assert uebersicht["jahre"]["2025"]["themen"][0]["absetzbar"] == 89.0  # nothing given: the whole amount counts
    assert uebersicht["vertraege"] == [
        {"entry_id": entry.entry_id, "title": entry.title, "sparte": "insurance", "thema": "Versicherungen", "prozent": 20.0, "unterstuetzt": True}
    ]


async def test_an_empty_overview_still_lists_the_contracts(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(dict(INSURANCE), **GOLDEN)
    uebersicht = (await _call(client, "steuer_uebersicht"))["result"]
    assert uebersicht["jahre"] == {} and uebersicht["ohne_datum"] == 0
    assert [v["entry_id"] for v in uebersicht["vertraege"]] == [entry.entry_id] and uebersicht["vertraege"][0]["thema"] is None


async def test_a_refund_lowers_the_costs_of_its_theme(contract, hass):
    posten = [
        {"bezeichnung": "Rechnung", "betrag": -100.0, "datum": "2026-02-01", "thema": "T"},
        {"bezeichnung": "Erstattung", "betrag": 30.0, "datum": "2026-03-01", "thema": "T"},
    ]
    await contract.setup({**dict(INSURANCE), "_einmalposten": posten}, **GOLDEN)
    gruppe = steuer.uebersicht(hass, HEUTE)["jahre"]["2026"]["themen"][0]
    assert (gruppe["summe"], gruppe["absetzbar"]) == (70.0, 70.0)
