# ECO346 Assignment 3: Mapping solar power across the world

**Name:** Muhammad Shakir  **Registration:** FA24-BED-059  **Section:** A
**Language:** Python (pandas, geopandas, matplotlib)

All code is in `code/a3_solar.py`. It reads every file straight from the course repository, prints every number below, and saves all figures as SVG in `figures/`.

```
pip install geopandas matplotlib
python code/a3_solar.py
```

**Focus country:** k = ((59 − 1) mod 217) + 1 = **59**, so row 59 of `countries.csv` is **Eritrea (ERI)**.

---

## Question 1. Joining data to a world map

**1.1** After keeping 2023, keeping rows with a value of `solar_share_elec`, and removing rows whose `iso_code` is empty or starts with `OWID_`, **210 countries** remain.

**1.2** Map units (out of 177) that receive a value:

| Join key | Map units with a value |
|---|---|
| ISO_A3 | 167 |
| ISO_A3_EH | **169** (best key) |
| ADM0_A3 | 167 |

**1.3** Anti-joins using ISO_A3_EH.

Map units with no value (Antarctica excluded), **7 units:** Western Sahara, French Southern and Antarctic Lands, Lesotho, Ukraine, Northern Cyprus, Somaliland, Kosovo.

Data rows with no map unit: **41 rows.** American Samoa, Antigua and Barbuda, Aruba, Bahrain, Barbados, Bermuda, British Virgin Islands, Cape Verde, Cayman Islands, Comoros, Cook Islands, Dominica, Faroe Islands, French Guiana, French Polynesia, Gibraltar, Grenada, Guadeloupe, Guam, Hong Kong, Kiribati, Macao, Maldives, Malta, Martinique, Mauritius, Montserrat, Nauru, Reunion, Saint Helena, Saint Kitts and Nevis, Saint Lucia, Saint Pierre and Miquelon, Saint Vincent and the Grenadines, Samoa, Sao Tome and Principe, Seychelles, Singapore, Tonga, Turks and Caicos Islands, United States Virgin Islands.

*Why ISO_A3 misses two large countries, and why most unmatched rows are small countries (max 80 words):*

>ISO_A3 misses France and Norway because Natural Earth gives them -99 there. Their shapes don't exactly match the ISO countries: France's includes French Guiana and Norway's includes Svalbard. ISO_A3_EH still has FRA and NOR, so it matches them. Most of the 41 unmatched data rows are small islands and microstates like Malta, Singapore and Bahrain, which are too small to draw at 1:110m scale. Some territories, like Guadeloupe and Reunion, are just part of France's shape ._

**1.4** Focus country **Eritrea**: 2023 solar share = **10.2%** (10.204). It **has a map unit** after the join (ISO_A3_EH = ERI).

**1.5** Map: `figures/q1_solar_share_2023_equal_earth.svg`

![Q1 map](figures/q1_solar_share_2023_equal_earth.svg)

---

## Question 2. Projections change what a map says

**2.1** Each continent's share of total area (all map units except Antarctica):

| Continent | Web Mercator (EPSG:3857) % | Equal Earth (EPSG:8857) % |
|---|---|---|
| Africa | 10.2 | 22.2 |
| Asia | 14.4 | 23.1 |
| Europe | 31.1 | 17.1 |
| North America | 34.6 | 18.1 |
| Oceania | 3.3 | 6.3 |
| South America | 6.4 | 13.2 |
| Seven seas (open ocean) | 0.0 | 0.0 |

**2.2** `figures/q2_mercator_vs_equal_earth.svg`

![Q2 maps](figures/q2_mercator_vs_equal_earth.svg)

**2.3** *Which projection a choropleth should use, and why, using the Africa and Europe numbers (max 100 words):*

> A choropleth should use Equal Earth. In a choropleth the colour fills each country's area, so readers judge how important a place is by how much colour they see. That only works if areas are drawn correctly. In Web Mercator, Europe takes 31.1% of the map and Africa only 10.2%, so Europe looks three times bigger. In Equal Earth, Africa is 22.2% and Europe is 17.1%, so Africa is actually bigger. Mercator blows up areas far from the equator, so the solar map would give a misleading picture. (Europe in this file also includes Russia.)

---

## Question 3. Mapping change

**3.1** Change = 2023 share minus 2013 share, in percentage points.

| Item | Result |
|---|---|
| Countries on the map with a change | **169** |
| Countries showing a fall | **1** (Slovakia, −0.004 pp) |
| (No change, exactly 0) | 20 |
| (Rise) | 148 |
| Largest increase on the map | **Palestine, +40.0 pp** (0.0% to 40.0%) |
| Focus country Eritrea | **+10.2 pp** (0.0% in 2013 to 10.2% in 2023) |

(Cook Islands has a bigger rise, +50.0 pp, but it has no map unit.)

**3.2** Palette chosen: **sequential**. `figures/q3_solar_change_2013_2023.svg`

![Q3 map](figures/q3_solar_change_2013_2023.svg)

**3.3** *Defend the palette choice using the counts above, and say what the other kind of palette would have done (max 80 words):*

>I used a sequential palette because almost every change goes in one direction. Of the 169 countries on the map, 148 rose, 20 did not change and only 1 fell (Slovakia, -0.004 pp, which is basically zero). A diverging palette centred on zero would waste half its colours on falls that hardly exist, leave fewer shades for the rises where all the variation is, and give Slovakia a "decline" colour that makes a tiny change look important.

---

## Bonus. Dorling cartogram

Each country is a circle whose area is proportional to its 2023 population (World Bank WDI), colored by its 2023 solar share. 167 countries have both values. R's `cartogram_dorling()` has no direct Python version, so the script builds the Dorling layout itself: each circle starts at its country's centre and overlapping circles are pushed apart step by step, while a small pull keeps each circle near its home.

`figures/bonus_dorling_cartogram.svg`

![Dorling cartogram](figures/bonus_dorling_cartogram.svg)

*What the cartogram shows that the Question 1 map hides (max 80 words):*

> The Question 1 map gives the most space to big countries with few people. Australia, Chile and Namibia look large and dark red, while Russia and Canada look huge and pale. The cartogram sizes countries by population. It shows that China and India, at around 6% solar, decide the picture for most of the world's people. Indonesia (0.2%) and Nigeria (0.3%) stand out as big pale circles, while high-solar Australia shrinks to a small circle.
