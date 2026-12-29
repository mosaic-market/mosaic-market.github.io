import { ApiError } from "./api.js";
import { showError } from "./forms.js";

const byId = (id) => document.getElementById(id);

/** The steps from the delivery details to a paid order. */
export class CheckoutActions {
  /** Works on this shop: its memory, header, screens, api and toast. */
  constructor(shop) {
    this.shop = shop;
  }

  /** The names used in data-do, each with its action. */
  get actions() {
    return {
      "apply-discount": () => this.applyDiscount(),
      "place-order": (button) => this.placeOrder(button),
    };
  }

  /** The names used in data-form, each with what happens when the form is sent. */
  get forms() {
    return { delivery: (form, details) => this.saveDelivery(details) };
  }

  /** Remembers where the sheets go and opens the overview. */
  saveDelivery(details) {
    this.shop.memory.delivery = details;
    this.shop.screens.goTo("/checkout/overview");
  }

  /** Uses the typed discount code. Answers whether the code can be used. */
  async applyDiscount() {
    const { memory, screens, toast } = this.shop;
    const code = this.typedCode();
    if (code && !(await this.isKnown(code))) return false;
    byId("code-error").hidden = true;
    memory.discountCode = code;
    if (code) toast.tell(`${code} applied.`);
    await screens.refresh();
    return true;
  }

  /** Asks the shop about a code, and shows what it says about an unknown one. */
  async isKnown(code) {
    try {
      await this.shop.api.post("/api/discounts", { code });
      return true;
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      showError(byId("code-error"), error.message);
      return false;
    }
  }

  /** The code in the discount box, in capitals. */
  typedCode() {
    return byId("discount").value.trim().toUpperCase();
  }

  /** Places the order and pays for it. A code that was typed but not applied is applied first. */
  async placeOrder(button) {
    if (button.dataset.refusal) {
      console.error("Checkout failed: payment service unavailable.");
      return this.shop.toast.warn(button.dataset.refusal);
    }
    button.disabled = true;
    const typed = this.typedCode();
    const usable = !typed || typed === this.shop.memory.discountCode || (await this.applyDiscount());
    if (usable) await this.buy(button);
    else button.disabled = false;
  }

  /** Orders what is in the cart, pays, and thanks the shopper. */
  async buy(button) {
    const { memory, header, screens } = this.shop;
    button.textContent = "Placing order…";
    try {
      const order = await this.sendOrder();
      memory.emptyCart();
      memory.discountCode = "";
      header.bumpCart();
      screens.goTo(`/checkout/complete/${order.id}`);
    } catch (error) {
      button.textContent = "Place order";
      button.disabled = false;
      throw error;
    }
  }

  /** Sends the order and its payment to the shop. */
  async sendOrder() {
    const { api, memory } = this.shop;
    const items = [...memory.cart].map(([product_id, qty]) => ({ product_id, qty }));
    const order = await api.post("/api/orders", {
      items, discount_code: memory.discountCode || null, ship_to: memory.delivery,
    });
    return api.post(`/api/orders/${order.id}/pay`);
  }
}
