const inDollars = (cents) => `$${(cents / 100).toFixed(2)}`;

/** What a shopper can do with an order that was placed. */
export class OrderActions {
  /** Works on this shop: its screens, api and toast. */
  constructor(shop) {
    this.shop = shop;
  }

  /** The names used in data-do, each with its action. */
  get actions() {
    return {
      "pay-order": (button) => this.change(button, "pay", ({ id }) => `Order ${id} paid.`),
      "cancel-order": (button) => this.change(button, "cancel", (order) => this.cancelled(order)),
    };
  }

  /** Pays or cancels an order, says so and updates the list. The button rests meanwhile. */
  async change(button, action, message) {
    const { api, screens, toast } = this.shop;
    button.disabled = true;
    try {
      toast.tell(message(await api.post(`/api/orders/${button.dataset.id}/${action}`)));
      await screens.refresh();
    } finally {
      button.disabled = false;
    }
  }

  /** The message after cancelling, with the money that comes back. */
  cancelled({ id, refunded }) {
    return `Order ${id} cancelled${refunded ? `, ${inDollars(refunded)} refunded` : ""}.`;
  }
}
