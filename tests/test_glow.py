"""The Glow card (taken over from deepblue120/glow-dashboard-tariffy, now maintained here) and its wrapper."""

from __future__ import annotations

import re
from pathlib import Path

from custom_components.tariffy.panel import GLOW_ELEMENT, GLOW_FILE, STATIC_URL

from .test_panel import GOLDEN, frontend_env  # noqa: F401  (fixture)
from .test_coordinator import STROM

FRONTEND = Path(__file__).parent.parent / "custom_components" / "tariffy" / "frontend"
CARD = (FRONTEND / "tariffy-glow.js").read_text(encoding="utf-8")
WRAPPER = (FRONTEND / GLOW_FILE).read_text(encoding="utf-8")


def test_the_card_version_is_the_newest_one_in_its_changelog():
    log = (FRONTEND.parent.parent.parent / "docs" / "glow-card" / "CHANGELOG.md").read_text(encoding="utf-8")
    newest = re.search(r"^## \[(\d+\.\d+\.\d+)\]", log, re.M).group(1)
    assert f'VERSION = "{newest}"' in CARD


def test_the_card_defines_its_element_only_once_and_reads_tariffy():
    assert 'if (!customElements.get("tariffy-glow")) customElements.define("tariffy-glow"' in CARD
    assert "tariffy/subscribe" in CARD


def test_the_font_license_ships_with_the_card():
    assert "SIL OPEN FONT LICENSE" in (FRONTEND / "OFL-Outfit.txt").read_text(encoding="utf-8").upper()
    assert "MIT License" in (FRONTEND / "LICENSE-tariffy-glow.txt").read_text(encoding="utf-8")


def test_the_wrapper_embeds_the_card_from_its_own_folder():
    assert f'customElements.define("{GLOW_ELEMENT}"' in WRAPPER
    assert 'new URL("tariffy-glow.js", import.meta.url)' in WRAPPER
    assert 'document.createElement("tariffy-glow")' in WRAPPER
    # given before the definition or after: hass reaches the card
    assert "set hass(hass)" in WRAPPER and "this._card.hass = hass" in WRAPPER


async def test_the_wrapper_and_the_card_are_served(frontend_env, contract, hass_client):  # noqa: F811
    await contract.setup(STROM, **GOLDEN)
    client = await hass_client()
    for name, marker in ((GLOW_FILE, GLOW_ELEMENT), ("tariffy-glow.js", "customElements.define(\"tariffy-glow\"")):
        response = await client.get(f"{STATIC_URL}/{name}?v=1.2.3")
        assert response.status == 200, name
        assert marker in await response.text()
