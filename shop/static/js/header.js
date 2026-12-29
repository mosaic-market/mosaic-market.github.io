const byId = (id) => document.getElementById(id);

/** The bar at the top and the side menu, which every screen shares. */
export class Header {
  /** Reads the user from this memory. */
  constructor(memory) {
    this.memory = memory;
  }

  /** Shows who is signed in, and the links only a signed-in user needs. */
  showUser() {
    const { signedIn, user, persona } = this.memory;
    for (const id of ["menu-button", "cart-link", "wish-link", "account-link"]) byId(id).hidden = !signedIn;
    byId("who").textContent = signedIn ? `Signed in as ${user}` : "Not signed in";
    document.body.dataset.persona = persona || "";
  }

  /** Shows the number of sheets in the cart. */
  showCart() {
    const badge = byId("cart-count");
    badge.textContent = this.memory.sheets;
    badge.dataset.empty = this.memory.sheets === 0;
  }

  /** Makes the cart number jump, so that the shopper sees it changed. */
  bumpCart() {
    this.showCart();
    const badge = byId("cart-count");
    badge.classList.remove("bump");
    void badge.offsetWidth; // the browser restarts the animation only after a new layout
    badge.classList.add("bump");
  }

  /** Shows how many patterns are on the wish list. */
  showWishes(count) {
    byId("wish-count").textContent = count;
  }

  /** Opens the side menu. */
  openMenu() {
    this.setMenu(true);
    byId("menu-close").focus();
  }

  /** Closes the side menu. */
  closeMenu() {
    this.setMenu(false);
    if (this.memory.signedIn) byId("menu-button").focus();
  }

  /** Opens or closes the menu, also for keyboards and screen readers. */
  setMenu(open) {
    byId("drawer").classList.toggle("open", open);
    byId("scrim").classList.toggle("open", open);
    byId("drawer").setAttribute("aria-hidden", !open);
    byId("drawer").inert = !open;
    byId("menu-button").setAttribute("aria-expanded", open);
  }
}
