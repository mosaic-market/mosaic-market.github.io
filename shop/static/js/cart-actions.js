/** What a shopper can do with the cart. */
export class CartActions {
  /** Works on this shop: its memory, header, screens and toast. */
  constructor(shop) {
    this.shop = shop;
  }

  /** The names used in data-do, each with its action. */
  get actions() {
    return {
      "add-to-cart": (button) => this.add(button),
      "fill-cart": (button) => this.fill(button),
      "change-quantity": (button) => this.changeQuantity(button),
      "remove-from-cart": (button) => this.remove(button),
    };
  }

  /** Puts a pattern in the cart and stays on the screen. */
  async add(button) {
    this.put(button);
    await this.shop.screens.refresh();
  }

  /** Puts several patterns in the cart and opens it. */
  fill(button) {
    this.put(button);
    this.shop.screens.goTo("/cart");
  }

  /** Adds the sheets a button stands for, as far as the shop has them. */
  put(button) {
    const { memory, header } = this.shop;
    for (const { id, quantity, most } of JSON.parse(button.dataset.sheets)) {
      memory.setQuantity(id, Math.min((memory.cart.get(id) || 0) + quantity, most));
    }
    header.bumpCart();
  }

  /** One sheet more or fewer. */
  async changeQuantity({ dataset }) {
    const { memory, header, screens } = this.shop;
    const id = Number(dataset.id);
    const wanted = (memory.cart.get(id) || 0) + Number(dataset.step);
    memory.setQuantity(id, Math.min(wanted, Number(dataset.most)));
    header.bumpCart();
    await screens.refresh();
  }

  /** Takes a pattern out of the cart and offers to undo it. */
  async remove({ dataset }) {
    const { memory, header, screens, toast } = this.shop;
    if (dataset.refusal) {
      console.error("Failed to remove item from cart.");
      return toast.warn(dataset.refusal);
    }
    const id = Number(dataset.id);
    const quantity = memory.cart.get(id) || 1;
    memory.setQuantity(id, 0);
    header.bumpCart();
    toast.tell(`${dataset.name} removed from your cart.`, () => this.putBack(id, quantity));
    await screens.refresh();
  }

  /** Puts a removed pattern back with the quantity it had. */
  async putBack(id, quantity) {
    this.shop.memory.setQuantity(id, quantity);
    await this.shop.screens.open();
  }
}
