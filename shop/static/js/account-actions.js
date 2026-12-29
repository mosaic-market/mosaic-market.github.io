import { ApiError, describe } from "./api.js";
import { fail } from "./forms.js";

/** Signing in and out, and what the shop remembers about a user. */
export class AccountActions {
  /** Works on this shop: its memory, header, screens, api and toast. */
  constructor(shop) {
    this.shop = shop;
  }

  /** The names used in data-do, each with its action. */
  get actions() {
    return {
      "fill-account": ({ dataset }) => this.fillAccount(dataset.fill, dataset.pw),
      "log-out": () => this.logOut(),
      "reset-app": () => this.resetApp(),
    };
  }

  /** The names used in data-form, each with what happens when the form is sent. */
  get forms() {
    return {
      "sign-in": (form, details) => this.signIn(form, details),
      address: (form, details) => this.saveAddress(form, details),
    };
  }

  /** Writes a test account into the sign-in form. */
  fillAccount(username, password) {
    document.getElementById("username").value = username;
    document.getElementById("password").value = password;
    document.getElementById("sign-in").focus();
  }

  /** Signs in and opens the patterns, or shows why it did not work. */
  async signIn(form, details) {
    const button = form.querySelector("[type=submit]");
    button.disabled = true;
    button.textContent = "Signing in…";
    try {
      await this.startSession(details);
      this.shop.screens.goTo("/inventory");
    } catch (error) {
      fail(form, error instanceof ApiError ? error.message : describe(error));
      button.disabled = false;
      button.textContent = "Sign in";
    }
  }

  /** Sends the sign-in details and remembers the user. */
  async startSession(details) {
    const { api, memory, header } = this.shop;
    const { token, username, persona } = await api.post("/api/auth/login", details);
    memory.signIn({ token, user: username, persona });
    header.showUser();
    header.showCart();
    await this.countWishes();
  }

  /** Shows the size of the wish list in the header. */
  async countWishes() {
    const { product_ids } = await this.shop.api.get("/api/wish-list");
    this.shop.header.showWishes(product_ids.length);
  }

  /** Continues a saved session. One the shop no longer knows is dropped. */
  async resume() {
    const { memory, header } = this.shop;
    if (!memory.signedIn) return;
    try {
      await this.countWishes();
    } catch {
      memory.signOut();
    }
    header.showCart();
  }

  /** Forgets the user and shows the sign-in screen. */
  logOut() {
    const { memory, header, screens } = this.shop;
    memory.signOut();
    header.closeMenu();
    header.showUser();
    header.showCart();
    screens.goTo("/login");
  }

  /** Empties the cart and forgets every choice. */
  async resetApp() {
    const { memory, header, screens, toast } = this.shop;
    memory.emptyCart();
    memory.forgetChoices();
    header.bumpCart();
    header.closeMenu();
    toast.tell("App state reset: your cart is empty.");
    await screens.open();
  }

  /** Saves the main address, or shows which detail is missing. */
  async saveAddress(form, details) {
    try {
      await this.shop.api.send("PUT", "/api/address", details);
      form.querySelector("[data-error]").hidden = true;
      this.shop.toast.tell("Address saved.");
    } catch (error) {
      fail(form, error instanceof ApiError ? error.message : describe(error));
    }
  }
}
