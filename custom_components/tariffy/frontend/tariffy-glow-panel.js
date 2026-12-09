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
    this._swipe = null;
    this._onStart = (event) => this._swipeStart(event);
    this._onEnd = (event) => this._swipeEnd(event);
  }

  set hass(hass) {
    this._hass = hass;
    if (this._card) this._card.hass = hass;
  }

  set panel(_panel) {}

  // Auf einem schmalen Bildschirm (Handy) ist die Seitenleiste von Home Assistant ausgeblendet. Statt eines
  // Menue-Knopfes oeffnet ein Wisch nach rechts die Leiste: Home Assistant hoert auf "hass-toggle-menu".
  set narrow(narrow) {
    this._narrow = Boolean(narrow);
    this._syncSwipe();
  }

  _syncSwipe() {
    if (this._narrow) {
      this.addEventListener("touchstart", this._onStart, { passive: true });
      this.addEventListener("touchend", this._onEnd, { passive: true });
    } else {
      this.removeEventListener("touchstart", this._onStart);
      this.removeEventListener("touchend", this._onEnd);
      this._swipe = null;
    }
  }

  // Ein Wisch zaehlt nicht, wenn er in einem waagerecht scrollbaren Bereich (Tabs, Tabellen, Diagramme)
  // oder in einem Dialog der Karte beginnt.
  _swipeBlocked(event) {
    for (const node of event.composedPath()) {
      if (!(node instanceof Element)) continue;
      if (node === this) break;
      if (node.getAttribute("role") === "dialog" || node.classList.contains("overlay")) return true;
      if (node.scrollWidth > node.clientWidth + 1) {
        const overflow = getComputedStyle(node).overflowX;
        if (overflow === "auto" || overflow === "scroll") return true;
      }
    }
    return false;
  }

  _swipeStart(event) {
    const touch = event.touches && event.touches.length === 1 ? event.touches[0] : null;
    this._swipe = touch && !this._swipeBlocked(event)
      ? { x: touch.clientX, y: touch.clientY, time: Date.now() }
      : null;
  }

  _swipeEnd(event) {
    const start = this._swipe;
    this._swipe = null;
    const touch = event.changedTouches && event.changedTouches[0];
    if (!start || !touch) return;
    const dx = touch.clientX - start.x;
    const dy = touch.clientY - start.y;
    if (dx > 70 && Math.abs(dy) < dx / 2 && Date.now() - start.time < 800) {
      this.dispatchEvent(new CustomEvent("hass-toggle-menu", { bubbles: true, composed: true, detail: { open: true } }));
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
  }
}

if (!customElements.get("tariffy-glow-panel")) {
  customElements.define("tariffy-glow-panel", TariffyGlowPanel);
}
