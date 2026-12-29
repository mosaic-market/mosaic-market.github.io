# How the shop is built

Diagrams to find your way in the code. The rules behind them are in [CLAUDE.md](../CLAUDE.md).

**In short:** Python decides and prepares every screen. The browser shows the screen and passes on
what the shopper does.

1. [The shop on one page](#1-the-shop-on-one-page)
2. [What happens after a click](#2-what-happens-after-a-click)
3. [Which folder uses which](#3-which-folder-uses-which)
4. [How the objects are put together](#4-how-the-objects-are-put-together)
5. [The data](#5-the-data)
6. [What inherits from what](#6-what-inherits-from-what)
7. [The screens and their templates](#7-the-screens-and-their-templates)
8. [The JavaScript](#8-the-javascript)
9. [The online shop](#9-the-online-shop)
10. [Where to look](#10-where-to-look)

## 1. The shop on one page

```mermaid
mindmap
  root((Mosaic Market))
    Browse
      catalogue
        patterns
        filters
        sorting
      stock
    Buy
      cart
        cart
        checkout
      discounts
      store
        orders
        payments
    My account
      account
      orders
      wish_list
      address
    Sign in
      sign_in
      personas
    Page
      screens and templates
      static js
      static shop.css
```

## 2. What happens after a click

A shopper presses **Add to cart**. The browser remembers the cart; Python works out how the screen
looks with it.

```mermaid
sequenceDiagram
    actor Shopper
    participant Main as main.js
    participant Cart as CartActions
    participant Memory
    participant Screens as Screens (js)
    participant Routes as CatalogueRoutes
    participant Service as CatalogueService
    Shopper->>Main: presses a button with data-do="add-to-cart"
    Main->>Cart: add(button)
    Cart->>Memory: setQuantity(pattern, sheets)
    Cart->>Screens: refresh()
    Screens->>Routes: POST /api/screens/inventory with what Memory holds
    Routes->>Service: found(visit)
    Service-->>Routes: the patterns as this shopper sees them
    Routes-->>Screens: title and HTML from patterns.html
    Screens-->>Shopper: replaces the part marked data-part
```

Opening a screen works the same way, but `Screens.open()` replaces the whole screen. The address
after `#` names it: `#/cart` asks for `/api/screens/cart`.

## 3. Which folder uses which

An arrow means "uses". Arrows only point down, so a change can only affect what is above it.

```mermaid
flowchart TD
    app[app.py<br>puts the shop together]
    app --> account & cart & sign_in & catalogue & store
    account[account<br>my account screens] --> store & catalogue & wish_list & address & orders
    cart[cart<br>cart and checkout] --> address & stock & discounts & visit
    catalogue[catalogue<br>service, routes] --> wish_list & visit & stock
    visit[visit.py<br>the user and their choices] --> personas
    store[store.py<br>orders and payments] --> orders & address & stock & discounts & sign_in
    personas[personas<br>who sees what] --> patterns
    stock[stock<br>sheets left] --> patterns
    wish_list[wish_list<br>saved patterns] --> patterns
    sign_in[sign_in<br>accounts, sign in, about] --> patterns
    orders[orders<br>one order]
    address[address<br>main address]
    discounts[discounts.py<br>codes]
    patterns[catalogue<br>pattern, patterns, sorting]
```

`catalogue` appears twice: its data at the bottom uses no other feature, and its service at the top
combines the data with stock, wish list and persona. To keep the picture readable it leaves out small
helpers: `errors.py`, `money.py`, `request_body.py` and `screens.py`. It also leaves out the arrows
from `app.py`, `account`, `cart` and `store.py` to what lies further down.

## 4. How the objects are put together

`shop/app.py` creates every object once and hands it to those that need it. No class creates its
own helpers, except the small `PatternViewer` inside `CatalogueService`.

```mermaid
flowchart LR
    PATTERNS[(PATTERNS)] --> Stock & WishListService & CatalogueService
    Stock --> Store & CatalogueService & CartRoutes
    WishListService --> CatalogueService & AccountRoutes
    AddressService --> CartRoutes & AccountRoutes
    Store --> AccountRoutes
    Store -- recommendations --> CatalogueRoutes
    CatalogueService --> CatalogueRoutes & AccountRoutes
    VisitReader --> CatalogueRoutes & CartRoutes & AccountRoutes
    PATTERNS --> CartRoutes & SignInRoutes
```

Here an arrow means "is given to".

## 5. The data

```mermaid
classDiagram
    class Pattern {
        id, name, price
        rooms, material, picture
        opening_stock
        art
    }
    class PatternView {
        price and picture for this shopper
        stock_label, most
        in_cart, saved, can_add
    }
    class Stock {
        left() label() level()
        take() give_back()
    }
    class Visit {
        user, persona, cart
        sort, search, filters
        delivery, discount_code
    }
    class Cart {
        sheets, subtotal
        saving, total
    }
    class CartLine {
        quantity, total
    }
    class Order {
        items, total, refunded
        status, times
        move_to() timeline()
    }
    class Store {
        create_order() pay()
        ship() cancel()
    }
    Cart *-- CartLine
    CartLine --> Pattern
    PatternView ..> Pattern : made from
    PatternView ..> Visit : made for
    Stock --> Pattern : counts
    Visit --> Persona
    Store *-- Order
    Store --> Stock : takes and gives back sheets
```

An order goes through these statuses:

```mermaid
stateDiagram-v2
    [*] --> created
    created --> paid : pay
    paid --> shipped : ship
    created --> cancelled : cancel
    paid --> cancelled : cancel
```

**Where data lives:** the server keeps orders, payments, stock, wish lists and addresses in memory.
The browser keeps the sign-in, the cart and the sort order in its local storage. The search, the
filters, the delivery details and the discount code last until the page is reloaded.

## 6. What inherits from what

In Python, two families of classes use inheritance: personas and errors. All other classes are put
together from parts. In JavaScript only `ApiError` inherits, from the browser's own `Error`.

**Personas:** each one changes only what it sees differently. A new persona is a new class.

```mermaid
classDiagram
    class Persona {
        cannot_remove
        cannot_order
        can_type_last_name
        picture(pattern)
        price(pattern)
        can_add(pattern)
        in_order(patterns, order)
    }
    class ProblemPersona {
        can_type_last_name
        picture(pattern)
        can_add(pattern)
        in_order(patterns, order)
    }
    class ErrorPersona {
        cannot_remove
        cannot_order
    }
    class VisualPersona {
        price(pattern)
    }
    Persona <|-- ProblemPersona
    Persona <|-- ErrorPersona
    Persona <|-- VisualPersona
```

**Errors:** each one carries the HTTP status the shop answers with. `app.py` turns them all into an
answer in one place.

```mermaid
classDiagram
    class ShopError {
        status
    }
    ShopError <|-- BadRequest
    ShopError <|-- Unauthorized
    ShopError <|-- Forbidden
    ShopError <|-- NotFound
    ShopError <|-- Conflict
    Conflict <|-- OutOfStock
    class BadRequest { 400 }
    class Unauthorized { 401 }
    class Forbidden { 403 }
    class NotFound { 404 }
    class Conflict { 409 }
    class OutOfStock { too few sheets left }
```

## 7. The screens and their templates

| Address after `#` | Template | Prepared by |
|---|---|---|
| `/login` | `sign_in/sign_in.html` | `SignInRoutes` |
| `/about` | `sign_in/about.html` | `SignInRoutes` |
| `/inventory` | `catalogue/patterns.html` | `CatalogueRoutes` |
| `/product/3` | `catalogue/pattern.html` | `CatalogueRoutes` |
| `/cart` | `cart/cart.html` | `CartRoutes` |
| `/checkout/info` | `cart/details.html` | `CartRoutes` |
| `/checkout/overview` | `cart/overview.html` | `CartRoutes` |
| `/checkout/complete/1001` | `cart/complete.html` | `CartRoutes` |
| `/account` | `account/overview.html` | `AccountRoutes` |
| `/orders` | `orders/orders.html` | `AccountRoutes` |
| `/orders/1001` | `orders/order.html` | `AccountRoutes` |
| `/wish-list` | `wish_list/wish_list.html` | `AccountRoutes` |
| `/address` | `address/address.html` | `AccountRoutes` |

Templates share these parts:

```mermaid
flowchart LR
    layout[account/layout.html<br>the account menu] --> overview[account/overview.html] & order[orders/order.html] & wishes[wish_list/wish_list.html] & address[address/address.html]
    buttons[catalogue/buttons.html<br>cart button, heart, stock label] --> patterns[catalogue/patterns.html] & pattern[catalogue/pattern.html] & cart[cart/cart.html]
    steps[cart/steps.html<br>the checkout steps] --> details[cart/details.html] & check[cart/overview.html] & done[cart/complete.html]
```

Here an arrow means "is used in".

## 8. The JavaScript

`main.js` creates everything here. Each class of actions gets the parts in the box as one object, `shop`.

```mermaid
flowchart LR
    main[main.js<br>connects buttons and forms to actions]
    main --> AccountActions & CartActions & PatternActions & CheckoutActions & OrderActions
    AccountActions & CartActions & PatternActions & CheckoutActions & OrderActions --> shop
    subgraph shop
        Screens[Screens<br>opens and refreshes screens]
        Api[Api<br>talks to Python]
        Memory[Memory<br>what the browser remembers]
        Header[Header<br>top bar and menu]
        Toast[Toast<br>short messages]
    end
    Screens --> Api
    Screens --> Memory
    Api --> Memory
    Header --> Memory
```

A template and an action meet through three names:

| In the HTML | Meaning |
|---|---|
| `data-do="add-to-cart"` | The action a button starts |
| `data-form="sign-in"` | The action that gets a sent form |
| `data-part` | The part of a screen that is replaced after an action |

## 9. The online shop

On GitHub Pages there is no server. The same Python runs inside the visitor's browser.

```mermaid
flowchart LR
    index[index.html] --> start[pages/start.js]
    start -- shows --> page[shop/static/index.html]
    start -- starts --> client[pages/shop-worker.js]
    page -- asks /api/... --> client
    client <--> worker[pages/worker.js<br>runs Python]
    worker <--> backend[pages/backend.py]
    backend <--> shop[the shop's Python]
    client -- saves the shop's data --> storage[(the browser's<br>local storage)]
```

A new Python file or template of the shop must be listed in `pages/shop-files.js`.

## 10. Where to look

| To change | Open |
|---|---|
| A pattern, its price or stock | `shop/catalogue/patterns.py` |
| A filter | `shop/catalogue/filters.py` |
| A sort order | `shop/catalogue/sorting.py` |
| A discount code | `shop/discounts.py` |
| When an order may be paid or cancelled | `shop/orders/order.py` and `shop/store.py` |
| What a persona sees | `shop/personas/persona.py` |
| The wording of a screen | its template, see [the screens](#7-the-screens-and-their-templates) |
| Colours and layout | `shop/static/shop.css` |
| What a button does | its `data-do` name in `shop/static/js/*-actions.js` |
