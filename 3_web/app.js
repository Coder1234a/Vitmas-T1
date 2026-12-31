const U = "https://pokeapi.co/api/v2/", N = 20;
const $ = i => document.getElementById(i);
const C = {};              // answers already fetched, so nothing is requested twice
let a = [], p = 0, r = 0;  // a = matching Pokémon, p = how many are shown, r = latest request number

// Browser storage can be blocked, so reading and writing must not crash the page
function get(k) { try { return localStorage.getItem(k) || ""; } catch { return ""; } }
function put(k, v) { try { localStorage.setItem(k, v); } catch { /* not saved, page still works */ } }

// Get JSON from the API, with a 10 second limit and a clear message for each kind of failure
async function api(u) {
  if (C[u]) return C[u];
  let x;
  try {
    x = await fetch(U + u, { signal: AbortSignal.timeout(10000) });
  } catch (e) {
    if (!navigator.onLine) throw new Error("You are offline. Check your connection.");
    throw new Error(e.name === "TimeoutError" ? "The API took too long to answer." : "Could not reach the API.");
  }
  if (!x.ok) throw new Error(`The API returned an error (${x.status}).`);
  try {
    return C[u] = await x.json();
  } catch {
    throw new Error("The API sent a broken reply.");
  }
}

// Show a message; l = true adds the spinner, b = true adds a retry button
function say(s, l, b) {
  $("m").textContent = s;
  $("m").className = l ? "l" : "";
  if (!b) return;
  const x = document.createElement("button");
  x.textContent = "Try again";
  x.onclick = () => find();
  $("m").append(" ", x);
}

// Build one card. textContent is used so API text can never run as HTML
function card(d) {
  const k = document.createElement("div"), i = new Image(), h = document.createElement("h2");
  k.className = "k";
  i.src = d.sprites.other?.["official-artwork"]?.front_default || d.sprites.front_default || "";
  i.alt = h.textContent = d.name;
  k.append(i, h);
  for (const s of ["Type: " + d.types.map(x => x.type.name).join(", "), `Height ${d.height / 10} m, weight ${d.weight / 10} kg`]) {
    const e = document.createElement("p");
    e.textContent = s;
    k.append(e);
  }
  return k;
}

// Fetch and add the next 20 cards; if a newer search has started, throw this one away
async function more(c = r) {
  $("n").hidden = true;
  say("Loading...", true);
  try {
    const d = await Promise.all(a.slice(p, p + N).map(x => api("pokemon/" + x.id)));
    if (c !== r) return;
    $("g").append(...d.map(card));
    p += d.length;
    say(`Showing ${p} of ${a.length}`);
    $("n").hidden = p >= a.length;
  } catch (e) {
    if (c === r) say(e.message, false, true);
  }
}

// Apply search, type filter and sort, then show the first page
async function find() {
  const c = ++r, q = $("q").value.trim().toLowerCase(), t = $("t").value;
  put("q", q);
  $("g").replaceChildren();
  $("n").hidden = true;
  say("Loading...", true);
  try {
    const x = t ? (await api("type/" + t)).pokemon.map(x => x.pokemon) : (await api("pokemon?limit=2000")).results;
    if (c !== r) return;
    a = x.map(x => ({ name: x.name, id: +x.url.split("/").at(-2) })).filter(x => x.name.includes(q));
    a.sort((x, y) => $("o").value === "az" ? x.name.localeCompare(y.name) : x.id - y.id);
    p = 0;
    if (a.length) await more(c);
    else say("No results found. Try another name or type.");
    if ($("t").length === 1) types();
  } catch (e) {
    if (c === r) say(e.message, false, true);
  }
}

// Fill the type dropdown; if this fails, search still works without it
async function types() {
  try {
    const d = (await api("type?limit=100")).results.filter(x => !["unknown", "shadow", "stellar"].includes(x.name));
    if ($("t").length === 1) $("t").append(...d.map(x => new Option(x.name, x.name)));
  } catch (e) {
    console.warn("Type list not loaded:", e.message);
  }
}

// Debounce: wait until typing has stopped for 300 ms before searching
let w;
$("q").oninput = () => { clearTimeout(w); w = setTimeout(find, 300); };
$("f").onsubmit = e => { e.preventDefault(); clearTimeout(w); find(); };
$("t").onchange = $("o").onchange = find;
$("n").onclick = () => more();
$("d").onclick = () => put("d", document.documentElement.classList.toggle("dark") ? "1" : "");
document.documentElement.classList.toggle("dark", get("d") === "1");
$("q").value = get("q");
find();
