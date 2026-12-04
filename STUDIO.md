# Daily video playbook (for the scheduled run)

Goal: every day, make **one** new Reel for The Eye Centre (independent opticians, 56 High Street, Leicester,
est. 1974, theeyecentre.com) and post it to **Instagram and the Facebook Page**. Then tell the owner (Abbas) what went out.
Schedule (Abbas, 2026-11-25): the main reel posts every **evening ~18:47 UK** (evening reels reached ~2x the lunchtime
ones). Until **2026-12-01 inclusive** (end of the Black Friday sale) a second scheduled run also posts a reel at
**~12:47 UK**; from 2026-12-02 it is one reel a day again (evening). Each run makes exactly one reel. When there are two
runs in a day, the second must differ from the first in hook type, products and style (check today's history entries).

**Education reel (Abbas, 2026-12-04):** in addition, a second scheduled run posts **one patient-education reel a day at
~12:47 UK** (optometry / eye-care tips, myths, quizzes). It follows section 7 below and never replaces the evening reel.
In history.json every entry has `"kind": "product"` (the evening reel) or `"kind": "education"` (older entries without
`kind` are product reels).

**Every video is brand new.** Never re-post or re-upload an existing video (the Black Friday reels "Stop Scrolling",
"Designer frames never go on sale" and the original Black Friday reel are running as paid Meta ads; the slot machine
video is retired). Abbas wants funny intros, viral/trending formats, animation and hooks that stop the scroll.

## 0. Setup (fresh session)
1. Attach this repo with push access (`add_repo yaseen177/eye-centre-reels`, access "push"), clone it with depth 1.
2. Check tools: `python3 -c "import PIL, numpy, cairosvg"` (if cairosvg is missing: `pip install --break-system-packages cairosvg`) and `ffmpeg -version`.
   Voice: `python3 -I studio/voice.py --setup` (installs kokoro-onnx and downloads the ~350 MB voice model from GitHub
   into studio/assets/voice/, which is git-ignored). See section 3c.
3. Read `history.json` — never reuse a product handle or the same hook wording used in the last 14 days; rotate the style
   (gold → punch → cream → gold …) and the format (offer / versus / feature / list / brand spotlight / new in / price-point).

## 1. Facts to check in Shopify every day (Shopify connector, graphql_query)
- **Live offers.** `discountNodes(query: "status:active")`. Only mention an offer that is ACTIVE now and still active at
  posting time. Black Friday 2026 = automatic discount "Black Friday 30% off frames" (frames in the "black-friday-sale"
  collection; excludes Ray-Ban Meta; ends 2026-12-01T23:59:59Z). EYE20 = code, 20% off frames online. If no offer is
  live, make a non-offer video (features, brands, new in, versus, eye tests). Never invent an offer or a deadline.
  During the Black Friday sale: no specific dates on screen ("ends soon" / "last day" only when true).
- **Products.** Pick 1–4 that are `status:ACTIVE`, available, with a featured image. Vary brands. Read the price from
  `priceRangeV2.minVariantPrice` today. Sale price = price × (1 − discount), rounded to the penny, only for products
  the discount actually covers. Show "From" thinking: if variants differ in price, use the lowest and don't show a "was" price.
- The live theme id: `themes(first: 1, roles: [MAIN]) { nodes { id } }`.

## 2. Product photos
1. `theme_screenshot` of `/products/<handle>` on the live theme, viewport `desktop`. The tool output names the saved
   file ("Image: source: /tmp/...webp").
2. `python3 -I studio/cut.py <that file> studio/assets/cutouts/<handle>.png`
3. Look at the cut-out (Read the PNG). Reject it and pick another product if the frame is cropped, has page UI in it,
   or the background is not clean. Reuse cut-outs already in `studio/assets/cutouts/` when the handle matches.

## 2b. Real shop photos (Abbas asked for these — "to give people the feel that we are real")
- Cleaned photos of the shop are in `studio/assets/store/` (storefront, shop-floor, brand-wall, rayban-wall);
  `studio/assets/store/photos.json` says what each shows and how to frame it. Use **only** these files — never the
  originals (they contain a model poster, ad cards with people, passers-by, a Mulberry card and % stickers).
- Use them in **roughly every second or third reel** (not every one), as 1–2 `shop` scenes (see `studio/store.py`,
  example `studio/examples/shop-photos.json`): `pan` = full-screen slow pan/zoom over an interior shot, `print` = the
  storefront as a photo print dropping in. Don't use the same photo two reels running (check `shop_photos` in history).
- Good spots: right after the hook ("THIS IS US", "COME SAY HI", "WALLS OF DESIGNER FRAMES", "RAY-BAN CORNER"),
  or just before the end card with the storefront print captioned "56 High Street, Leicester".
- The interior photos show in-store **SALE** signs. Use the normal framing only while a Shopify offer is live; when no
  offer is live use the storefront, or the `no_offer_safe` framing in photos.json (checked: no SALE sign in shot).
- Words on shop scenes follow the same rules: nothing unverified (no opening hours, stock claims, "biggest", etc.).
  Brands may be named only if they are in the online brand list below.
- Prefer the gold or punch style for `pan` (white text on a darkened photo); `print` works in every style.

## 3. Build the video
1. Write `studio/specs/<date>-<slug>.json` (format documented at the top of `studio/engine.py` and `studio/viral.py`;
   see `studio/examples/`, especially `funny-chat.json`; example prices are NOT current — always re-read prices). 9–12 seconds total (max 13), 4–5 scenes, always ending with an `end`
   scene. Logo is automatic on every scene.
2. **The first scene is the hook and should be funny or viral-style** — it must make people stop in the first second.
   ~85% of viewers were swiping away in the first 3 s (avg watch ~2.5 s, Nov 2026), so: something must move on
   screen from frame 1, a product photo, a price or the offer must be visible within ~1.5 s (e.g. POV over a product,
   a chat whose 2nd bubble names the brand/price, a glitch hook of max 1.5 s that cuts to a product), and keep the
   hook scene ≤ 2 s. Also write the hook as the first line of the caption.
   Use one of the viral scene types as the opener (write NEW wording every day, these are only examples):
   - `chat` (fake text conversation — funniest, best performer). Contacts are generic: Mum, Dad, Bestie, Boss, My Bank,
     My Wallet, The Group Chat, Me in 2019. e.g. Me: "Mum I need new glasses" / Mum: "We have glasses at home" /
     Me: "They're Gucci" / Mum: "Send me the link". Or My Bank: "Please stop buying designer things" / Me: "They're
     30% off" / My Bank: "…carry on".
   - `pov` caption over a product: "POV: you finally found frames that actually suit your face",
     "POV: your optometrist says you need glasses and you're secretly happy", "POV: your new Tom Fords just arrived".
   - `glitch`: "WAIT." / "DON'T BUY" / "GLASSES YET"; "ERROR:" / "TOO MANY" / "NICE FRAMES".
   - `search`: someone typing "designer glasses leicester" or "where to buy gucci glasses" → The Eye Centre appears.
   - `rate` ("Rating frames 1–10", "Rating Leicester's best frames", stamp "11/10") or `guess` ("Guess the price",
     reveal with confetti) as the opener or the middle.
   - Classic `hook` lines still work: "STOP SCROLLING", "Which would you pick?".
   Then 2–4 scenes showing real products/features, then `end`.
   **Always a different hook (Abbas: "keep using different hooks — that's what works on Instagram").** Never use the
   same opener scene type as either of the last 2 reels, and never reuse a hook line, joke or chat contact+punchline
   from history.json. Cycle through all the formats, including the trend formats below, not just chat/pov.
   More hook ideas (approved by Abbas, 2026-11-25 — still write fresh wording, these are starting points):
   - chat: My Bank "You said you were only looking" / Me "They're 30% off" / My Bank "…go on then";
     Mum "Why are there 3 pairs of glasses in your basket?" / Me "Work, weekends, and being mysterious";
     Me in 2019 "These frames will last forever" / Me now "Bestie, it's time".
   - pov: "you try one pair on 'just to see' and leave with three"; "someone compliments your frames and you act like
     it was easy to choose"; "your glasses are older than your phone contract".
   - glitch: "WAIT." / "HOW OLD" / "ARE YOUR GLASSES?"; "ERROR:" / "TOO MUCH" / "DRIP DETECTED".
   - search: "glasses that make me look like I have my life together"; "how to look expensive in Leicester".
   - trend formats (build with `hook`/`list`/`rate`/`guess`): "Green flags in glasses" (e.g. "tries up to 2 frames at
     home for 10 days first"); "Tell me you're from Leicester without telling me" (… "you know where 56 High Street
     is"); "Rating frames by main character energy" (11/10 stamp); "Guess the price — wrong answers only".
   **Game-mission theme (`mission` / `loot` / `complete`, studio/game.py, example studio/examples/game-mission.json):
   use it ONCE only** — in the next reel after 2026-11-25 if history.json has no reel with `"format": "game"`, then
   never again unless Abbas asks. It is our own game look: never name or imitate a real game (no GTA, its logo, font,
   characters, "mission passed"/"respect" wording, wanted stars, health bars), not in the video and not in the caption.
   Log it in history with `"format": "game"`.
   Humour rules: punch up at situations (wallets, choosing frames, squinting at menus), never at customers, people's
   looks, age, eyesight problems or any condition. No real people or celebrities, no film/TV characters or quotes,
   no copyrighted music or trending sounds (the engine makes its own soundtrack), no swearing, no competitor names.
   Scores like "10/10" are our playful opinion of a frame, never presented as customer reviews.
3. Contact sheet first: `python3 -I studio/engine.py <spec> /tmp/sheet.png --frames` → Read it → fix any text that
   overlaps, runs off screen or is too small. Then render:
   `python3 -I studio/engine.py <spec> videos/<date>-<slug>.mp4`

## 3b. Music — change it every reel (Abbas, 2026-12-04: "it always sounds the same")
The engine writes its own original music (studio/music.py; no samples, no copyrighted songs). Every spec must set
`"music": {"preset": "<name>", "seed": <MMDD of today, +50 for the education reel>}` — the seed changes the key, chords
and melody. Presets: house, disco, garage, funk, synthwave, trap, pop, lofi, piano, jingle (descriptions at the top of
studio/music.py). Rules:
- Never use the same preset as any of the last 3 reels in history.json (both kinds). Cycle through all of them.
- Match the mood: energetic product reels → house / disco / garage / funk / synthwave / trap / pop;
  education reels → lofi / piano / pop / garage (calm, easy to listen to while reading).
- `jingle` (sleigh bells) only from 1 to 26 December. `classic` / `soft` are the old soundtrack: don't use them.
- The render prints `music=… seed=… key=…`: log it in history as `"music": {"preset": …, "seed": …, "key": …}`.

## 3c. Voiceover — every reel from 2026-12-05 (Abbas, 2026-12-04: "add voiceovers", "something that sounds natural")
The engine adds a natural British voiceover (studio/voice.py: Kokoro, Apache-2.0 model, runs offline, no account).
- Spec: `"voice": {"name": "<voice>", "speed": 1.1}` and a `"say"` line on most scenes (the hook, the products, the end).
- **Rotate the voices (Abbas, 2026-12-04: "use all of them on different videos, I like all voices"):** the four approved
  voices are `bf_emma`, `bf_isabella` (British female), `bm_george`, `bm_lewis` (British male). Each reel uses the
  approved voice that was used longest ago in history.json (both kinds; one never used comes first), so it is never the
  same voice as the previous reel. Don't use the other Kokoro voices unless Abbas asks.
- Write lines as they are spoken, short and natural (about 2.5 words per second of scene): "the eye centre dot com",
  "fifty-six High Street", "Klarna or Clearpay". The voice says the hook out loud in the first 1.5 s.
  It must not read every on-screen word: it adds the punchline or the reaction. Prices: say them only if they are
  also on screen ("two hundred and ninety pounds").
- Same rules as the on-screen words: approved wording only (section 4), nothing unverified, no health claims, never
  "free" home trial, no offers that are not live. Chat-scene voice: read the funny line, not the contact name.
- Check timing before rendering: `python3 -I studio/voice.py <spec>` prints each line's start-end. The engine speeds a
  long line up to 1.3x and prints `WARNING: line too long` if it still overruns: shorten that line and render again.
- Music is ducked automatically under the voice (about 8 dB below it).
- Log it in history as `"voice": {"name": …, "lines": [ … ]}`. Caption stays as before.
- If the voice setup fails (download or install error), render without "say" lines, post as normal and tell Abbas the
  voiceover failed and why.

## 4. Website features you may use (approved wording)
| Feature | Say | Never say |
|---|---|---|
| Home trial | "Try up to 2 frames at home for 10 days" | "free" home trial, or its price |
| Virtual try-on | "Try frames on virtually before you order" | |
| Frame finder chat | "Not sure? Ask our frame finder on the website" | |
| Lenses | "Prescription lenses by Essilor" | "glazed in-house" |
| Varifocals | "Order varifocals online with two photos" | |
| Checks | "Every prescription checked by our optometrist" | |
| Pay later | "Pay later with Klarna or Clearpay" | |
| Delivery | "UK delivery" | delivery times you haven't checked |
| Eye tests | "Book an eye test in Leicester — book.theeyecentre.com", "NHS eye tests if you're eligible" | any eye-health condition or medical claim |
| Practice | "Independent opticians since 1974", "56 High Street, Leicester" | |
Brands online: Gucci, Saint Laurent, Tom Ford, Ray-Ban (vendor stored as "RayBan"), Oakley, Burberry,
Polo Ralph Lauren, Armani Exchange, Ray-Ban Meta. **Prada and Mulberry are not sold online** — never in online content.
Never: OCT scans, made-up reviews or numbers, re-posting old videos, competitor names, countdown "timers", gambling imagery (slot machines,
jackpots, spinning reels), anything about patients.

## 5. Publish
1. Commit the video + spec, push to `main`. The public link is
   `https://yaseen177.github.io/eye-centre-reels/videos/<file>.mp4` — wait ~90 s for GitHub Pages, then WebFetch the
   site root to confirm it is up.
2. Caption: hook line, 1–2 short sentences, "Shop at theeyecentre.com" (or "Book at book.theeyecentre.com"),
   any small print the offer needs (e.g. "Frames only. Excludes Ray-Ban Meta."), then **at most 5 hashtags**
   (Instagram's hard limit), e.g. #designerglasses #eyewear #leicester #opticians + one topical.
3. Windsor.ai `execute_action`:
   - Instagram: connector `instagram`, account `17841407499244499`, action `create_video_post`,
     params `{video_url, caption, share_to_feed: true, thumb_offset: <ms of the best frame>}`
   - Facebook: connector `facebook_organic`, account `1330737563467275`, action `create_reel`,
     params `{video_url, description: caption}`
   If Meta can't fetch the video yet, wait 2 minutes and retry once.
4. Append to `history.json`: date, `kind`, file, style, format, hook, product handles, offer, `shop_photos` (list of
   store photo files used, or []), `music` (preset, seed, key), `voice` (name, lines), IG/FB result (education: also `topic`). Commit + push.
5. Message Abbas: what was posted, the hook, the products, and the links (or the exact error).

## 7. Daily education reel (lunchtime run, ~12:47 UK)
Goal: one short, genuinely useful eye-care reel a day that builds trust ("your local optometrist explains"), then
"Book an eye test in Leicester — book.theeyecentre.com". Not a product ad: no prices, no offers (unless a product is
truly relevant and its page confirms the fact), no frames needed.
0. **One a day.** If history.json already has a `"kind": "education"` entry dated today (UK date), don't make
   another: stop without posting and without messaging Abbas.
1. **Topic.** Pick a topic marked **ready** in `studio/edu_topics.md` that has not been used in the last 21 days
   (history `topic`). Use only the facts written there (you may shorten them, never change their meaning or add facts).
   If every ready topic was used in the last 21 days, reuse the oldest with a different format and new wording.
   Never use a topic marked "needs Abbas OK". If you think of a good new topic, check it on nhs.uk / gov.uk /
   lookafteryoureyes.org / moorfields.nhs.uk, add it to edu_topics.md as "needs Abbas OK" and mention it to Abbas —
   don't use it until he approves.
1b. **Voiceover** (section 3c) here too: next voice in the rotation, `"speed": 1.0`, calm and clear; say the fact in plain words and the
   source ("according to the NHS"); never more than the facts written in edu_topics.md.
1c. **Animated "how it works" explainers (Abbas, 2026-12-04: "I really like animated videos like processes, e.g. did you
   know how photochromic lenses work? That stuff goes viral").** Make roughly every second education reel an animated
   explainer: open with "DID YOU KNOW?" and something moving from frame 1, then show the process step by step,
   drawn in code (no photos), with the voice explaining. Existing animation: `lens` scenes in studio/explain.py
   (photochromic: hook / molecules / indoors / car; example studio/specs/2026-12-04-edu-photochromic.json). For a new
   process (e.g. how varifocals work, anti-reflection coating, polarised lenses vs glare, how an eye test works, how
   lenses are made thinner), add new modes/scenes to explain.py, check the facts first (section 7.1; a lens or product
   topic may also use ABDO or the lens maker), add the topic to edu_topics.md as "needs Abbas OK" and message him the draft
   — don't post a new topic until he approves. Animations faster than real life get a "sped up" tag. Never claim a lens
   protects, treats or prevents anything.
2. **Style** `"clinic"` (white/mint + brand teal, so viewers recognise the series). 10–15 s, 3–5 scenes, ending with `end`.
3. **Hook** (first 1.5 s must stop the scroll, same rules as section 3): open with an education scene that is itself a
   hook — `mythfact` ("MYTH OR FACT?" claim card, verdict stamp ~1.2 s), `quiz` (question + answer options) — or a viral
   opener with education wording (`chat`: Mum "Is it true reading in the dark ruins your eyes?"; `pov`: "POV: your
   optometrist hears you've been sleeping in your contact lenses"; `search`: "do screens damage your eyes?"; `glitch`:
   "WAIT." / "DON'T RINSE" / "YOUR LENSES IN TAP WATER"). Rotate openers; never the same opener as the previous
   education reel. Humour must punch at habits and myths, never at people, their eyes, eyesight or any condition.
   No humour at all on urgent-symptom topics.
4. **Scenes** (studio/edu.py; example `studio/examples/edu-myth.json` and `studio/examples/edu-quiz.json`):
   `mythfact`, `quiz`, `steps` (up to 3 numbered rows), `decode` (prescription / frame-size boxes), plus `feature` /
   `list` / `hook`. Put `"source": "NHS"` / `"College of Optometrists"` / `"GOV.UK"` / `"Moorfields Eye Hospital"`
   on every scene that states a fact. Feature icons: eye, sun, screen, car, drop, calendar, check, lens, home, tryon.
5. **End card:** headline (e.g. "SAVE THIS FOR LATER", "SEND THIS TO YOUR MUM"), sub "Book an eye test in Leicester",
   cta "book.theeyecentre.com", small ["General advice. Ask your optometrist about your own eyes."].
6. **Caption:** hook line; the fact in 1–2 plain sentences; "Source: <name>"; "Book an eye test in Leicester:
   book.theeyecentre.com"; at most 5 hashtags (e.g. #eyehealth #optometrist #eyetest #leicester #opticians).
7. **Never:** diagnose or tell anyone what their symptoms mean; promise results; claim a product or lens protects,
   treats or prevents anything; blue-light claims; mention OCT or any scan/machine; patients, case stories or
   testimonials; prices of eye tests; anything not in edu_topics.md. Say "NHS eye tests if you're eligible" (or the
   NHS eligibility facts as written) — not "free eye tests" in general.
8. Contact sheet → check every word is readable, nothing overlaps the stamp/logo, the source line is visible →
   render `videos/<date>-edu-<topic>.mp4` → publish exactly as section 5 → history entry with `"kind": "education"`,
   `"topic"`, `"music"`, opener and wording → message Abbas: topic, hook, links (or the exact error).

## Hard rules
- Organic posts only. Never create or change ads, budgets, discounts, products or the theme.
- If anything in sections 1–4 can't be verified, leave it out rather than guess.
- Health facts only in education reels, only from studio/edu_topics.md (section 7). Product reels make no health claims.
- If the run can't produce a good video, post nothing and tell Abbas why.
- Delete videos older than 60 days from `videos/` (they are already posted) to keep the repo small.
