// Video Assistant panel: shows the Video Assistant web app inside Home
// Assistant, the way Music Assistant's panel does. Not run in a real browser
// yet: written from HA's custom-panel docs.
class VideoAssistantPanel extends HTMLElement {
  set panel(panel) {
    this._url = (panel.config || {}).url || "";
    this._render();
  }
  set hass(_hass) {}   // HA assigns it; the page does not need it
  set narrow(_n) {}
  set route(_r) {}

  _render() {
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    const root = this.shadowRoot;
    root.innerHTML = "";
    const style = document.createElement("style");
    style.textContent = `
      :host { display: block; height: 100%; width: 100%; background: #111; }
      iframe { border: 0; width: 100%; height: 100%; display: block; }
      .msg { color: #ddd; font: 15px/1.5 sans-serif; padding: 24px; max-width: 560px; }
      a { color: #4fc3f7; }`;
    root.appendChild(style);
    const url = this._url;
    // The browser blocks an http page inside an https Home Assistant.
    if (location.protocol === "https:" && url.startsWith("http:")) {
      const d = document.createElement("div");
      d.className = "msg";
      d.innerHTML = "Home Assistant is on https, but the Video Assistant address is http, " +
        "so the browser will not show it here. Set a https address in the " +
        "integration options (Panel URL), or open it directly: ";
      const a = document.createElement("a");
      a.href = url; a.target = "_blank"; a.rel = "noopener"; a.textContent = url;
      d.appendChild(a);
      root.appendChild(d);
      return;
    }
    const f = document.createElement("iframe");
    f.src = url;
    f.setAttribute("allow", "fullscreen; autoplay; encrypted-media; picture-in-picture");
    root.appendChild(f);
  }
}
customElements.define("video-assistant-panel", VideoAssistantPanel);
