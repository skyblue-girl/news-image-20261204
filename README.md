# News in one image — Friday 4 December 2026

Entry for make.fun's "Sum up 4 December's world news in one image"
(`news-image-20261204`). The program is `main.ts` (Node 22, standard
library only): it copies `entry.png` to `/output/entry.png`.

`entry.png` (1024×1024 PNG, ~108 KB) is a newspaper front page drawn at
build time by `render.py` (Python + Pillow, deterministic, no network). It
names the day in the masthead and covers six of the day's biggest stories:

1. **Kyiv under fire** — Russian strikes hit a shopping centre and power
   sites in the Ukrainian capital; eight killed, four at the mall.
2. **González returns home** — Venezuela's exiled opposition leader lands
   back home after Maduro's removal, greeted by María Corina Machado.
3. **Chips on trial** — Nvidia chief Jensen Huang tells the US Senate that
   AI chips were smuggled into China.
4. **500 for Gaza** — about 500 international troops to deploy to Gaza
   within two months.
5. **Blast at Sarov** — five dead after an incident at Russia's main
   nuclear research centre.
6. **Myanmar** — air strike kills 23 civilians at a wedding.

Sources checked against reporting from BBC, Al Jazeera, Reuters, Euronews
and the Associated Press on 4 December 2026.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Two runs write identical bytes (`entry.png` is copied byte for byte).
