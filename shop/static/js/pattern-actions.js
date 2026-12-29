const PATIENCE = 900; // milliseconds the page waits for recommendations
const byId = (id) => document.getElementById(id);

/** What a shopper can do on the patterns screen: search, sort, filter and save patterns. */
export class PatternActions {
  /** Works on this shop: its memory, header, screens and api. */
  constructor(shop) {
    this.shop = shop;
  }

  /** The names used in data-do, each with its action. */
  get actions() {
    return {
      "clear-search": () => this.clearSearch(),
      "clear-filters": () => this.clearFilters(),
      "save-wish": ({ dataset }) => this.changeWishes("POST", "", { product_id: Number(dataset.id) }),
      "remove-wish": ({ dataset }) => this.changeWishes("DELETE", `/${dataset.id}`),
    };
  }

  /** Gets a freshly shown patterns screen going. Other screens have none of its parts. */
  start() {
    if (!byId("filter-panel")) return;
    byId("filter-panel").open = matchMedia("(min-width: 901px)").matches;
    byId("search").addEventListener("input", ({ target }) => this.search(target));
    byId("sort").addEventListener("change", ({ target }) => this.sort(target.value));
    byId("filter-form").addEventListener("change", () => this.filter());
    this.showRecommendations(byId("picks"));
  }

  /** Searches shortly after the shopper stops typing. */
  search(box) {
    this.shop.memory.search = box.value;
    clearTimeout(this.typing);
    this.typing = setTimeout(() => box.isConnected && this.refresh(), 100 + Math.random() * 400);
  }

  /** Changes the order of the patterns. */
  sort(order) {
    this.shop.memory.sortBy(order);
    return this.refresh();
  }

  /** Shows the patterns that fit the ticked boxes. */
  filter() {
    const filters = {};
    for (const [group, value] of new FormData(byId("filter-form"))) (filters[group] ??= []).push(value);
    this.shop.memory.filters = filters;
    return this.refresh();
  }

  /** Empties the search box and shows all patterns again. */
  async clearSearch() {
    this.shop.memory.search = byId("search").value = "";
    await this.refresh();
    byId("search")?.focus();
  }

  /** Unticks every box. */
  clearFilters() {
    for (const box of byId("filter-form").elements) box.checked = false;
    return this.filter();
  }

  /** Puts a pattern on the wish list or takes it off, and shows the new state. */
  async changeWishes(method, path, body) {
    const { product_ids } = await this.shop.api.send(method, `/api/wish-list${path}`, body);
    this.shop.header.showWishes(product_ids.length);
    await this.shop.screens.refresh();
  }

  /** Shows the recommendations, or a sorry line when they take too long. */
  async showRecommendations(row) {
    const { screens } = this.shop;
    const tooLate = new Promise((_, reject) => setTimeout(() => reject(new Error("too late")), PATIENCE));
    try {
      row.innerHTML = (await Promise.race([screens.ask("/recommendations"), tooLate])).html;
    } catch {
      row.innerHTML = `<p class="per">${row.dataset.late}</p>`;
    }
  }

  /** Updates the patterns. Problems are shown by whoever handles the page's errors. */
  refresh() {
    return this.shop.screens.refresh().catch(this.shop.report);
  }
}
