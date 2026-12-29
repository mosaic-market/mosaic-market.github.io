// Puts the page together. Python prepares every screen; this code opens the screens and passes on
// what the shopper does. A button names its action in data-do, a form in data-form.
import { AccountActions } from "./account-actions.js";
import { Api, describe } from "./api.js";
import { CartActions } from "./cart-actions.js";
import { CheckoutActions } from "./checkout-actions.js";
import { dismissError, sendForm } from "./forms.js";
import { Header } from "./header.js";
import { Memory } from "./memory.js";
import { OrderActions } from "./order-actions.js";
import { PatternActions } from "./pattern-actions.js";
import { Screens } from "./screens.js";
import { Toast } from "./toast.js";

const memory = new Memory();
const api = new Api(memory);
const header = new Header(memory);
const toast = new Toast(document.getElementById("toast"));
const screens = new Screens(document.getElementById("app"), api, memory);
const report = (error) => toast.warn(describe(error));
const shop = { memory, api, header, toast, screens, report };

const account = new AccountActions(shop);
const checkout = new CheckoutActions(shop);
const patterns = new PatternActions(shop);
const actions = {
  ...account.actions, ...checkout.actions, ...patterns.actions,
  ...new CartActions(shop).actions, ...new OrderActions(shop).actions,
  "open-menu": () => header.openMenu(),
  "close-menu": () => header.closeMenu(),
  "dismiss-error": dismissError,
};
const forms = { ...account.forms, ...checkout.forms };

/** Runs the action of the button that was pressed. */
async function onClick({ target }) {
  if (target.closest("#drawer a")) header.closeMenu();
  const button = target.closest("[data-do]");
  if (button) await actions[button.dataset.do](button);
}

/** Runs the action of the form that was sent. */
async function onSubmit(event) {
  event.preventDefault();
  if (event.target.dataset.form) await sendForm(event.target, forms);
}

/** Opens the screen the new address asks for. */
async function onAddressChange() {
  header.closeMenu();
  await screens.open();
}

/** Continues the last visit and opens the first screen. */
async function start() {
  await account.resume();
  header.showUser();
  await screens.open();
  document.body.dataset.ready = "true";
}

document.addEventListener("click", (event) => onClick(event).catch(report));
document.addEventListener("submit", (event) => onSubmit(event).catch(report));
document.addEventListener("keydown", ({ key }) => key === "Escape" && header.closeMenu());
document.addEventListener("screen-shown", () => patterns.start());
window.addEventListener("hashchange", onAddressChange);
start();
