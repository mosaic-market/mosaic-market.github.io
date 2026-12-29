const SESSION = "mm-session";
const SORT = "mm-sort";
const cartOf = (user) => `mm-cart-${user}`;

/** Reads a saved value. Nothing is saved, or it cannot be read: null. */
function load(key) {
  try {
    return JSON.parse(localStorage.getItem(key));
  } catch {
    return null;
  }
}

/** Saves a value. In a private window it only lasts until the page is reloaded. */
function save(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch (error) {
    console.warn(`${key} was not saved`, error);
  }
}

/** What the browser remembers: who is signed in, the cart, and the choices on the screens. */
export class Memory {
  /** Starts with the choices of a new visitor and the saved session, if any. */
  constructor() {
    this.sort = load(SORT) || "az";
    this.search = "";
    this.forgetUser();
    const session = load(SESSION);
    if (session?.token) this.useSession(session);
  }

  /** Whether someone is signed in. */
  get signedIn() {
    return Boolean(this.token);
  }

  /** The number of sheets in the cart. */
  get sheets() {
    return [...this.cart.values()].reduce((sum, quantity) => sum + quantity, 0);
  }

  /** Remembers a user after signing in, and brings back their cart. */
  signIn(session) {
    this.useSession(session);
    save(SESSION, session);
  }

  /** Forgets the user. Their cart stays saved for the next sign-in. */
  signOut() {
    this.forgetUser();
    save(SESSION, null);
  }

  /** Takes over a session and loads its cart. */
  useSession({ token, user, persona }) {
    Object.assign(this, { token, user, persona, cart: new Map(load(cartOf(user)) || []) });
  }

  /** Empties everything that belongs to one user. */
  forgetUser() {
    Object.assign(this, { token: null, user: null, persona: null, cart: new Map() });
    this.forgetChoices();
  }

  /** Forgets the delivery details, the discount code and the filters. */
  forgetChoices() {
    Object.assign(this, { delivery: null, discountCode: "", filters: {} });
  }

  /** Sets how many sheets of a pattern are in the cart. None takes the pattern out. */
  setQuantity(productId, quantity) {
    if (quantity > 0) this.cart.set(productId, quantity);
    else this.cart.delete(productId);
    save(cartOf(this.user), [...this.cart]);
  }

  /** Empties the cart. */
  emptyCart() {
    this.cart.clear();
    save(cartOf(this.user), []);
  }

  /** Remembers the sort order, also after a reload. */
  sortBy(order) {
    this.sort = order;
    save(SORT, order);
  }

  /** What Python needs to know to prepare a screen. */
  forScreens() {
    const { sort, search, filters, delivery, discountCode } = this;
    return { cart: [...this.cart], sort, search, filters, delivery, discount_code: discountCode };
  }
}
