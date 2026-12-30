import { describe } from "./api.js";

const SHOP_NAME = "Mosaic Market";
const HOME = "/inventory";
const SIGN_IN = "/login";

/** Shows the screens that Python prepares. The address after # names the screen. */
export class Screens {
  /** Puts the screens into `place`, using this api and memory. */
  constructor(place, api, memory) {
    Object.assign(this, { place, api, memory, opened: 0, refreshed: 0 });
  }

  /** The screen the browser's address asks for. */
  get asked() {
    const name = location.hash.replace(/^#\/?/, "");
    return name ? `/${name}` : HOME;
  }

  /** The screen to show: without a sign-in the sign-in screen, and after it any other. */
  get address() {
    if (!this.memory.signedIn) return SIGN_IN;
    return this.asked === SIGN_IN ? HOME : this.asked;
  }

  /** Changes the browser's address, which opens the screen. */
  goTo(address) {
    location.hash = `#${address}`;
  }

  /** Opens the screen the address asks for. Only the last one opened is shown. */
  async open() {
    const turn = ++this.opened;
    const address = this.address;
    if (address !== this.asked) return this.goTo(address);
    const answer = await this.ask(address).catch((error) => this.problem(error));
    if (turn !== this.opened) return;
    if (answer.go_to) this.goTo(answer.go_to);
    else this.show(answer);
  }

  /** Brings the changing part of the screen up to date and leaves the rest alone. */
  async refresh() {
    const [screen, turn] = [this.opened, ++this.refreshed];
    const { html } = await this.ask(this.address);
    if (screen !== this.opened || turn !== this.refreshed) return;
    const fresh = document.createElement("template");
    fresh.innerHTML = html;
    const part = fresh.content.querySelector("[data-part]");
    this.place.querySelector("[data-part]")?.replaceChildren(...part.childNodes);
  }

  /** Asks Python for a screen. */
  ask(address) {
    return this.api.post(`/api/screens${address}`, this.memory.forScreens());
  }

  /** Puts a whole screen on the page and tells the page about it. */
  show({ title, html }) {
    this.place.innerHTML = `<div class="view enter" tabindex="-1">${html}</div>`;
    document.title = `${title} · ${SHOP_NAME}`;
    window.scrollTo({ top: 0 });
    const view = this.place.firstElementChild;
    requestAnimationFrame(() => view.focus({ preventScroll: true }));
    view.dispatchEvent(new CustomEvent("screen-shown", { bubbles: true }));
  }

  /** The screen shown when the asked one cannot be. */
  problem(error) {
    const box = document.createElement("div");
    box.className = "empty-state";
    box.dataset.testid = "screen-error";
    box.innerHTML = `<p></p><a class="btn" href="#${HOME}">Browse patterns</a>`;
    box.firstElementChild.textContent = describe(error);
    return { title: "Not available", html: box.outerHTML };
  }
}
