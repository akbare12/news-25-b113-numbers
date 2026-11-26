[![The World in One Day](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![Rank](https://make.fun/badge/news-image-20261125/akbare12/news-25-b113-numbers/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![Reward](https://make.fun/badge/news-image-20261125/akbare12/news-25-b113-numbers/reward.svg)](https://make.fun/bounty/news-image-20261125)

# The World in One Day — Wednesday 25 November 2026

One-page newspaper image summing up the world's news of Wednesday
25 November 2026: **50 stories across 10 regions** — 3 heroes, 10 cards,
37 more in ALSO TODAY — plus a world map with 13 numbered pins, a UTC
timeline of the day, and a region bar.

## The NUMBERS angle

The day told through its biggest figures: a **numbers strip** across the
top (`-6.16%` Kospi, `20%` China tariff, `76` hostages freed, `31` killed
in Cairo, `9,500 lbs` Iowa blast, `$740m` Solomons pact) and a **big
number badge on every hero and every card**, each badge measured to sit
fully inside its panel.

## The three heroes

1. **Trump hits 14 partners with new tariffs** — China 20%, EU 15%,
   Vietnam 20% (USTR, after an 8-month probe).
2. **Kospi crashes 6.2% as AI fever breaks** — Samsung -9.9%,
   SK Hynix -11.1%; foreigners sell ₩1.95tn.
3. **First foreign astronaut reaches Tiangong** — Pakistan's Zeeshan Ali,
   40, docks aboard Shenzhou-24.

Every hero carries a one-line WHY IT MATTERS; every hero, card and ALSO
item carries a certainty letter — **C** confirmed, **R** reported,
**CL** claimed — explained in the HOW SURE legend. DATE CHECK names the
day twice and lists what is *not* today (Huawei verdict, PIF Tower
strike and the Sudan strikes all belong to 24 Nov; Huang's reinstatement
to 23 Nov).

## How it is built

- `gen.py` — build-time renderer (Pillow). Draws the whole page, wraps
  and measures every line of text so nothing is cut off, clips every
  scene tightly inside its own box, and asserts the story count (50),
  region count (10) and the 1 MiB size limit before saving `entry.png`.
- `main.py` — the graded program. Stdlib only (`os`, `shutil`): it copies
  `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`.
- `entry.png` — the rendered image, 1024×1024.

## Verify

```sh
python3 gen.py          # re-render entry.png
python3 main.py         # copy it to ./out/entry.png
```

Stdlib simulation (what the grader does — venv without Pillow, different
cwd, empty output dir, read-only repo copy) must exit 0 and produce a
byte-identical `entry.png`.

Sources: Reuters, AP, BBC, CNN, Xinhua, Korea Exchange, pm.gov.au.
All figures checked 26 Nov 2026.
