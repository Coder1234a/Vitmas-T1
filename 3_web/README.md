# Pokémon Explorer

A dashboard with live search, type filter and sorting. Plain HTML, CSS and JavaScript, with no libraries.

**Run:** open `index.html` in a browser. It needs internet.

![home](home.png)

## API and structure

It uses [PokeAPI](https://pokeapi.co), which is free and needs no key.

| Request | Used for |
|---|---|
| `/pokemon?limit=2000` | All names, for instant search |
| `/type` and `/type/fire` | The type list, and the Pokémon in one type |
| `/pokemon/25` | Picture, type, height and weight for one card |

`index.html` holds the layout and styles. `app.js` holds the logic:

1. `find()` gets the name list, then applies search, filter and sort.
2. `more()` fetches details for the next 20 and adds the cards.
3. `api()` makes every request, remembers answers, and turns failures into readable messages.

## How is the delay handled?

Requests use `async/await`, so the page never freezes, and a spinner shows until data arrives. Each search gets a number. If a slow old reply arrives after a newer search has started, it is ignored.

## What if the API is broken?

`api()` handles being offline, no answer within 10 seconds, an error status, and an unreadable reply separately. The user sees a message and a "Try again" button, never a blank page.

![error](api_error.png)

An empty search shows "No results found":

![none](no_results.png)

## Extras

- Debounce: search waits 300 ms after typing stops.
- "Load more" adds 20 at a time.
- The last search and the light/dark theme are saved in local storage.
- Works on [mobile](mobile_dark.png).
