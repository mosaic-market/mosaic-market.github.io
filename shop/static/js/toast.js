const ERROR_TIME = 9000; // milliseconds
const NEWS_TIME = 4000;

/** The short message at the bottom of the page. */
export class Toast {
  /** Uses the page's toast element. */
  constructor(element) {
    this.element = element;
  }

  /** Shows good news, with an Undo button when `undo` is given. */
  tell(message, undo) {
    this.show(message, "ok", NEWS_TIME);
    if (undo) this.element.append(this.undoButton(undo));
  }

  /** Shows that something went wrong. */
  warn(message) {
    this.show(message, "error", ERROR_TIME);
  }

  /** Puts a message on the page for some time. */
  show(message, kind, time) {
    this.element.textContent = message;
    this.element.className = kind === "error" ? "toast error" : "toast";
    this.element.dataset.kind = kind;
    this.element.hidden = false;
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.hide(), time);
  }

  /** Takes the message away. */
  hide() {
    this.element.hidden = true;
  }

  /** The button that takes the last action back. */
  undoButton(undo) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = "Undo";
    button.dataset.testid = "undo";
    button.addEventListener("click", () => {
      this.hide();
      undo();
    });
    return button;
  }
}
