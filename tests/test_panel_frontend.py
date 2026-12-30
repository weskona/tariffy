"""Static guards for the panel JavaScript (no browser needed). The panel is the Glow card in a small wrapper."""

from __future__ import annotations

from pathlib import Path

import pytest

FRONTEND = Path(__file__).parent.parent / "custom_components" / "tariffy" / "frontend"
FILES = sorted(FRONTEND.glob("*.js"))

# Contract names, providers and tariffs are typed in by the user. They must only
# ever reach the page as text, never as HTML.
FORBIDDEN = (
    "innerHTML", "outerHTML", "insertAdjacentHTML", "document.write",
    "eval(", "new Function", "setAttribute(\"on", "javascript:",
)


def test_the_frontend_is_the_glow_card_and_its_wrapper_only():
    """The former standard panel is gone: nothing else may be shipped (or loaded) next to the card."""
    assert [p.name for p in FILES] == ["tariffy-glow-panel.js", "tariffy-glow.js"]


@pytest.mark.parametrize("sink", FORBIDDEN)
@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_no_html_sinks(sink, path):
    assert sink not in path.read_text(encoding="utf-8")


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_every_file_is_small_enough_to_ship(path):
    assert len(path.read_bytes()) < (520_000 if path.name == "tariffy-glow.js" else 190_000)


def test_the_wrapper_defines_the_element_the_backend_announces():
    from custom_components.tariffy.panel import GLOW_ELEMENT

    assert f'customElements.define("{GLOW_ELEMENT}"' in (FRONTEND / "tariffy-glow-panel.js").read_text(encoding="utf-8")


def test_the_glow_wrapper_opens_the_sidebar_by_a_swipe_and_a_menu_button():
    """On a phone a swipe to the right and the card's menu button (next to the name) fire hass-toggle-menu."""
    wrapper = (FRONTEND / "tariffy-glow-panel.js").read_text(encoding="utf-8")
    assert "hass-toggle-menu" in wrapper and "touchstart" in wrapper
    assert "ha-menu-button" not in wrapper
    assert "menuButton" in wrapper
    card = (FRONTEND / "tariffy-glow.js").read_text(encoding="utf-8")
    assert 'data-menu="1"' in card and "hass-toggle-menu" in card and "set menuButton" in card


def test_the_glow_edit_dialog_uses_the_create_steps_and_falls_back_to_the_old_dialog():
    """Strom, Gas, Wasser: the pencil opens the create steps with chips; anything unexpected opens the previous dialog; the category is locked."""
    card = (FRONTEND / "tariffy-glow.js").read_text(encoding="utf-8")
    assert "async _openEdit(c)" in card and 'mode: "editpage"' in card
    assert 'this._openFlow(c, "edit")' in card  # the fallback and the other categories
    assert 'act === "flow-edit"' in card and "this._openEdit(c)" in card
    assert 'const hidden = new Set(["sparte"' in card  # the category is never a field of the page
    assert "Preisanpassung eintragen" in card and "preis_aenderung_datum" in card
    assert "reconfigure_successful" in card
    assert 'data-chip="' in card and '"ed-next"' in card and '"ed-back"' in card  # chips jump between the steps


def test_the_glow_price_history_is_collapsed_admin_only_and_saved_through_the_backend():
    """Issue 183, step 1: a collapsed block in the details, one dialog, the two commands of the backend."""
    card = (FRONTEND / "tariffy-glow.js").read_text(encoding="utf-8")
    assert "_pvTile(c)" in card and '<details class="pvd">' in card and "details class=\"pvd\" open" not in card
    assert "tariffy/preisverlauf_save" in card and "tariffy/preisverlauf_delete" in card
    assert "if (!items.length && !this._isAdmin) return \"\";" in card  # nothing shows for a viewer without entries


def test_the_price_dialogs_use_the_price_unit_and_negative_fields_have_a_sign_button():
    """Issue 183: a gas meter in m³ must not turn the price labels into EUR/m³ (gas and electricity are priced per
    kWh), and the iPhone decimal keypad has no minus, so a field that accepts negative amounts gets a sign button."""
    card = (FRONTEND / "tariffy-glow.js").read_text(encoding="utf-8")
    assert '_priceUnit(c) { return c.sparte === "water" ? this._unit(c) : "kWh"; }' in card
    assert card.count("const unit = this._priceUnit(c);") == 2  # the price history dialog and its tile
    assert 'f.kind === "number" && f.min === null) input = `<span class="signrow">' in card
    assert 'data-sign="${n}"' in card and "[data-sign=" in card
    assert "Vorzeichen wechseln (+/−)" in card


def test_the_edit_page_walks_every_step_of_the_form_for_all_categories():
    """Issue: editing uses the steps for every category; the card reads the steps of the form up to the cost or credit step."""
    card = (Path(__file__).parent.parent / "custom_components" / "tariffy" / "frontend" / "tariffy-glow.js").read_text(encoding="utf-8")
    assert 'const EDIT_FINAL = new Set(["reconfigure_pauschal", "reconfigure_kredit", "reconfigure_einspeisung"])' in card
    assert "_edLayoutOther(dlg)" in card and "midSteps" in card
    assert 'sent.versicherungsart = "car"' in card  # the probe asks as a car insurance, so the car step is known
    assert 'case "kfz": return v.versicherungsart === "car";' in card
    assert 'if (!WIZ_SPARTEN.has(c.sparte)) { this._openFlow(c, "edit"); return; }' not in card


def test_the_create_wizard_walks_the_form_steps_of_every_category():
    """Creating a contract uses the pages for every category; the card walks the steps of the form and posts each one."""
    card = (Path(__file__).parent.parent / "custom_components" / "tariffy" / "frontend" / "tariffy-glow.js").read_text(encoding="utf-8")
    assert 'const CREATE_FINAL = new Set(["pauschal", "kredit", "einspeisung"])' in card
    assert "this._openFlow(null, \"create\"" not in card  # no category falls back to the plain dialog any more
    assert "_wzPages(dlg)" in card and "dlg.midSteps.find" in card
    assert 'dlg.sparte !== "loan" && empty("tarif")' in card  # a loan needs no tariff
    assert '"kredit_summe", "laufzeit_monate"' in card


def test_the_next_contract_dialog_uses_pages_and_an_empty_date_no_longer_removes_the_plan():
    """The next-contract form is shown as pages; only the button removes a plan, an empty switch date is an error."""
    card = (Path(__file__).parent.parent / "custom_components" / "tariffy" / "frontend" / "tariffy-glow.js").read_text(encoding="utf-8")
    assert "async _openNext(c)" in card and "_nextLayout(dlg)" in card
    assert 'if (act === "flow-next") { const c = this._byId(id); if (c) this._openNext(c); return; }' in card
    assert 'if (!("next_beginn" in values)) errors.next_beginn = T("Pflichtfeld");' in card
    assert '"yes-remove": () => this._sendFlow(dlg, {}, true)' in card
    assert 'btn("ask-remove", T("Folgevertrag entfernen"), "red")' in card


def test_the_next_contract_dialog_has_a_vehicle_step_for_a_car_insurance():
    card = (Path(__file__).parent.parent / "custom_components" / "tariffy" / "frontend" / "tariffy-glow.js").read_text(encoding="utf-8")
    assert 'key: "fahrzeug"' in card and '"next_sf_haftpflicht"' in card and '{ cur: "fahrzeug" }' in card


def test_the_card_colours_can_be_set_from_outside_and_default_to_the_old_values():
    """Theme variables (issue 219): every colour falls back to the former fixed value, so nothing changes without a theme entry."""
    js = (FRONTEND / "tariffy-glow.js").read_text(encoding="utf-8")
    for name, dark, light in (
        ("bg", "#0b0d12", "#eef1f6"), ("tile", "#14171e", "#ffffff"), ("text", "#f3f5f9", "#111827"),
        ("muted", "#8b91a1", "#556070"), ("tile-start", "#161920", "#ffffff"), ("tile-end", "#12151b", "#f6f8fb"),
        ("green", "#34d399", "#047857"), ("red", "#f87171", "#b91c1c"),
    ):
        assert f"var(--tariffy-{name},{dark})" in js, name
        assert f"var(--tariffy-{name},{light})" in js, name
    assert "border-radius:var(--tariffy-radius,22px)" in js


def test_the_home_assistant_design_is_a_fourth_choice_and_old_values_stay_valid():
    js = (FRONTEND / "tariffy-glow.js").read_text(encoding="utf-8")
    assert 'b("ha", "Home Assistant")' in js
    assert '["auto", "light", "dark", "ha"].includes(id)' in js
    assert 'm === "home_assistant"' in js  # card configuration
    assert ':host([data-ha])' in js
    for var in ("--primary-background-color", "--ha-card-background", "--divider-color", "--primary-text-color", "--secondary-text-color"):
        assert var in js


def test_metered_contracts_use_the_three_column_layout_with_a_list_of_earlier_terms():
    """Strom, Strom HT/NT, Gas, Wasser: Layout wie die Einspeisung; Kennungen bleiben im Vertragsblock (nur für Admins)."""
    card = (FRONTEND / "tariffy-glow.js").read_text(encoding="utf-8")
    assert "if (metered) return this._energyBody(c, unit, folge, hintHtml);" in card
    body = card.split("  _energyBody(c, unit, folge, hintHtml) {", 1)[1].split("\n  _contractBody(c) {", 1)[0]
    # Spalten: Vertrag und Preise | Abrechnung/Abschlag/Gutschrift | Prognose, Zähler, Preisverlauf, Einmalposten, Hinzufügen; darunter die früheren Laufzeiten
    layout = body.split("const col1 =", 1)[1]
    assert layout.index('T("Vertrag und Preise")') < layout.index('T("Abrechnung")') < layout.index('"Prognose zum Vertragsende"') < layout.index("this._progTile(c)") < layout.index("this._aussenTile(c, true)") < layout.index("this._pvTile(c, true)") < layout.index("this._onceTile(c, true)") < layout.index("${adds}") < layout.index("${earlier}")
    # nichts wird gestreckt, leere Kacheln entfallen, die Knöpfe stehen in „Hinzufügen“ (nur Admins)
    assert ".cols.fi.en{align-items:start}" in card
    assert "if (!items.length && (en || !this._isAdmin)) return \"\";" in card
    assert 'const adds = this._isAdmin ?' in body
    for act in ("pv-add", "once-add", "term-add", "aussen-add"):
        assert f'b("{act}"' in body
    assert "Noch keine früheren Laufzeiten" not in body
    assert "this._termBtn(c, r.i)" in body
    assert "if (act === \"term-add\") { this._openTerm(id ? this._byId(id) : null, null); return; }" in card
    # Kennungen kommen nur aus _termRows (dort für Admins); der neue Block liest sie nicht
    for ident in ("kundennummer", "zaehlernummer", "marktlokation", "kennzeichen"):
        assert ident not in body
    # Gesamt seit Beginn nur mit Historie/Einmalposten und vorhandenen Zahlen
    assert "(hist.length || (c.einmalposten || []).length) && isNum(c.kosten_gesamt)" in body
    assert "const earlier = terms ?" in body  # die Liste gibt es nur mit Einträgen


def test_the_tax_tab_is_for_administrators_and_uses_the_new_commands():
    """Reiter „Steuer“ (Issue 225): nur Admins sehen ihn, die Karte nutzt genau die beiden neuen Befehle des Panels."""
    card = (FRONTEND / "tariffy-glow.js").read_text(encoding="utf-8")
    panel_py = (FRONTEND.parent / "panel.py").read_text(encoding="utf-8")
    assert '["history", "Historie"], ["tax", "Steuer"], ["settings", "Einstellungen"]' in card
    assert '(k !== "settings" && k !== "tax") || this._isAdmin' in card  # kein Reiter für Nicht-Admins
    assert '(this._tab === "settings" || this._tab === "tax") && !this._isAdmin ? "overview"' in card  # auch nicht über den Tab-Wert
    for command in ("tariffy/steuer_uebersicht", "tariffy/steuer_vertrag_save"):
        assert command in card and f'"{command}"' in panel_py
    # die Felder des Einmalposten-Dialogs sind genau die, die das Backend speichert
    from custom_components.tariffy.const import STEUER_POSTEN_FELDER

    dialog = card.split("  _openOnce(c, index) {", 1)[1].split("\n  }\n", 1)[0]
    for feld in STEUER_POSTEN_FELDER:
        assert f'"{feld}"' in dialog
    # Nutzereingaben (Thema, Beleg, Titel) kommen nur escaped ins HTML
    view = card.split("  _taxView() {", 1)[1].split("\n  }\n", 1)[0]
    for ausdruck in ("esc(g.thema)", "esc(p.titel)", "esc(p.beleg)", "esc(v.title)", "esc(v.thema)"):
        assert ausdruck in view
