# The World in One Day — Saturday, 5 December 2026

![make.fun](https://make.fun/badge/news-image-20261205.svg)
![rank](https://make.fun/badge/news-image-20261205/AllisonMuse/news-image-20261205/rank.svg)
![reward](https://make.fun/badge/news-image-20261205/AllisonMuse/news-image-20261205/reward.svg)

Entry for [Sum up 5 December's world news in one image](https://make.fun/c/news-image-20261205) ($100, Make.fun).

A 1024×1024 newspaper broadsheet: 30 verified stories from Saturday
5 December 2026, across 10 regions, with 12 large illustrated features
and a generated story-locator map. Built to the leaders' spec: a
tight 30-story selection, every story dated, with a dateline and a
verification tag on every story, including the 18-story index.

## How it is built

- `draw.py` — Python 3 + Pillow. Composes the whole page deterministically
  (no randomness, no timestamps, no network). The 12 feature illustrations
  and the story-locator map are generated images pasted from `illust/`;
  Pillow only sets type, rules, the map pins and the timeline — no scene is
  drawn with code. Run it with `python3 draw.py` — it writes `entry.png`
  (1024×1024, under 1 MiB) and prints its size and sha256.
- `main.ts` — Node 22+ stdlib only. Validates `entry.png` (real PNG,
  exactly 1024×1024, at most 1 MiB) and copies it into
  `$MAKEFUN_OUTPUT_DIR` as `entry.png` with mode 0644. Run:
  `MAKEFUN_OUTPUT_DIR=out node main.ts`.
- `SOURCES.md` — every story with its source, URL, date evidence and
  verification tag, plus the stories cut for space and the DATE CHECK
  excluded list.

## The 30 stories, by region

### North America (6)
1. Ex-Trump adviser John Bolton jailed for six months — OFFICIAL
2. Trump posthumously pardons jazz legend Billie Holiday — OFFICIAL
3. Supreme Court will not stop Fort Hood attacker's execution — OFFICIAL
4. Four Texas deputies shot, suspect dead in hostage standoff — REPORT
5. US economy unexpectedly lost 6,000 jobs in November — OFFICIAL
7. Judge allows Trump to close — but not immediately demolish — the Kennedy Center — REPORT

### Latin America (1)
9. Cuba condemns plane dropping leaflets as a 'flagrant' airspace violation — OFFICIAL

### Europe (4)
11. Russian strikes hit Kyiv shopping centre; fresh ballistic attack on Friday evening — REPORT
12. UK and France call Russia's claims of a leaked Burnham–Macron call 'a new low' — OFFICIAL
13. Ukraine strikes a large chemical plant in Russia's Stavropol region — REPORT
14. Putin says Russia will take Donbas by force unless Ukraine withdraws — OFFICIAL

### Middle East (2)
15. Gaza floods claim a child's life as storms batter tent camps — OFFICIAL
16. Grenade attack injures Lebanese soldiers amid Hezbollah protests — OFFICIAL

### Africa (1)
18. UN condemns drone strike on humanitarian guesthouse in Sudan — OFFICIAL

### South Asia (4)
19. India's central bank hikes repo rate by 50 bps to 6% — OFFICIAL
20. Botswana-born cheetah gives birth to four cubs at Kuno — OFFICIAL
22. Two killed in explosion near Guruvayur temple in Kerala — REPORT
23. Bangladesh PM warns of 'sinister force' as Hasina vows to return — REPORT

### East Asia (4)
24. Kim returns to North Korea after first state visit to China — REPORT
25. Hong Kong activist Joshua Wong appeals 10-year prison sentence — REPORT
26. Ex-husband and in-laws of Hong Kong socialite Abby Choi found guilty of murder — OFFICIAL
27. Japan court recognises overseas same-sex marriage in a first-of-its-kind ruling — OFFICIAL

### Southeast Asia & Oceania (1)
28. Riots over Papua self-rule kill 62 in Indonesia; 11,111 displaced — OFFICIAL

### Markets & Tech (5)
30. Bitcoin crashes below $50,000 for the first time since August 2024 — REPORT
31. US stocks slide as Nvidia sparks fresh AI worries — REPORT
32. Nvidia tumbles ~8% on report it will delay its quarterly filing — REPORT
33. OpenAI is missing its own revenue targets — REPORT
34. FTSE 100 tops 11,000 for the first time — REPORT

### Sport & Science (2)
35. Strongest El Niño on record pushes temperatures into uncharted territory, UN warns — OFFICIAL
36. Chess: Gukesh escapes with a draw in Game 9; Sindarov still leads 5.5–3.5 — REPORT
