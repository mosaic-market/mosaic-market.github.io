const SAVED_SHOP = "mm-pages-shop";

/** The shop's data from the last visit, or null for a new visitor. */
function savedShop() {
  try {
    return localStorage.getItem(SAVED_SHOP);
  } catch {
    return null;
  }
}

/** Keeps the shop's data for the next visit. In a private window it lasts until a reload. */
function saveShop(snapshot) {
  try {
    localStorage.setItem(SAVED_SHOP, snapshot);
  } catch (error) {
    console.warn("the shop was not saved", error);
  }
}

/** Passes requests to the Python shop in worker.js and hands back its answers. */
export class ShopWorker {
  /** Starts the worker. */
  constructor() {
    this.waiting = new Map();
    this.lastId = 0;
    this.worker = new Worker(new URL("worker.js", import.meta.url), { type: "module" });
    this.worker.onmessage = ({ data }) => this.finish(data);
    this.worker.onerror = ({ message }) => this.failAll(message || "the shop did not start");
  }

  /** Starts the shop with the data of the last visit. */
  start() {
    return this.ask({ start: { snapshot: savedShop() } });
  }

  /** Answers like the browser's own fetch does. */
  async fetch(path, { method = "GET", headers = {}, body = "" } = {}) {
    const answer = await this.ask({ request: { method, path, headers, body } });
    saveShop(answer.snapshot);
    return new Response(answer.body, { status: answer.status, headers: answer.headers });
  }

  /** Sends a message and waits for its answer. */
  ask(message) {
    return new Promise((resolve, reject) => {
      const id = ++this.lastId;
      this.waiting.set(id, { resolve, reject });
      this.worker.postMessage({ id, ...message });
    });
  }

  /** Hands an answer to whoever waits for it. */
  finish({ id, result, error }) {
    const { resolve, reject } = this.waiting.get(id);
    this.waiting.delete(id);
    if (error) reject(new Error(error));
    else resolve(result);
  }

  /** Tells everyone who waits that the worker stopped. */
  failAll(message) {
    for (const { reject } of this.waiting.values()) reject(new Error(message));
    this.waiting.clear();
  }
}
