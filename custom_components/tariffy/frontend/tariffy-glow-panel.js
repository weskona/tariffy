/*
 * tariffy-glow-panel.js -- Wrapper, der die Glow-Karte (tariffy-glow.js, Kopie aus
 * deepblue120/glow-dashboard-tariffy, Stand siehe GLOW_VERSION) als zweites Sidebar-Panel einbettet.
 * Das bisherige Tariffy-Panel bleibt unveraendert. Die Karte wird nie von Hand geaendert: Sie wird
 * per Workflow auf den gepinnten Stand des Quell-Repositories gebracht (siehe .github/workflows).
 */
class TariffyGlowPanel extends HTMLElement {
  constructor() {
    super();
    this._hass = null;
    this._card = null;
    this._loading = null;
  }

  set hass(hass) {
    this._hass = hass;
    if (this._card) this._card.hass = hass;
  }

  set panel(_panel) {}

  set narrow(_narrow) {}

  connectedCallback() {
    if (this._card || this._loading) return;
    this.style.display = "block";
    this.style.height = "100%";
    this.style.overflow = "auto";
    // Die Karte liegt neben diesem Modul; die Cache-Busting-Query wird uebernommen.
    const url = new URL("tariffy-glow.js", import.meta.url);
    url.search = new URL(import.meta.url).search;
    this._loading = import(url.href)
      .then(() => this._mount())
      .catch((err) => {
        this.textContent = `Tariffy Glow konnte nicht geladen werden: ${err}`;
      });
  }

  _mount() {
    this._card = document.createElement("tariffy-glow");
    this._card.setConfig({ type: "custom:tariffy-glow" });
    if (this._hass) this._card.hass = this._hass;
    this.replaceChildren(this._card);
  }
}

if (!customElements.get("tariffy-glow-panel")) {
  customElements.define("tariffy-glow-panel", TariffyGlowPanel);
}
