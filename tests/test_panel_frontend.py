"""Static guards for the panel JavaScript (no browser needed)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from custom_components.tariffy.panel import PANEL_ELEMENT, PANEL_FILE

FRONTEND = Path(__file__).parent.parent / "custom_components" / "tariffy" / "frontend"
# the panel is split into the code (SOURCE) and the files with its texts, icons and styles
SOURCE = (FRONTEND / PANEL_FILE).read_text(encoding="utf-8")
TEXTS = (FRONTEND / "tariffy-i18n.js").read_text(encoding="utf-8")
STYLE = (FRONTEND / "tariffy-style.js").read_text(encoding="utf-8")
FILES = sorted(FRONTEND.glob("*.js"))
# the Glow card (a copy of deepblue120/glow-dashboard-tariffy) and its wrapper are not part of the panel's own code:
# they get the checks for HTML sinks and size, but not the ones for the parts of the panel
GLOW_FILES = {"tariffy-glow.js", "tariffy-glow-panel.js"}

# Contract names, providers and tariffs are typed in by the user. They must only
# ever reach the page as text, never as HTML.
FORBIDDEN = (
    "innerHTML", "outerHTML", "insertAdjacentHTML", "document.write",
    "eval(", "new Function", "setAttribute(\"on", "javascript:",
)


@pytest.mark.parametrize("sink", FORBIDDEN)
@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_no_html_sinks(sink, path):
    assert sink not in path.read_text(encoding="utf-8")


def test_registers_the_element_the_backend_announces():
    assert f'customElements.define("{PANEL_ELEMENT}"' in SOURCE


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_every_file_is_small_enough_to_ship(path):
    assert len(path.read_bytes()) < (400_000 if path.name == "tariffy-glow.js" else 190_000)


def test_the_element_is_defined_without_waiting_for_its_parts():
    """Home Assistant may create the element and set `hass` before it is defined; a module that waits (top-level
    await) for its parts defines it late, the values then hide the setters and the panel stays black."""
    assert not re.search(r"^(const|let|var)\s[^=\n]*=\s*await\b|^await\b", SOURCE, flags=re.M)
    assert "customElements.define(" in SOURCE
    # values given before the definition are taken back through the setters
    assert 'for (const prop of ["hass", "narrow", "panel"])' in SOURCE
    # nothing draws before the parts are there
    assert "if (!STYLE) return;" in SOURCE


def test_the_panel_loads_its_parts_with_its_own_version():
    """The static path is cached for a long time: the texts, icons and styles must be requested with the
    `?v=` of the panel file, or a browser could mix new code with old texts after an update."""
    assert "new URL(import.meta.url).search" in SOURCE
    for part in ("tariffy-i18n.js", "tariffy-icons.js", "tariffy-style.js"):
        assert f"import(`./{part}${{VERSION}}`)" in SOURCE
        assert (FRONTEND / part).is_file()
    # nothing is imported without the version
    assert not re.search(r"^\s*import\s.*from\s", SOURCE, flags=re.M)
    assert not re.search(r"import\(\"", SOURCE)


@pytest.mark.parametrize("path", [p for p in FILES if p.name != PANEL_FILE and p.name not in GLOW_FILES], ids=lambda p: p.name)
def test_the_parts_export_what_the_panel_imports(path):
    text = path.read_text(encoding="utf-8")
    name = {"tariffy-i18n.js": "I18N", "tariffy-icons.js": "ICONS", "tariffy-style.js": "STYLE"}[path.name]
    assert f"export const {name} =" in text
    assert "customElements.define" not in text


def _block(language: str) -> str:
    start = TEXTS.index(f"  {language}: {{")
    other = {"en": "de", "de": "en"}[language]
    # the two language blocks follow each other, the second ends at the first "};"
    if TEXTS.index(f"  {other}: {{") > start:
        end = TEXTS.index(f"  {other}: {{")
    else:
        end = TEXTS.index("};", start)
    return TEXTS[start:end]


def _keys(block: str) -> set[str]:
    body = block.split("\n", 1)[1]  # without the "en: {" / "de: {" line itself
    # drop the text literals first, so words inside a text ("Action failed: x")
    # are not mistaken for keys
    body = re.sub(r'"(?:\\.|[^"\\])*"', '""', body)
    return set(re.findall(r"\b([A-Za-z]+):", body))


def test_german_and_english_have_the_same_texts():
    en, de = _keys(_block("en")), _keys(_block("de"))
    assert en - de == set(), f"missing in German: {en - de}"
    assert de - en == set(), f"missing in English: {de - en}"


def test_every_used_text_exists():
    used = set(re.findall(r'this\._t\("([A-Za-z]+)"', SOURCE))
    # texts selected through a variable (tabs, tariff rows)
    used |= {"overview", "costs", "contracts", "highTariff", "lowTariff", "sparte"}
    missing = used - _keys(_block("en"))
    assert missing == set(), f"used but not defined: {missing}"


def test_streaming_shows_the_one_time_items_block_for_cashback():
    """A streaming subscription can have one-time items (cashback, #168): the block is not hidden when it is empty."""
    block = SOURCE[SOURCE.index("  _onceSection(c) {"):]
    block = block[: block.index("\n  }\n")]
    assert "streaming" not in block


def test_streaming_says_price_not_instalment_and_the_duplicate_year_row_is_left_out():
    """Texts of a streaming subscription: "price"; the per-year row that repeats "cost per year" is left out (for every flat contract)."""
    for key in ("instalment", "nextInstalment", "secInstal", "instalEdit", "instalEnter", "instalTitle", "instalAmount", "instalNone", "instalHint"):
        assert TEXTS.count(f" {key}_streaming:") == 2, f"{key}_streaming must exist in English and German"
    assert "isNum(c.abschlag_jahr) && !sameAsYearCost" in SOURCE


def test_empty_overview_groups_are_not_appended():
    """Issue #50: with only metered or only flat-rate contracts one group is null.
    `appendChild(null)` throws and leaves the whole panel empty, so the overview
    must never append a group directly."""
    assert "wrap.appendChild(group(" not in SOURCE
    assert "if (section) wrap.appendChild(section)" in SOURCE


# ------------------------------------------------------------------------------ light and dark design
def _block_of(selector: str) -> str:
    start = STYLE.index(selector + " {")
    return STYLE[start : STYLE.index("\n}\n", start)]


def test_the_light_design_redefines_every_colour_of_the_dark_one():
    """The panel is dark by default and light with the class `light` on its host: every colour variable of the dark
    block must have a light counterpart, or a colour would stay dark-on-light."""
    dark = set(re.findall(r"(--[a-z0-9-]+):", _block_of(":host")))
    light = set(re.findall(r"(--[a-z0-9-]+):", _block_of(":host(.light)")))
    colours = {name for name in dark if name not in {"--tile", "--tile-line", "--line"}}  # these derive from --w
    assert colours - light == set(), f"no light value for {colours - light}"
    assert "color-scheme: light" in _block_of(":host(.light)")


def test_no_colour_of_one_design_is_hard_coded_in_the_styles():
    """White overlays and fixed hexadecimal colours would not follow the design: they live in the variables."""
    body = STYLE.split("* { box-sizing", 1)[1]  # everything after the two variable blocks
    assert "rgba(255,255,255" not in STYLE
    assert not re.findall(r"#[0-9a-fA-F]{6}\b", body), re.findall(r"#[0-9a-fA-F]{6}\b", body)


def test_the_panel_follows_the_theme_of_home_assistant():
    assert "this._hass.themes.darkMode" in SOURCE
    assert 'this.classList.toggle("light"' in SOURCE
    assert "this._applyTheme();" in SOURCE  # at every update of hass: a change of the theme shows at once


def test_a_few_weeks_before_the_end_the_panel_names_the_balance_and_the_term_amount():
    """No "raise the instalment to 381 € a month" three weeks before the end: the whole difference would fall on one month."""
    for key in ("adviceLateDue", "adviceLateCredit", "noteWarningLate"):
        assert TEXTS.count(f" {key}:") == 2, f"{key} must exist in English and German"
    assert "abschlag_kurz_vor_ende === true" in SOURCE  # the backend decides (under two months), the panel does not guess
    # the advice line, the red note on the card and the "recommended" column all use it
    assert SOURCE.count("this._late(c)") >= 3


def test_the_water_price_rows_name_the_full_and_the_mixed_price():
    """With outdoor meters "Water price incl. wastewater" is the full price, the weighted price of the main meter is
    shown as the mixed price (the costs are worked out with it)."""
    assert TEXTS.count(" unitPriceMixed:") == 2
    assert "c.wasserpreis_voll" in SOURCE and 'this._t("unitPriceMixed")' in SOURCE


def test_the_own_price_of_an_outdoor_meter_says_without_wastewater():
    """MartyBr (forum) typed the wastewater price into the field: the label and the hint say it is the fresh water only."""
    assert "Own price per unit, without wastewater (optional)" in TEXTS
    assert "Eigener Preis je Einheit, ohne Abwasser (optional)" in TEXTS
    assert "filled with the fresh-water price of the contract" in TEXTS and "mit dem Frischwasserpreis des Vertrags vorbelegt" in TEXTS


def test_the_price_of_an_outdoor_meter_starts_with_the_fresh_water_price_and_can_be_changed():
    """The field is prefilled (new meter, or an old one without an own price); left unchanged it is sent as "no own price"."""
    block = SOURCE[SOURCE.index("  _openAussen(c, index) {"):]
    block = block[: block.index("\n  }\n")]
    assert "const fresh = isNum(c.arbeitspreis) ? c.arbeitspreis : null;" in block
    assert "fresh !== null ? String(fresh)" in block
    save = SOURCE[SOURCE.index("  async _saveAussen() {"):]
    save = save[: save.index("\n  }\n")]
    assert "delete values.preis" in save and "dlg.fresh" in save


def test_the_glow_wrapper_opens_the_sidebar_by_a_swipe_and_a_menu_button():
    """On a phone a swipe to the right and the card's menu button (next to the name) fire hass-toggle-menu."""
    wrapper = (FRONTEND / "tariffy-glow-panel.js").read_text(encoding="utf-8")
    assert "hass-toggle-menu" in wrapper and "touchstart" in wrapper
    assert "ha-menu-button" not in wrapper
    assert "menuButton" in wrapper
    card = (FRONTEND / "tariffy-glow.js").read_text(encoding="utf-8")
    assert 'data-menu="1"' in card and "hass-toggle-menu" in card and "set menuButton" in card


def test_an_earlier_term_without_amounts_shows_its_payments_when_the_dialog_opens():
    """#169: an existing term has its dates, so its payments are built when the dialog opens, not only after a date changed."""
    block = SOURCE[SOURCE.index("  _openTerm("):]
    block = block[: block.index("\n  }\n")]
    assert "} else if (term) {" in block and "this._termRebuild(dlg, null)" in block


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
