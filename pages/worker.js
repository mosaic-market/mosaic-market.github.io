// Runs the shop's Python backend in the browser, off the page's own thread. The code is
// shop/app.py and shop/store.py as they are; Pyodide is Python compiled for browsers.
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

const SHOP_FILES = { "shop/app.py": "../shop/app.py", "shop/store.py": "../shop/store.py", "backend.py": "backend.py" };

let backend;

async function download(address) {
  const res = await fetch(new URL(address, import.meta.url));
  if (!res.ok) throw new Error(`${address} answered ${res.status}`);
  return res.text();
}

async function start({ snapshot }) {
  const [python, ...sources] = await Promise.all([
    loadPyodide({ packages: ["starlette", "anyio", "idna"] }),
    ...Object.values(SHOP_FILES).map(download),
  ]);
  python.FS.mkdirTree("/home/pyodide/shop");
  Object.keys(SHOP_FILES).forEach((name, i) => python.FS.writeFile(`/home/pyodide/${name}`, sources[i]));
  backend = python.pyimport("backend");
  if (snapshot) backend.restore(snapshot);
}

async function answer({ method, path, headers, body }) {
  return JSON.parse(await backend.answer(method, path, JSON.stringify(headers), body));
}

let queue = Promise.resolve();
self.onmessage = ({ data }) => {
  queue = queue.then(async () => {
    try {
      const result = data.start ? await start(data.start) : await answer(data.request);
      self.postMessage({ id: data.id, result: result ?? null });
    } catch (error) {
      self.postMessage({ id: data.id, error: String(error) });
    }
  });
};
