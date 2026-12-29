// Opens the shop on GitHub Pages, where no server runs: the shop's Python answers from inside
// the visitor's browser.
import { ShopWorker } from "./shop-worker.js";

/** Fetches the shop's page. */
async function shopPage() {
  const response = await fetch("shop/static/index.html");
  if (!response.ok) throw new Error(`the shop page answered ${response.status}`);
  return response.text();
}

/** Lets the worker answer the shop's own addresses. All others still go to the network. */
function sendShopRequestsTo(worker) {
  const network = window.fetch.bind(window);
  window.fetch = (path, options) =>
    String(path).startsWith("/api/") ? worker.fetch(path, options) : network(path, options);
}

/** Replaces this page with the shop's page. */
function showPage(html) {
  document.open();
  document.write(html);
  document.close();
}

/** Starts the shop and opens it. */
async function openShop() {
  const worker = new ShopWorker();
  const [html] = await Promise.all([shopPage(), worker.start()]);
  sendShopRequestsTo(worker);
  showPage(html);
}

openShop().catch((error) => {
  console.error(error);
  document.getElementById("status").textContent =
    "The shop could not be opened. Check your connection and reload the page.";
});
