"""Kredit: Sondertilgungen, geplante Sondertilgung, Ende der Zinsbindung und die neuen Sensoren (Issue 214)."""

from __future__ import annotations

from datetime import date

import pytest

from custom_components.tariffy import loan

from .test_kredit import LOAN, TODAY
from .test_panel import GOLDEN, frontend_env  # noqa: F401  (fixture)
from .test_reconfigure import _reconfigure

BAUDARLEHEN = {
    "kredit_summe": 220000.0,
    "sollzins": 3.4,
    "laufzeit_monate": 300,
    "beginn": "2024-04-01",
    "zahlweise": "monthly",
    "kredit_rate": 1150.0,
}
ZWEI = [{"datum": "2025-03-15", "betrag": 10000.0}, {"datum": "2026-03-15", "betrag": 10000.0}]
HEUTE = date(2026, 12, 20)


# ------------------------------------------------------------------ bestehende Kredite rechnen wie vorher
@pytest.mark.parametrize(
    ("daten", "heute", "erwartet"),
    [
        (
            {"kredit_summe": 10000.0, "sollzins": 5.0, "laufzeit_monate": 12, "beginn": "2026-01-15", "zahlweise": "monthly"},
            date(2026, 6, 20),
            {"kredit_rate": 856.07, "kredit_zahlungen_gesamt": 12, "kredit_zahlungen_geleistet": 5, "kredit_restschuld": 5893.88,
             "kredit_zinsen_bisher": 174.26, "kredit_tilgung_bisher": 4106.12, "kredit_gezahlt": 4280.37,
             "kredit_restsumme": 5992.52, "kredit_zinsen_gesamt": 272.9, "kredit_gesamtkosten": 10272.9,
             "kredit_schlussrate": 0.0, "kredit_tilgung_prozent": 41.1, "kredit_naechste_betrag": 856.07},
        ),
        (
            {"kredit_summe": 20000.0, "sollzins": 4.5, "laufzeit_monate": 36, "beginn": "2025-03-01", "zahlweise": "quarterly",
             "schlussrate": 8000.0, "erste_zahlung": "2025-06-30"},
            date(2026, 7, 12),
            {"kredit_rate": 1164.62, "kredit_zahlungen_gesamt": 12, "kredit_zahlungen_geleistet": 5, "kredit_restschuld": 15194.97,
             "kredit_zinsen_bisher": 1018.1, "kredit_tilgung_bisher": 4805.03, "kredit_gezahlt": 5823.12,
             "kredit_restsumme": 16152.37, "kredit_zinsen_gesamt": 1975.49, "kredit_gesamtkosten": 21975.49,
             "kredit_schlussrate": 8000.0, "kredit_tilgung_prozent": 24.0, "kredit_naechste_betrag": 1164.62},
        ),
        (
            BAUDARLEHEN,
            HEUTE,
            {"kredit_rate": 1150.0, "kredit_zahlungen_gesamt": 277, "kredit_zahlungen_geleistet": 32, "kredit_restschuld": 202385.12,
             "kredit_zinsen_bisher": 19185.12, "kredit_tilgung_bisher": 17614.88, "kredit_gezahlt": 36800.0,
             "kredit_restsumme": 280622.44, "kredit_zinsen_gesamt": 97422.44, "kredit_gesamtkosten": 317422.44,
             "kredit_schlussrate": 0.0, "kredit_tilgung_prozent": 8.0, "kredit_naechste_betrag": 1150.0},
        ),
    ],
)
def test_a_loan_without_special_repayments_calculates_exactly_as_before(daten, heute, erwartet):
    # die Werte stammen aus der Rechnung vor Issue 214
    ergebnis = loan.berechne(daten, heute)
    for schluessel, wert in erwartet.items():
        assert ergebnis[schluessel] == wert, schluessel
    assert ergebnis["kredit_sondertilgung_summe"] == 0.0
    assert ergebnis["kredit_tilgungsende_ohne_sonder"] is None and ergebnis["kredit_zinsen_ersparnis"] is None
    assert ergebnis["kredit_tilgungsende_prognose"] is None and ergebnis["kredit_restschuld_zinsbindung"] is None


def test_an_empty_or_unusable_list_changes_nothing():
    basis = loan.berechne(BAUDARLEHEN, HEUTE)
    unbrauchbar = [{"datum": "kaputt", "betrag": 5}, {"datum": "2026-03-01", "betrag": 0}, {"datum": "2026-03-01", "betrag": -5}, "x", {}]
    for liste in ([], None, unbrauchbar):
        ergebnis = loan.berechne({**BAUDARLEHEN, "_sondertilgungen": liste}, HEUTE)
        assert {k: v for k, v in ergebnis.items() if k != "kredit_sondertilgung_anzahl"} == {
            k: v for k, v in basis.items() if k != "kredit_sondertilgung_anzahl"
        }


# ------------------------------------------------------------------ die Rechnung mit Sondertilgungen
def test_two_special_repayments_lower_the_debt_and_end_the_loan_earlier():
    ohne = loan.berechne(BAUDARLEHEN, HEUTE)
    mit = loan.berechne({**BAUDARLEHEN, "_sondertilgungen": ZWEI}, HEUTE)
    assert mit["kredit_rate"] == ohne["kredit_rate"] == 1150.0  # the rate stays
    assert mit["kredit_restschuld"] == pytest.approx(181515.04, abs=0.01)
    assert mit["kredit_sondertilgung_summe"] == 20000.0 and mit["kredit_sondertilgung_anzahl"] == 2
    assert mit["kredit_tilgung_bisher"] == pytest.approx(220000 - 181515.04, abs=0.01)
    assert mit["kredit_tilgungsende"] == date(2044, 6, 1)
    assert mit["kredit_tilgungsende_ohne_sonder"] == date(2047, 5, 1) == ohne["kredit_tilgungsende"]
    assert mit["kredit_tilgungsende_frueher_monate"] == 35
    assert mit["kredit_zinsen_gesamt"] == pytest.approx(77739.57, abs=0.01)
    assert mit["kredit_zinsen_ersparnis"] == pytest.approx(ohne["kredit_zinsen_gesamt"] - mit["kredit_zinsen_gesamt"], abs=0.01)
    assert mit["kredit_zahlungen_gesamt"] == 242 < ohne["kredit_zahlungen_gesamt"]
    # the paid rates are the same figure, the special repayments come on top
    assert mit["kredit_gezahlt"] == 36800.0


def test_a_special_repayment_works_from_the_rate_after_its_month():
    # issue 214: banks settle a special repayment at the end of the month, the rate of the same month still
    # charges its interest on the old balance. The rates fall on the 1st here.
    def zinsen(tag):
        return loan.berechne({**BAUDARLEHEN, "_sondertilgungen": [{"datum": tag, "betrag": 10000}]}, HEUTE)["kredit_zinsen_gesamt"]

    erste, mitte, ende = zinsen("2026-04-01"), zinsen("2026-04-02"), zinsen("2026-04-30")
    assert erste == mitte == ende  # every day of April works from the rate of 1 May
    assert zinsen("2026-03-15") < erste  # March works from the rate of 1 April, one month earlier
    assert zinsen("2026-05-01") > erste
    assert loan.sonder_wirkt_ab(BAUDARLEHEN, date(2026, 3, 15)) == date(2026, 4, 1)
    assert loan.sonder_wirkt_ab(BAUDARLEHEN, date(2026, 3, 31)) == date(2026, 4, 1)
    assert loan.sonder_wirkt_ab(BAUDARLEHEN, date(2026, 4, 1)) == date(2026, 5, 1)
    assert loan.sonder_wirkt_ab(BAUDARLEHEN, date(2030, 1, 1)) == date(2030, 2, 1)
    assert loan.sonder_wirkt_ab(BAUDARLEHEN, date(2060, 1, 1)) is None  # after the last rate


def test_the_interest_of_the_month_of_the_payment_stays_on_the_old_balance():
    # the example of the reporter: 10,000 EUR at 3 %, the payment mid-December, rates mid-month. The balance is one
    # monthly interest (25 EUR) higher than if the payment had counted for the December rate.
    daten = {
        "beginn": "2025-01-15", "kredit_summe": 200000, "sollzins": 3.0, "laufzeit_monate": 240, "zahlweise": "monthly",
        "erste_zahlung": "2025-02-15", "kredit_rate": 1109.2,
    }
    heute = date(2027, 1, 20)
    for tag in ("2026-12-10", "2026-12-15", "2026-12-20", "2026-12-31"):
        neu = loan.berechne({**daten, "_sondertilgungen": [{"datum": tag, "betrag": 10000}]}, heute)
        assert loan.sonder_wirkt_ab(daten, date.fromisoformat(tag)) == date(2027, 1, 15)
        # same plan whatever day of December
        assert neu["kredit_zinsen_gesamt"] == loan.berechne({**daten, "_sondertilgungen": [{"datum": "2026-12-20", "betrag": 10000}]}, heute)["kredit_zinsen_gesamt"]
    # the old rule would have counted a payment on or before the 15th for the December rate: one month interest less
    termine = loan._termine(date(2025, 2, 15), 1, 240)
    alt_index = next(i for i, t in enumerate(termine) if t >= date(2026, 12, 15))
    satz = 0.03 / 12
    alt, _, _ = loan.plan_sonder(200000, satz, 1109.2, 240, {alt_index: [(date(2026, 12, 15), 10000)]})
    neu_plan, _, _ = loan.plan_sonder(200000, satz, 1109.2, 240, loan._zuordnen(termine, [(date(2026, 12, 15), 10000)]))
    unterschied = neu_plan[alt_index + 1]["rest"] - alt[alt_index + 1]["rest"]  # the balance after the January rate
    assert 24 < unterschied < 27  # one monthly interest on 10,000 EUR (25 EUR) more debt, as the bank has it
    assert sum(z["zins"] for z in neu_plan) > sum(z["zins"] for z in alt)


def test_the_debt_today_drops_on_the_day_of_the_payment():
    daten = {**BAUDARLEHEN, "_sondertilgungen": [{"datum": "2026-03-15", "betrag": 10000}]}
    davor = loan.berechne(BAUDARLEHEN, date(2026, 3, 14))
    am_tag = loan.berechne(daten, date(2026, 3, 15))
    assert am_tag["kredit_sondertilgung_summe"] == 10000.0
    assert am_tag["kredit_restschuld"] == round(davor["kredit_restschuld"] - 10000, 2)
    # the repaid amount is the rates plus the special repayments, also before the first rate it works for
    assert am_tag["kredit_tilgung_bisher"] == round(davor["kredit_tilgung_bisher"] + 10000, 2)


def test_a_future_special_repayment_counts_from_its_day():
    daten = {**BAUDARLEHEN, "_sondertilgungen": [{"datum": "2027-03-15", "betrag": 10000}]}
    jetzt = loan.berechne(daten, HEUTE)
    assert jetzt["kredit_restschuld"] == loan.berechne(BAUDARLEHEN, HEUTE)["kredit_restschuld"]
    assert jetzt["kredit_sondertilgung_summe"] == 0.0
    spaeter = loan.berechne(daten, date(2027, 3, 15))
    assert spaeter["kredit_sondertilgung_summe"] == 10000.0
    assert spaeter["kredit_tilgungsende"] < loan.berechne(BAUDARLEHEN, HEUTE)["kredit_tilgungsende"]  # the plan knows it already


def test_a_special_repayment_above_the_debt_pays_the_loan_off():
    ergebnis = loan.berechne({**BAUDARLEHEN, "_sondertilgungen": [{"datum": "2026-03-15", "betrag": 999999}]}, HEUTE)
    assert ergebnis["kredit_restschuld"] == 0.0
    assert ergebnis["kredit_tilgungsende"] == date(2026, 3, 15)
    assert ergebnis["kredit_tilgung_bisher"] == 220000.0  # never more than the debt
    assert ergebnis["kredit_tilgung_prozent"] == 100.0
    assert ergebnis["kredit_naechste_zahlung"] is None


def test_a_final_payment_shrinks_with_special_repayments():
    daten = {"kredit_summe": 20000.0, "sollzins": 4.5, "laufzeit_monate": 36, "beginn": "2025-03-01", "zahlweise": "quarterly", "schlussrate": 8000.0}
    ohne = loan.berechne(daten, date(2026, 7, 12))
    mit = loan.berechne({**daten, "_sondertilgungen": [{"datum": "2025-09-01", "betrag": 3000}]}, date(2026, 7, 12))
    assert mit["kredit_schlussrate"] < ohne["kredit_schlussrate"] == 8000.0
    assert mit["kredit_zinsen_gesamt"] < ohne["kredit_zinsen_gesamt"]


# ------------------------------------------------------------------ geplante Sondertilgung und Zinsbindung
def test_a_planned_yearly_special_repayment_only_moves_the_forecast():
    geplant = {**BAUDARLEHEN, "_sondertilgungen": ZWEI, "sondertilgung_geplant": 10000.0, "sondertilgung_stichtag": "2027-03-15"}
    basis = loan.berechne({**BAUDARLEHEN, "_sondertilgungen": ZWEI}, HEUTE)
    prognose = loan.berechne(geplant, HEUTE)
    # nothing of today moves
    for schluessel in ("kredit_restschuld", "kredit_zinsen_gesamt", "kredit_restsumme", "kredit_tilgungsende", "kredit_tilgung_bisher"):
        assert prognose[schluessel] == basis[schluessel], schluessel
    assert prognose["kredit_tilgungsende_prognose"] < basis["kredit_tilgungsende"]
    assert prognose["kredit_sonder_geplant"] == 10000.0 and prognose["kredit_sonder_stichtag"] == date(2027, 3, 15)


def test_a_year_with_an_entered_special_repayment_counts_as_done_for_the_plan():
    daten = {**BAUDARLEHEN, "sondertilgung_geplant": 10000.0, "sondertilgung_stichtag": "2026-03-15"}
    # 2026 is not in the future any more (15 March), the plan starts in 2027
    erste = loan.geplante_sondertilgungen(daten, HEUTE, date(2030, 12, 31), [])
    assert [t for t, _ in erste] == [date(2027, 3, 15), date(2028, 3, 15), date(2029, 3, 15), date(2030, 3, 15)]
    # an entered one in 2028 replaces the planned one of that year
    mit = loan.geplante_sondertilgungen(daten, HEUTE, date(2030, 12, 31), [(date(2028, 6, 1), 5000.0)])
    assert date(2028, 3, 15) not in [t for t, _ in mit] and len(mit) == 3
    assert loan.geplante_sondertilgungen({**daten, "sondertilgung_stichtag": None}, HEUTE, date(2030, 1, 1), []) == []
    assert loan.geplante_sondertilgungen({**daten, "sondertilgung_geplant": 0}, HEUTE, date(2030, 1, 1), []) == []


def test_the_debt_at_the_end_of_the_fixed_interest_period():
    daten = {**BAUDARLEHEN, "_sondertilgungen": ZWEI, "zinsbindung_ende": "2034-04-01"}
    ergebnis = loan.berechne(daten, HEUTE)
    assert ergebnis["kredit_zinsbindung_ende"] == date(2034, 4, 1)
    # the plan of the entered special repayments, the rates up to that day
    assert ergebnis["kredit_restschuld_zinsbindung"] == pytest.approx(118082.50, abs=0.01)  # an independent month-by-month check
    mit_plan = loan.berechne({**daten, "sondertilgung_geplant": 10000.0, "sondertilgung_stichtag": "2027-03-15"}, HEUTE)
    assert mit_plan["kredit_restschuld_zinsbindung"] < ergebnis["kredit_restschuld_zinsbindung"]
    # without a date there is nothing
    assert loan.berechne(BAUDARLEHEN, HEUTE)["kredit_restschuld_zinsbindung"] is None
    # after the end of the loan nothing is left, a date in the past is the debt of that day
    assert loan.berechne({**BAUDARLEHEN, "zinsbindung_ende": "2060-01-01"}, HEUTE)["kredit_restschuld_zinsbindung"] == 0.0
    vergangen = loan.berechne({**BAUDARLEHEN, "zinsbindung_ende": "2025-04-01"}, HEUTE)["kredit_restschuld_zinsbindung"]
    assert vergangen > loan.berechne(BAUDARLEHEN, HEUTE)["kredit_restschuld"]


def test_the_preview_says_what_a_special_repayment_would_do():
    daten = {**BAUDARLEHEN, "_sondertilgungen": ZWEI}
    v = loan.vorschau(daten, HEUTE, date(2027, 3, 15), 10000.0)
    assert v["wirkt_ab"] == date(2027, 4, 1)
    assert v["tilgungsende_vorher"] == date(2044, 6, 1) and v["tilgungsende"] < v["tilgungsende_vorher"]
    assert v["monate_frueher"] > 0
    assert v["restschuld_danach"] == pytest.approx(169602.51, abs=0.01)
    # editing an entry replaces it instead of adding a second one
    ersetzt = loan.vorschau(daten, HEUTE, date(2026, 3, 15), 10000.0, ersetzt=1)
    assert ersetzt["tilgungsende"] == ersetzt["tilgungsende_vorher"]
    assert loan.vorschau({"sparte": "loan"}, HEUTE, date(2027, 3, 15), 1.0) == {}


# ------------------------------------------------------------------ Speichern, Befehle, Sensoren
async def _call(client, kind, **extra):
    await client.send_json_auto_id({"type": f"tariffy/{kind}", **extra})
    return await client.receive_json()


async def test_save_edit_and_delete_through_the_panel(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, davor = await contract.setup(LOAN, **TODAY)
    assert davor["sondertilgungen"] == []
    reply = await _call(client, "sondertilgung_save", entry_id=entry.entry_id, values={"datum": "2026-03-15", "betrag": 1000})
    assert reply["success"] is True
    reply = await _call(client, "sondertilgung_save", entry_id=entry.entry_id, values={"datum": "2026-02-01", "betrag": "500,5".replace(",", ".")})
    assert reply["success"] is True
    await hass.async_block_till_done()
    # sorted by date, so the index of the panel is stable
    assert entry.data["_sondertilgungen"] == [{"datum": "2026-02-01", "betrag": 500.5}, {"datum": "2026-03-15", "betrag": 1000.0}]
    jetzt = entry.runtime_data.data
    assert jetzt["kredit_sondertilgung_summe"] == 1500.5
    assert davor["kredit_restschuld"] - 1600 < jetzt["kredit_restschuld"] < davor["kredit_restschuld"] - 1500.5  # the interest saved comes on top
    assert [s["datum"] for s in jetzt["sondertilgungen"]] == ["2026-02-01", "2026-03-15"]
    assert jetzt["sondertilgungen"][0]["wirkt_ab"] == date(2026, 3, 15)
    # edit the second one
    reply = await _call(client, "sondertilgung_save", entry_id=entry.entry_id, index=1, values={"datum": "2026-04-10", "betrag": 2000})
    assert reply["success"] is True
    assert entry.data["_sondertilgungen"][1] == {"datum": "2026-04-10", "betrag": 2000.0}
    assert (await _call(client, "sondertilgung_delete", entry_id=entry.entry_id, index=7))["success"] is False
    assert (await _call(client, "sondertilgung_delete", entry_id=entry.entry_id, index=1))["success"] is True
    assert (await _call(client, "sondertilgung_delete", entry_id=entry.entry_id, index=0))["success"] is True
    await hass.async_block_till_done()
    assert "_sondertilgungen" not in entry.data
    # the figures are the old ones again
    assert entry.runtime_data.data["kredit_restschuld"] == davor["kredit_restschuld"]


@pytest.mark.parametrize(
    ("values", "code"),
    [
        ({"datum": "kein-datum", "betrag": 10}, "invalid_dates"),
        ({"betrag": 10}, "invalid_dates"),
        ({"datum": "2026-03-01", "betrag": 0}, "invalid_betrag"),
        ({"datum": "2026-03-01", "betrag": -5}, "invalid_betrag"),
        ({"datum": "2026-03-01"}, "invalid_betrag"),
        ({"datum": "2026-03-01", "betrag": 1e12}, "invalid_betrag"),
        ({"datum": "2026-03-01", "betrag": "abc"}, "invalid_betrag"),
    ],
)
async def test_bad_input_is_refused(frontend_env, contract, hass, hass_ws_client, values, code):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(LOAN, **TODAY)
    reply = await _call(client, "sondertilgung_save", entry_id=entry.entry_id, values=values)
    assert reply["success"] is False and reply["error"]["code"] == code
    assert "_sondertilgungen" not in entry.data


async def test_only_a_loan_has_special_repayments_and_the_list_is_limited(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    internet, _ = await contract.setup(
        {"sparte": "internet", "abschlag": 40.0, "beginn": "2026-01-01", "erinnerung_monate": "0"}, **TODAY
    )
    reply = await _call(client, "sondertilgung_save", entry_id=internet.entry_id, values={"datum": "2026-03-01", "betrag": 10})
    assert reply["success"] is False and reply["error"]["code"] == "not_available"
    assert (await _call(client, "sondertilgung_vorschau", entry_id=internet.entry_id, values={"datum": "2026-03-01", "betrag": 10}))["success"] is False
    kredit, _ = await contract.setup({**LOAN, "_sondertilgungen": [{"datum": "2026-03-01", "betrag": 1.0}] * 50}, **TODAY)
    reply = await _call(client, "sondertilgung_save", entry_id=kredit.entry_id, values={"datum": "2026-03-02", "betrag": 10})
    assert reply["success"] is False and reply["error"]["code"] == "too_many"
    reply = await _call(client, "sondertilgung_save", entry_id="nope", values={"datum": "2026-03-02", "betrag": 10})
    assert reply["success"] is False and reply["error"]["code"] == "not_found"


async def test_the_preview_changes_nothing(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, davor = await contract.setup(LOAN, **TODAY)
    reply = await _call(client, "sondertilgung_vorschau", entry_id=entry.entry_id, values={"datum": "2026-08-01", "betrag": 2000})
    assert reply["success"] is True
    assert reply["result"]["monate_frueher"] >= 1
    assert reply["result"]["restschuld_danach"] < davor["kredit_restschuld"]
    assert reply["result"]["wirkt_ab"] == "2026-09-15"
    assert "_sondertilgungen" not in entry.data
    assert entry.runtime_data.data["kredit_restschuld"] == davor["kredit_restschuld"]


async def test_changing_special_repayments_needs_an_administrator(frontend_env, contract, hass, hass_ws_client, hass_read_only_access_token):  # noqa: F811
    client = await hass_ws_client(access_token=hass_read_only_access_token)  # an ordinary user (before the clock moves)
    entry, _ = await contract.setup(LOAN, **TODAY)
    for kind, extra in (
        ("sondertilgung_save", {"values": {"datum": "2026-03-01", "betrag": 10}}),
        ("sondertilgung_delete", {"index": 0}),
        ("sondertilgung_vorschau", {"values": {"datum": "2026-03-01", "betrag": 10}}),
    ):
        reply = await _call(client, kind, entry_id=entry.entry_id, **extra)
        assert reply["success"] is False and reply["error"]["code"] == "unauthorized"
    assert "_sondertilgungen" not in entry.data


async def test_the_new_sensors(contract, hass):
    _, d = await contract.setup({**LOAN, "_sondertilgungen": [{"datum": "2026-03-15", "betrag": 1000.0}]}, **TODAY)
    ids = hass.states.async_entity_ids("sensor")

    def state(teil):
        gefunden = [e for e in ids if teil in e]
        assert gefunden, teil
        return hass.states.get(gefunden[0])

    assert float(state("repaid_so_far").state) == pytest.approx(d["kredit_tilgung_bisher"], abs=0.01)
    assert state("repaid_so_far").attributes["sondertilgungen"] == 1000.0
    assert float(state("repayment_progress").state) == d["kredit_tilgung_prozent"]
    assert state("repayment_progress").attributes["unit_of_measurement"] == "%"
    ende = state("repayment_end")
    assert ende.state == d["kredit_tilgungsende"].strftime("%d.%m.%Y")
    assert ende.attributes["monate_frueher"] == d["kredit_tilgungsende_frueher_monate"]
    # the debt at the end of the fixed interest period only with a date
    assert not [e for e in ids if "fixed_interest" in e]
    # the existing sensors stay (restschuld includes the special repayment)
    assert float(state("remaining_debt").state) == pytest.approx(d["kredit_restschuld"], abs=0.01)


async def test_the_sensor_for_the_fixed_interest_period_comes_with_a_date(contract, hass):
    _, d = await contract.setup({**LOAN, "zinsbindung_ende": "2026-10-15"}, **TODAY)
    zeilen = [e for e in hass.states.async_entity_ids("sensor") if "fixed_interest" in e]
    assert len(zeilen) == 1
    zustand = hass.states.get(zeilen[0])
    assert float(zustand.state) == d["kredit_restschuld_zinsbindung"] > 0
    assert zustand.attributes["zinsbindung_ende"] == "15.10.2026"


async def test_a_flat_rate_contract_gets_none_of_the_new_sensors(contract, hass):
    await contract.setup({"sparte": "internet", "abschlag": 40.0, "beginn": "2026-01-01", "erinnerung_monate": "0"}, **TODAY)
    ids = hass.states.async_entity_ids("sensor")
    assert not [e for e in ids if "repaid_so_far" in e or "repayment_progress" in e or "repayment_end" in e]


# ------------------------------------------------------------------ Formular und Verlängern
async def test_editing_the_loan_keeps_the_special_repayments(frontend_env, contract, hass):  # noqa: F811
    entry, _ = await contract.setup({**LOAN, "_sondertilgungen": ZWEI}, **TODAY)
    daten = await _reconfigure(hass, entry, second={"kredit_rate": 860.0})
    assert daten["_sondertilgungen"] == ZWEI and daten["kredit_rate"] == 860.0


async def test_the_form_takes_the_planned_repayment_and_the_end_of_the_fixed_interest_period(frontend_env, contract, hass):  # noqa: F811
    entry, _ = await contract.setup(LOAN, **TODAY)
    daten = await _reconfigure(
        hass, entry,
        second={"zinsbindung_ende": "2030-01-01", "sondertilgung_geplant": 2000.0, "sondertilgung_stichtag": "2026-12-01"},
    )
    assert daten["zinsbindung_ende"] == "2030-01-01"
    assert daten["sondertilgung_geplant"] == 2000.0 and daten["sondertilgung_stichtag"] == "2026-12-01"
    # emptied again: the fields are gone
    entry = hass.config_entries.async_get_entry(entry.entry_id)
    leer = await _reconfigure(hass, entry, drop=("zinsbindung_ende", "sondertilgung_geplant", "sondertilgung_stichtag"))
    assert not {"zinsbindung_ende", "sondertilgung_geplant", "sondertilgung_stichtag"} & set(leer)


async def test_the_planned_repayment_needs_amount_and_date_together(frontend_env, hass):  # noqa: F811
    from homeassistant.data_entry_flow import FlowResultType

    from .test_insurance import _start

    for extra in ({"sondertilgung_geplant": 500.0}, {"sondertilgung_stichtag": "2027-03-01"}):
        result = await _start(hass, "loan")
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {"kredit_summe": 10000, "sollzins": 5.0, "laufzeit_monate": 12.0, "zahlweise": "monthly", **extra},
        )
        assert result["type"] is FlowResultType.FORM and result["errors"] == {"base": "kredit_sonder"}


async def test_a_follow_up_financing_starts_without_the_old_special_repayments(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(
        {**LOAN, "_sondertilgungen": [{"datum": "2026-03-15", "betrag": 100.0}], "zinsbindung_ende": "2026-12-31",
         "sondertilgung_geplant": 50.0, "sondertilgung_stichtag": "2026-11-01"},
        **{**GOLDEN, "today": "2027-01-20"},
    )
    await client.send_json_auto_id({"type": "tariffy/renew", "entry_id": entry.entry_id, "values": {
        "beginn": "2027-01-16", "kredit_summe": 5000, "sollzins": 4.0, "laufzeit_monate": 24, "zahlweise": "monthly"}})
    assert (await client.receive_json())["success"] is True
    await hass.async_block_till_done()
    for schluessel in ("_sondertilgungen", "zinsbindung_ende", "sondertilgung_geplant", "sondertilgung_stichtag"):
        assert schluessel not in entry.data
    assert entry.data["_historie"]  # the old term stays in the history
