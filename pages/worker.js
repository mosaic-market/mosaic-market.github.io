// Runs the shop's own Python in the browser, off the page's own thread. Pyodide is Python
// compiled for browsers.
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";
import { SHOP_FILES } from "./shop-files.js";

const PACKAGES = ["starlette", "anyio", "idna", "jinja2"];
const HOME = "/home/pyodide";
const EMPTY_FOLDER = "shop/static"; // app.py serves this folder; the browser gets its files itself

/** Fetches one file of the site as text. */
async function download(address) {
  const response = await fetch(new URL(address, import.meta.url));
  if (!response.ok) throw new Error(`${address} answered ${response.status}`);
  return response.text();
}

/** The shop's Python, ready to answer requests. */
class PythonShop {
  /** Starts Python with the shop's files and the visitor's saved data. */
  async start({ snapshot }) {
    const [python, backend, ...sources] = await Promise.all([
      loadPyodide({ packages: PACKAGES }),
      download("backend.py"),
      ...SHOP_FILES.map((name) => download(`../${name}`)),
    ]);
    python.FS.mkdirTree(`${HOME}/${EMPTY_FOLDER}`);
    this.write(python, "backend.py", backend);
    SHOP_FILES.forEach((name, place) => this.write(python, name, sources[place]));
    this.backend = python.pyimport("backend");
    if (snapshot) this.backend.restore(snapshot);
  }

  /** Puts a file where Python finds it. */
  write(python, name, text) {
    const path = `${HOME}/${name}`;
    python.FS.mkdirTree(path.slice(0, path.lastIndexOf("/")));
    python.FS.writeFile(path, text);
  }

  /** Answers one request of the page. */
  async answer({ method, path, headers, body }) {
    return JSON.parse(await this.backend.answer(method, path, JSON.stringify(headers), body));
  }
}

const shop = new PythonShop();
let lastJob = Promise.resolve();

/** Does what a message asks and sends the result, or the error, back to the page. */
async function handle({ id, start, request }) {
  try {
    const result = start ? await shop.start(start) : await shop.answer(request);
    self.postMessage({ id, result: result ?? null });
  } catch (error) {
    self.postMessage({ id, error: String(error) });
  }
}

/** Takes messages one after the other, in the order they came. */
self.onmessage = ({ data }) => {
  lastJob = lastJob.then(() => handle(data));
};
