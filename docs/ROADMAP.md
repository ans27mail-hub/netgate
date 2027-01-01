# Roadmap

Update this file at the end of every work session.

## Done

### v0.1 — starter (15 Oct 2026)
Search (SearXNG), crawl, save with the local AI (Ollama). Docker setup, `netgate` command.

### v0.2 — login and groups (15 Oct 2026)
Login, users, permissions, per-group access; groups with keywords and fields; design “D” directory layout.

### v0.3 — Discover + Enrich (15 Oct 2026)
Discover (find companies: name, city, country, website) and Enrich (fill missing fields, social links); night jobs with a time window; AI servers per job (Ollama, OpenRouter with spending limits, fallback); compact cards + big card, list view with columns, display width (fixed / % / full).

### v0.4 — crawler upgrade (16 Oct 2026)
Headless Chromium renderer container; next-page following; directory profiles; code-first extraction (emails incl. Cloudflare-hidden, phones, WhatsApp, social, schema.org); sitemap and useful pages; chunking long pages; page cache; robots.txt, per-site delay, retry; Settings → Crawler and Settings → Connections (eBay/Etsy keys).

### v0.5 — Inbox, directories, roles, help (16 Oct 2026)
- Left-sidebar layout (D4 mockups): Inbox, All contacts, directories, saved views, Requests, Settings, Help, Developer tools.
- Discovery **Inbox** (New / Enriched / Rejected), accept into any directory, reject with reasons, restore list; rejected stays rejected for that directory.
- **One record, many directories** (memberships); groups became directories; v0.4 listings became accepted members.
- **All contacts** with filter chips and saved views; directory pages with method badges and complete bar.
- **Search methods** per directory: Web search, Directory site search, **eBay Browse API** (find sellers + store lookup), Company website; Etsy / Amazon / Custom recipe shown as “later”.
- Fields with **Filled from** (AI + code, website only, manual only, eBay values) and Step (Find / Enrich).
- **New directory** in five steps.
- **Add contact by hand** (one / paste list / CSV), duplicate check, enrich steps, now / tonight, accept straight away.
- Edit a contact by hand; notes go to the AI.
- **Learning:** decision log, similarity suggestions (word hashes; optional Ollama embeddings), training-data export (JSONL).
- **Request controls:** pause / resume (with saved state) / stop / delete (30-day bin) / reject (keyword reject list) / run again / bulk / pause all; status tabs.
- **Roles:** Admin, Manager, Researcher, Viewer, Developer; permission grid; per-person exceptions (“custom”); directory access per person with role default.
- **Developer tools:** debug trace per request, app log, page tester, training export.
- **Help Center** (Markdown pages in `app/help/`), “?” on every page, Ask NetGate (local AI), What's new.
- Handover docs: `AGENTS.md`, `docs/*`, `CHANGELOG.md`, tests in `tests/`.

### v0.6 — Dashboard, Directories page, moving contacts, People (16 Oct 2026)
- **Dashboard** is the start page (logo and menu item): at-a-glance numbers, Needs attention (with action buttons), Quick actions, System status (AI server, renderer, search engine, eBay), Directories table, Recent activity.
- **Directories page**: one card per directory (contacts, Inbox waiting, % complete, methods, keywords, last search, run all keywords, Settings) + a “New directory” card; grid / list (remembered), sort. Directories are no longer listed in the sidebar.
- **Directory switcher** on a directory's page: tabs for every directory + “▾ Jump to…” with a search box + “← All directories”.
- **Move contacts**: on the card “Move here” / “Also add here” (with *from* when in several directories); in list view “Move there” (confirm box) / “Also add there”; on All contacts *From: all their directories or one*. Only moves; enrich as usual.
- **People** in the sidebar (tabs Users · Roles & permissions · Login history): users list with search / role / status / last login; add with “must choose own password”; reset password (logs out everywhere); disable; delete (data kept, “(deleted user)”); login history incl. failed attempts (180 days); roles: new / copy / rename / delete with “give its users this role”. Everyone: Settings → My password.

### v0.7 — tags, card styles, themes, who sees what, Existing Contacts, Handbook, backups (17 Oct 2026)
- **Tags**: Settings → Tags (colour from 10, order, “colour the card”, all directories or chosen ones, merge, delete); small tag bars under the Enrich button and a light card tint; tag bar with counts, Tag filter, sort by tag order, bulk Add / Remove tag; + Tag on the big card.
- **Card style A / B / C and fixed card width** per directory (Directory Settings → Cards) and in Display; Display “at most N per row”, so cards no longer squeeze.
- **Short Card Shows…** on the big card: choose up to 3 fields, for every card in the directory or only for me.
- **Themes** (Settings → Themes): theme for everyone, personal themes, follow dark mode, copy / edit with 8 colours, font (incl. Noto Sans), corners, spacing; built-in NetGate Classic and Dark.
- **Bigger Help window** with fixed header, inner scrolling and Ask at the bottom.
- **Debug page**: request actions, Back to Requests, Clear Debug Notes.
- **What each person sees**: directories all / selected / own (directories have an Owner); contacts all / own (own = found first or added); permission **See search methods**.
- **Existing Contacts** tab: contacts a person's search found that someone else found first (first finder kept). Per person: full card or chosen fields; permission **Enrich other people's contacts**.
- **Title Case** for headings, menus, tabs and buttons.
- **Developer Handbook** (Developer Tools → Handbook, permission Developer help): written guides + one page per feature (`docs/dev/`), automatic pages from the code (addresses, tables, permissions, settings, AI prompts, versions), search and Ask; a test fails when a feature has no page.
- **Automatic backups**: own `backup` container, every night (time and days kept in Settings → Backups), Back Up Now, download; `netgate backup` / `netgate restore` on the server only.
- **Running Jobs** panel on the Dashboard beside Quick Actions.

### v0.8 — delete only empty directories, cards fill the row, Edit and Run Again, Search Engines (18 Oct 2026)
- **Delete a directory only when empty** (point 2): blocked while it has contacts or companies waiting in its Inbox; reasons with links to the list and the Inbox filtered to the directory; refused on the server too.
- **Contact cards fill the row** (point 9): card width is a minimum; **Fill the row** (on by default) in Display and Directory Settings → Cards; “at most N per row” shares the width; off = exact width as in v0.7.
- **Edit and Run Again** (point 6): done / failed / stopped Discover requests can change text, directory, methods (if allowed) and depth (**Go Deeper**, levels 1–3) and run again in the same request; **Tries** history; Try N badge; “Nothing found — try different words or Go Deeper”; **Save as Keyword** for a try that found something. Plain Run Again keeps its methods. Pages read in earlier tries are not skipped yet (v0.9, point 5).
- **Settings → Search Engines** (point 3, free parts): engines on / off (SearXNG `engines=` parameter), status Working / Blocking / Not Answering with since when and why, links per engine (7 days), Test Each Engine, recent searches (`search_log`, 30 days); engine of each link in Debug; Dashboard warning and System status.

### v0.9 — stuck requests, pages read, stronger Enrich, Enrich steps, permissions, look, pop-ups (20 Oct 2026)
- **Stuck requests** (point 10): status *interrupted* when a worker starts (its queue's running requests) or after 30 minutes without progress; waiting requests re-queued at worker start; admins' **Force Stop** for Pausing / Stopping.
- **List of pages read** (point 5): `pages_read` for every page; Discover skips list pages read for the same directory within N days (Settings → Crawler, default 7) and pages of earlier tries; Enrich doesn't reopen a company's pages and reuses code finds; Debug and big card show the pages.
- **Stronger Enrich** (point 7): searches from what is known (website address, the search that found it, products, B2B sites, own words), Directory Settings → Enrich (words, steps, results per search, searches per contact), stop when filled, `fill` traces.
- **Enrich Now ▾ / Enrich Selected ▾** (point 11): steps with greyed reasons, Only Missing / Check All Again, extra words, remembered.
- **Permissions for every action** (point 12): *See the Dashboard*, *See the Inbox*, *See requests and AI jobs*; every page and button gated; role **Cards Only**.
- **Look like BrandPartners** (point 13): colour sets A–D, text + heading font (14 fonts), uploaded fonts, readable button text, **My Look** in Display (colours, fonts, text size).
- **Pop-ups close on outside click / Esc** (point 14), one menu at a time; also windows and the open card.

### v1.0 — Keyword Library, Browser search, Company page, Testing Guide, moving with different fields (20 Oct 2026)
Owner: “build v1.0 with everything, then we start testing and add modifications and bugs in the next version.” v1.0 = points 15, 18, 17, 4, 8, 1, 16.
- **Dashboard layout** (point 15): tiles `auto-fit` over the full width; Needs Attention and Running Jobs equal width.
- **Directory cards clickable anywhere** (point 18, owner 20 Oct 2026): cards and list rows open the directory (`data-href`, buttons and links inside keep working).
- **Keyword Library + Search Builder + languages** (point 17): categories, words, merge, CSV, use counts; languages per directory; local-AI translations saved once, editable, checked; Search Builder (combinations, warnings, Run Now / Add as keywords / both; also from Run Discovery and Edit and Run Again); permission *Manage the keyword library*.
- **Browser search + Solve CAPTCHA Yourself** (point 4): renderer sessions, Bing / DuckDuckGo / Google, stop rules per directory, pause and per-hour limits, live CAPTCHA pop-up for the starter, Solve on the Dashboard, Give Up / timeout pauses the engine, Use Again Now.
- **Moving between directories with different fields** (point 8): move preview (kept but hidden / missing / Enrich now), Other Details with Add This Field, Same as.
- **Verify + Company page** (point 1): found / checked dates per value, how found, Verify (code first, then AI for that field) with Accept / Keep Old, night verify, short profile + products by the local AI, Product Categories list (MFI starting list).
- **Testing Guide** (point 16): checklists per feature (`app/testguide/*.md`, test-enforced: every feature, every version adds steps), runs per version with Passed / Failed / Skipped, notes, screenshots, report; Quick Health Check (read-only); hidden Test Directory with Empty.

### v1.1 — install on its own container without Docker, Upload a Backup (1 Jan 2027)
- `install.sh`: one command installs NetGate straight on a Proxmox LXC (Ubuntu 24.04), no Docker: Postgres 16, Redis, Python venvs, Playwright Chromium, SearXNG from source, system services grouped by `netgate.target`.
- `netgate` command works both ways (Docker on the PC, services on the LXC); new `netgate update-search`.
- Settings → Backups → **Upload a Backup** (no-Docker only) to move data from the PC: download → upload → `netgate restore`.
- Renderer and SearXNG listen only inside the container.

### v1.2 — the AdminOS look (1 Jan 2027)
- Settings → Themes → AdminOS Look: NetGate as an AdminOS desktop (top bar, window, dock) from the AdminOS server's theme kit (AdminOS 0.15.2); light or dark per person; saved copy when AdminOS is off.
- Inside AdminOS it follows each person's AdminOS theme (web app setting *Share each person's AdminOS look*).

## Next — move to the LXC, then AdminOS (owner, 1 Jan 2027)
1. The owner installs v1.1 on the new container (192.168.33.82), moves the data with a backup, and stops the Docker NetGate on the PC.
2. ~~Open NetGate from AdminOS as a web app~~ (done) · ~~the AdminOS look~~ (v1.2).
3. Next steps agreed on 1 Jan 2027, each only on "build": **B** "Sign in with AdminOS" (one account; NetGate's own admin login stays), **C** NetGate tools inside AdminOS (search NetGate contacts from Tool Studio or an assistant).
Testing v1.0 with the Testing Guide continues; fixes go into v1.2.

## Next update list (agreed 17–18 Oct 2026) — all built by v1.0
**Split (owner, 18 Oct 2026):** v0.8 = points 2, 9, 6, 3 — **built 18 Oct 2026**. **Split again (owner, 20 Oct 2026): v0.9 = 10, 5, 7 + 11, 12, 13, 14; v1.0 = 4, 8, 1** (originally v0.9 = points 5, 7, 4, 8, 1 in that order (5 first: 4, 6 and 7 build on it). With 5, Edit and Run Again will also skip pages read in earlier tries.
1. *(Done in v1.0.)* **Verify + Company page** (see item 1 below: where each value came from, re-check, short profile, products).
2. *(Done in v0.8.)* **Delete a directory only when it is empty.** Delete is switched off while it has contacts (“still has N contacts — move or remove them first”, with a link to the list) **or companies waiting in the Inbox for it** (“N companies are waiting in the Inbox — accept or reject them first”, with a link to the Inbox filtered to that directory). Accepted ones join the directory and must then be moved or removed too. Only an empty directory with an empty Inbox can be deleted (owner changed from B to A, 18 Oct 2026).
3. *(Done in v0.8.)* **Settings → Search Engines** (free parts only): turn each SearXNG engine on / off; whether each is working or blocking (and since when); results per engine on recent searches; Debug shows which engine gave each link. *Paid backup search keys (Brave, Google, Serper) left for later (owner, 18 Oct 2026).*
4. *(Done in v1.0.)* **Browser search** method: the renderer's Chromium opens Bing / DuckDuckGo (Google only if switched on), reads result pages and listing pages, keeps going until the directory's need is met. Stop rule per directory: N new matching companies, max result pages, max time. Pause between searches, max searches per hour; on a CAPTCHA the engine pauses for hours and the Dashboard says so (NetGate never solves CAPTCHAs itself).
   - **Solve CAPTCHA yourself** (added by the owner, 20 Oct 2026): when Browser search meets a CAPTCHA, the request pauses and keeps its place. If the person who started it is using NetGate, a pop-up opens with a live view of the renderer's page (screenshots about twice a second; their clicks and typing are passed to that page). A person solves it — never the AI or a paid solving service. The “passed” cookies are kept and the search continues from where it stopped. Closed or no answer within a few minutes → the engine pauses for hours as above. Night jobs and other people's requests wait: the Dashboard shows “1 search needs you: CAPTCHA on Bing” with **Solve**; if no one solves it, the night job skips that engine. Limits (pause between searches, max per hour) stay — solving lets a manual search finish, it doesn't raise the limits. Only for Browser search: SearXNG searches can't show their CAPTCHA.
*(Done in v0.9.)* 5. **Permanent list of pages read** (link, when, which request, what was found, which company). Enrich reuses what was found and only opens unread pages; discovery skips listing pages read recently unless “read again after N days”; Verify re-reads on purpose; Debug / Company page show the pages. Becomes the base of the Saved Pages part of NetGate.
6. *(Done in v0.8, without skipping pages read — that comes with 5.)* **Edit and Run Again inside the same request** (finished / failed / stopped only): change search text, directory, methods (if allowed), “Go deeper” (more result pages). The request keeps a history of tries (text + found). Pages read in earlier tries are skipped (uses 5). 0 results → hint “Nothing found — try different words or Go deeper”. **Save as Keyword** from a good try. Plain Run Again stays. Own requests with *Control own requests*, others with *Control everyone's*. Nothing found earlier is removed.
*(Done in v0.9.)* 7. **Stronger Enrich searching.** Smarter searches from what is known (the keyword / request that found it, its products, its website address in quotes, the directory's B2B sites with `site:`); **own Enrich search words** per directory (Directory Settings → Enrich) and a box for words for one contact on **Enrich Now**; choose the Enrich steps per directory; depth settings (results read per search, max searches per contact); stop early when all fields are filled; skip pages already read (uses 5); Debug shows each Enrich search and which result filled which field.
8. *(Done in v1.0.)* **Moving between directories with different fields.** Preview when moving (“kept but hidden: …”, “missing in the new directory: …” + tick “Enrich the missing fields now”); **Other Details** section on the big card for details kept from other directories, with “Add this field to this directory”; **Same as…** in Directory Settings → Fields to link differently named fields (e.g. Materials = Products) so they share the data.
9. *(Done in v0.8.)* **Contact cards fill the row.** Card width becomes a minimum with **Fill the row** (on by default): cards never narrower than the set width, stretching evenly to fill the full width like the directory cards; unticked = exact width as in v0.7. “At most N per row” keeps working (the N cards share the width).
- **Added (owner said yes, 20 Oct 2026). Split (owner, 20 Oct 2026): v0.9 = 10, 5, 7 + 11, 12, 13, 14 — built 20 Oct 2026; v1.0 = 4 (Browser search with Solve CAPTCHA Yourself), 8, 1, 15 (Dashboard layout) — next.**
  *(Done in v0.9.)* 10. **Stuck requests clean-up** — when NetGate starts, requests that were running are marked “Interrupted (NetGate restarted)” with Run Again / Delete; a request with no progress for 30 minutes is marked the same; admins get **Force Stop** on a request stuck in Pausing / Stopping. (Seen with request #3, left running by `netgate update`; fixed by hand with an SQL `UPDATE jobs SET status='stopped' …`.)
  *(Done in v0.9.)* 11. **Enrich Now ▾ with a choice of steps** on the big card and next to Enrich Selected: tick eBay store lookup, Find own website, Company website, Social links, Web search (later Browser search); steps that can't work are greyed with the reason; Only missing fields / Check all again; last choice remembered per person; people without *See search methods* get the plain button.
  *(Done in v0.9.)* 12. **Permissions for every action, incl. a “cards only” level** (owner, 20 Oct 2026): it must be possible to give someone access that only shows the contact cards, with nothing to do with searching. Every button and page is tied to a permission and hidden without it: Run Discovery, Find New, keywords, Enrich (card button, Enrich Selected, Enrich All Incomplete), Add Contact, Export, the AI-jobs indicator, Requests page, Inbox, Dashboard (a cards-only person starts on Directories / All Contacts). New permission keys where one is missing (e.g. *See requests and AI jobs*, *See the Inbox*, *See the Dashboard*); a ready-made role **Cards Only** (view cards, nothing else; export off); the Roles grid shows every key. Existing users keep exactly their access (upgrade gives the new keys to roles that could already see these things).
  *(Done in v0.9.)* 13. **Look: colours and fonts like BrandPartners** (owner, 20 Oct 2026; copied from BrandPartners' Settings → Appearance → Colours and fonts, `brandpartner/src/lib/themes.ts`): ready-made **colour presets** like BrandPartners' A Navy and amber · B Graphite and racing red · C Deep teal and copper · D Charcoal and blue (plus NetGate Blue and Dark), shown as swatches; after picking one, each colour can still be changed by hand (sidebar, top bar, accent, page background, cards); **two fonts** — headings and body text — from a bundled list (BrandPartners' set: Archivo, Public Sans, IBM Plex Sans, Inter, Poppins, Montserrat, Roboto, Lato, Open Sans, Playfair Display, Source Serif 4, + Instrument Sans) and **upload your own font file** (stored on the server, works without internet); text size; live preview; readable-text check. Admins set the look for everyone (Settings → Themes); in **Settings → Display** each person can choose their own preset and fonts, or “Use the look for everyone”; admins can switch personal looks off.
  *(Done in v0.9.)* 14. **Pop-ups close when you click outside them** (owner, 20 Oct 2026): every pop-up menu and window — Reject…, Jump To…, the AI-jobs list, + Add Filter, Short Card Shows / + Tag menus, bulk menus, Run Discovery, Move — closes on a click outside it or the **Esc** key, and only one menu is open at a time. A window with typed text (e.g. Run Discovery) closes the same way; its text is kept if it is opened again on the same page.
- **Added to v1.0 (owner, 20 Oct 2026):**
  *(Done in v1.0.)* 15. **Dashboard layout:** the number tiles at the top (Inbox Waiting, Contacts, Decisions This Week, Searches, Last Night) share the full width equally instead of sitting on the left (CSS `auto-fill` → `auto-fit`, so empty columns don't take space; on a phone they still wrap). **Needs Attention** and **Running Jobs** get the same width side by side; **Quick Actions** (with System below it) stays as it is.
- **Agreed for v1.1, then moved into v1.0 by the owner (20 Oct 2026) — done in v1.0:**
  16. **Testing Guide** (Developer Tools; Admins + new permission *Testing Guide*, Developer role by default): one checklist per feature with steps “do this → you should see this”, Passed / Failed + note + screenshot per step; test runs saved (who, version, results); test only what is new in a version, or everything; **Quick Health Check** (opens every page and checks AI server, browser, search engine, database — read-only); a hidden **Test Directory** to practise in, emptied with one button. Every new version adds its checklist (like the Handbook pages, test enforced).
  17. **Keyword Library + Search Builder.** Library page: **categories** (Products, Materials, Buyer types, Countries / cities, Extra words …) with keywords; add / edit / paste many / move / merge duplicates / switch off / delete; CSV import and export; per keyword: times used, companies found, accepted, last used; reject-list keywords shown as blocked; existing directory keywords copied in at the upgrade. **Search Builder** in Run Discovery, Directory Keywords and Edit and Run Again: pick keywords from categories → all combinations shown with a count and warnings (reject list, searched recently) → Run Now / Add to the Directory's Keywords (night) / both; directory keywords stay linked so results count in the library. Permission *Manage Keyword Library* (Admin, Manager); everyone who may search can pick.
      - **Languages (owner chose: pick languages, NetGate translates):** keywords are written once in English; a search, directory or keyword set can tick **languages** (German, Italian, French, Spanish, Dutch, Polish …). NetGate translates each keyword with the **local AI** (no outside service) the first time it is needed, **saves the translation in the library** (marked *AI-translated*), and searches with it. Saved translations are reused, can be checked and corrected by a person (*checked*), and their results are counted per language. Optional default: a directory's languages, and eBay marketplaces use their country's language.
- Not chosen: “Items, not companies” directories (owner uses a supplier directory with a Materials field instead).

## Next — agreed plan (build each only when the owner says “build”)
Agreed order (16 Oct 2026):
1. *(Done in v1.0, without Saved Pages.)* **Where each value came from + Verify.** Every value stores page link, saved-page id (Saved Pages, later), method (auto scan, manual capture, eBay API, by hand, CSV), found date, last checked. **Verify** button on the full card (re-checks those pages, shows same / changed with Accept / Keep old, page gone) + a night setting “re-check contacts not verified for N months”. **Short company profile** (type, product categories, main products, materials, markets, certifications) and a **Company page** (all fields with sources and verify dates, products, saved pages, history, notes, directories). **Products** as their own records (name, category, image link, source page, price / MOQ). One shared **MFI product category list** (draft it when the owner asks).
2. **Saved Pages & Scans inside NetGate** (owner, 18 Oct 2026: *not* a separate app — one app, one login, one database, one `netgate update`). Heavy scans run in their own worker container in the same Docker stack so the web pages stay fast; saved pages are stored in a folder set in `.env` (like backups). Saves pages (manual and auto whole-site scans) and manages them: Sites (value score), Pages, Versions, Finds, Scans, Captures, Recipes; pages Sites/Library, one site, New scan, Scans, Captures, Search, Recipes, Storage (in NetGate's own menu and Settings). Page-keeping rules with defaults, editable in Settings + per-site override. Screenshots off unless turned on per site / scan. A “Saved pages” search method, scan jobs as normal requests, saved pages shown on the Company page; the crawler, renderer and pages-read list are shared.
3. **Chrome extension** — connects to NetGate (key from Settings → Connections): Save page, auto-capture switch; settings: key, auto-capture sites, never-capture list, help with scans. Helps the server, doesn't replace it.
4. **Sources list + products + image cache** (needs Saved Pages). Every website used, with a type (e-commerce portal, marketplace, B2B directory, company website, forum, trade show, news, social), value, last used, login needed (→ Vaultwarden folder), blocks robots, contact, notes. Product images: only links in the database; fetched when a Company page is viewed, shrunk, deleted after X days unviewed (X in Settings), “Keep images” per company, optional night pre-fetch for accepted companies. When a site blocks image downloads: direct with the page as referrer → open the page in Chromium and catch the images → screenshot of the product area → Chrome extension while the person views the page. Internal use only.
5. **User Wallet** (one login for all factory apps) with **Authentik**; each app has a setting *Login method: Site login / Authentik / Both* (no code change to switch), admin accounts always stay in the app, plus an emergency command back to site login. The Wallet gives app access and role (Authentik groups); each app keeps its own permission grid. **Vaultwarden** for passwords of outside websites (owner will use it). Separate from NetGate, set up any time.

## Other ideas (not scheduled)
- **Etsy search** (Etsy Open API v3: listings → shops; keys already in Connections).
- **Amazon sellers** through search-engine results (limited).
- **Custom recipes**: per-site reading rules added as code (`app/methods.py` + a recipe module), chosen per directory.
- **Pictures** on cards: auto-grab a small logo / photo, change or re-grab it.
- **Watch lists** / alerts when a contact changes (new website, new products).
- Container logs inside the app (needs a safe way to read Docker logs).
- Etsy / Amazon “Sells on” detection for contacts found by web search.
- Learning: show “also fits <other directory>” suggestions; use embeddings by default when a model is installed.

## Later
- **Fine-tuning** a model on the exported decisions, on a GPU PC (RTX 4090 class); then use it as the Discover model.
- Bigger models on the GPU PC (Settings → AI servers → add server).
- Optional VPS hosting.
