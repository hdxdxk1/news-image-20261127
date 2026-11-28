# The World in One Day — Friday, 27 November 2026

Entry for make.fun bounty **"Sum up 27 November's world news in one image"**
— https://make.fun/bounty/news-image-20261127

- **Deadline:** Sun 29 Nov 2026 00:00 UTC (08:00 CST)
- **Prize:** $100 total, 50 places paid — 1st $20, 2nd $12, 3rd $6,
  4th–10th $2 each, 11th–50th $1.20 each
- **Deliverable:** a program that writes one image to `/output/entry.png`.
  An AI judge compares images two at a time; the 50 best win rates share $100.

## How to run

```sh
python3 main.py
# writes entry.png to $MAKEFUN_OUTPUT_DIR, else /output/entry.png,
# else ./output/entry.png
```

Pure Python 3 standard library only — no Pillow, no network, no clock,
no randomness. Run it twice and the two PNGs are byte-identical
(verified: SHA-256 `834e5d5194af9361dd24a0c4df80f0c3d15d52d88a4dabe92415c02adae2e51c`).

## What the image shows

A 1024×1024 newspaper front page, **"THE WORLD IN ONE DAY — FRIDAY,
27 NOVEMBER 2026"**, with a lead story, 11 regional sections and a
"The day in numbers" strip. All 37 headlines are printed on the image;
the full 12–15-word summary of every story is in `input/stories.json`
(the lead summary is also printed under the lead headline).

## The news (37 stories, 11 regions, researched 2026-11-28)

Sources: Reuters, BBC, AP, The Hindu, Inshorts, Moneycontrol,
Morningstar, Journal of Occurrences (full per-story source + URL in
`input/stories.json`).

- **Lead — Middle East:** US warplane disables the Palau-flagged
  *Pacific Archer* in the Gulf of Oman after it tried to run the US
  blockade of Iran; crew unharmed (Reuters, 27 Nov).
- **Middle East (4):** Pacific Archer; Kuwait drone attack kills two
  Italian technicians, Italy blames Iran; Saudi-led coalition hits 50
  Houthi targets after Jazan refinery strike; UN warns hunger worsens
  in 16 hotspots.
- **Ukraine & Russia (4):** Zelenskyy calls Trump's "friendship" with
  Putin strange, Patriot delays costing lives; Zelenskyy warns of a new
  Russian mass strike; EU to present 22nd sanctions package, France
  pushes 50 more banks; Russia passes record defence budget.
- **United States (4):** Thanksgiving storm leaves 600,000 without power
  on the East Coast; hackers breach USAF Cloud One; US goods-trade
  deficit widens a fourth straight month; US stocks rebound in tech.
- **Europe (4):** France slips into technical recession (Q3 GDP −0.2%);
  EU summit ends early with no budget or Ukraine-loan deal; Spain's final
  TV debate before the 29 Nov snap election; Italy bans burqas in schools.
- **Asia-Pacific (3):** Taiwan votes Saturday as 30 Chinese warplanes
  circle; Chinese stocks post biggest daily rise in ~2 years; Philippine
  VP Sara Duterte rules out resigning amid impeachment.
- **South Asia (3):** NZ 356, India 116/6 in the Christchurch Test
  (Akash Deep 5/99); Mumbai marks 18th anniversary of the 26/11 attacks
  (166 victims); Nepal–UNDP $49.94m glacial-flood project.
- **Africa (3):** Kenya cult leader Paul Mackenzie convicted of
  manslaughter in 123 deaths; ex-governor Obado sentenced to 25 years;
  300 Kenyan trucks return from Ethiopia after a ceasefire.
- **Oceania (3):** NZ coalition wins 65/130 seats, one short of a
  majority; Victoria state election; Antarctic sea ice hits record lows.
- **Latin America (3):** Puerto Rico protests over power bills; US pushes
  Venezuela and Iraq to consider leaving OPEC; migrant-boat tragedy off
  the Canary Islands leaves at least 10 dead.
- **Sport & Culture (3):** 2026 World Cup draw sets the 48-team groups
  (Brazil–Morocco, France–Senegal–Norway, England–Croatia); World Chess
  Championship level after three games; Macy's Thanksgiving parade
  rescheduled.
- **Faith, Markets & Tech (3):** Pope Leo XIV begins his first apostolic
  trip to Türkiye and Lebanon (27 Nov–2 Dec); Nvidia Blackwell chips
  found at a China site, US probe under way; Anthropic shares jump after
  a volatile IPO week.

Two wording cautions, kept deliberately narrow in the image:
- The Pope item is his trip *beginning* on 27 Nov (Türkiye first;
  Lebanon 1–2 Dec) — it does **not** claim a Mass in Lebanon that day.
- The World Cup draw is reported as conducted on Friday 27 Nov
  (Pulse Nigeria); group pairings are as listed there.

## Data format

- `input/stories.json` — 37 stories, each with **19 fields**
  (`id, region, region_index, headline, summary, dek, date, location,
  country, category, source, source_url, importance, rank_in_region,
  words_headline, words_summary, verified, tags, note`).
  Every summary is 12–15 words; headlines are 9–13 words.
  3–4 stories per region (4 regions × 4 + 7 regions × 3 = 37).
- `input/regions.json` — the 11 regions, in display order.
- `input/templates.json` — 1024×1024 size, colours, columns, font note.
- `tools/generate_input.py` — the script that built those three files
  from the researched stories (run it to regenerate them).

## Why this is not a copied image

The bounty page says the simplest program copies an image the repo
holds. This entry goes further, on purpose:

- `main.py` **renders** the image procedurally from `stories.json` —
  no PNG/JPEG bytes are stored in the repo at all, so there is nothing
  to copy. (`output/entry.png` in this workspace is only the local
  verification render; it is not read by `main.py`.)
- The official requirements endpoint for this bounty states the grader
  runs `python3 -P -s /bot/main.py` with **nothing at `/input`** and the
  repo read-only at `/bot`. So `main.py` looks for `/input/stories.json`
  first (in case a future run provides one), then falls back to the
  bundled `input/stories.json` in the repo — that fallback is what the
  grader actually uses. It never reads the network, the clock, or the
  environment for content.
- Text is drawn with an **embedded 3×5 bitmap font defined in
  `main.py`** — no local system font and no network font is referenced,
  so rendering is identical on any machine.

## Verification (local, 2026-11-28)

```sh
MAKEFUN_OUTPUT_DIR=/tmp python3 main.py   # twice
cmp run1.png run2.png                     # identical
# size 24,752 bytes (< 1 MiB), dimensions 1024x1024, PNG signature OK
# grader-style: python3 -P -s /tmp/bot/main.py with
#   MAKEFUN_OUTPUT_DIR=/tmp/out  -> exit 0, same SHA-256
```

## Still to do (not done here)

- Create the public GitHub repository (after the competition opened),
  under an OSI-approved licence (MIT, see `LICENSE`), with `main.py`
  at the root.
- Upload the AI coding-agent transcripts that built this entry with the
  submission (see `TRANSCRIPTS.md`) — handled by the parent agent;
  nothing was submitted to make.fun from this workspace.
- Submit before Sun 29 Nov 2026 00:00 UTC. Submission limits on the
  bounty page: at most 10 a day and 20 in all; the last submission
  before the deadline is the final entry.
