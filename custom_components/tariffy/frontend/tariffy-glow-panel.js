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
    this._narrow = false;
    this._bar = null;
    this._button = null;
  }

  set hass(hass) {
    this._hass = hass;
    if (this._card) this._card.hass = hass;
    if (this._button) this._button.hass = hass;
  }

  set panel(_panel) {}

  // Auf einem schmalen Bildschirm (Handy) ist die Seitenleiste von Home Assistant ausgeblendet; ohne den
  // Menue-Knopf kommt man aus dem Panel nicht mehr zurueck (wie im bisherigen Tariffy-Panel).
  set narrow(narrow) {
    this._narrow = Boolean(narrow);
    this._syncMenu();
  }

  _syncMenu() {
    if (!this._card) return;
    const want = this._narrow && customElements.get("ha-menu-button");
    if (want && !this._bar) {
      this._button = Object.assign(document.createElement("ha-menu-button"), { hass: this._hass, narrow: this._narrow });
      this._bar = document.createElement("div");
      this._bar.style.cssText = "position:sticky;top:0;z-index:5;display:flex;align-items:center;padding:4px 8px;"
        + "background:var(--card-background-color,var(--primary-background-color,#fff));color:var(--primary-text-color,inherit)";
      this._bar.appendChild(this._button);
      this.insertBefore(this._bar, this._card);
    } else if (!want && this._bar) {
      this._bar.remove();
      this._bar = null;
      this._button = null;
    } else if (this._button) {
      this._button.narrow = this._narrow;
    }
  }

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
    this._syncMenu();
  }
}

if (!customElements.get("tariffy-glow-panel")) {
  customElements.define("tariffy-glow-panel", TariffyGlowPanel);
}
