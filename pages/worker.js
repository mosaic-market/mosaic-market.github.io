// Runs the shop's Python backend in the browser, off the page's own thread. The code is
// the shop's own files as they are; Pyodide is Python compiled for browsers.
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

const SHOP_FILES = [
  "shop/app.py", "shop/errors.py", "shop/request_body.py", "shop/screens.py", "shop/store.py",
  "shop/account/layout.html", "shop/account/overview.html", "shop/account/routes.py",
  "shop/address/address.html", "shop/address/address.py", "shop/address/service.py",
  "shop/catalogue/filters.html", "shop/catalogue/filters.py", "shop/catalogue/pattern.py",
  "shop/catalogue/patterns.py", "shop/catalogue/routes.py", "shop/catalogue/service.py",
  "shop/orders/order.html", "shop/orders/order.py", "shop/stock/stock.py",
  "shop/wish_list/service.py", "shop/wish_list/wish_list.html",
];
const FOLDERS = [
  "shop/account", "shop/address", "shop/catalogue", "shop/orders", "shop/static/pictures",
  "shop/stock", "shop/wish_list",
];

let backend;

async function download(address) {
  const res = await fetch(new URL(address, import.meta.url));
  if (!res.ok) throw new Error(`${address} answered ${res.status}`);
  return res.text();
}

async function start({ snapshot }) {
  const [python, ...sources] = await Promise.all([
    loadPyodide({ packages: ["starlette", "anyio", "idna", "jinja2"] }),
    download("backend.py"), ...SHOP_FILES.map((name) => download(`../${name}`)),
  ]);
  FOLDERS.forEach((folder) => python.FS.mkdirTree(`/home/pyodide/${folder}`));
  ["backend.py", ...SHOP_FILES].forEach((name, i) => python.FS.writeFile(`/home/pyodide/${name}`, sources[i]));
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
