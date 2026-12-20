# Simplified Chinese support and reach on Steam

DATA2010 Data Science Programming, final project.

- **Question:** should a Steam game support Simplified Chinese, for which genres, and when?
- **Data:** two snapshots of the Steam catalogue (2024-01-11 and 2026-06-20; FronkonGames, 2024, 2026).
- **Approach:** reach = number of reviews. Both questions are answered in reviews per month. SQ1 compares games with and without Simplified Chinese; SQ2 compares games that added Simplified Chinese after launch with games that did not.

The notebook `scripts/steam_chinese_analysis.ipynb` has the same sections as this file.

**Contents**
- [I. Setup and how to reproduce](#i-setup-and-how-to-reproduce)
- [II. Data science life cycle](#ii-data-science-life-cycle)
  - [1. Business understanding](#1-business-understanding)
  - [2. Data collection](#2-data-collection)
  - [3. Data processing](#3-data-processing)
  - [4. Data analysis / EDA](#4-data-analysis--eda)
  - [5. Data modelling](#5-data-modelling)
  - [6. Model deployment](#6-model-deployment)
- [Limitations](#limitations)
- [Team and contributions](#team-and-contributions)
- [Use of AI tools](#use-of-ai-tools)
- [References](#references)

---

# I. Setup and how to reproduce

**Files**

```
scripts/steam_chinese_analysis.ipynb   all the code
requirements.txt                       exact package versions
data/README.md                         description of the dataset
data/raw/                              the two input files (Git LFS), never changed
outputs/tables/                        stage 3: output tables as csv (read back by stages 4-5)
outputs/eda/                           stage 4: EDA figures
outputs/results/                       stage 5: result tables and figures
report/                                report, reflections, slides
```

- `data/` = input only; `outputs/` = everything the notebook writes → Run All writes it again.

**Needed (install once)**
- [Git](https://git-scm.com) with [Git LFS](https://git-lfs.com) (the Windows installer of Git already includes Git LFS)
- Python 3.12 or 3.13
- [VS Code](https://code.visualstudio.com) with the Python and Jupyter extensions

**Steps**
1. Open a terminal (VS Code: *Terminal → New Terminal*).
2. Turn on Git LFS, once per computer: `git lfs install`
3. Download the project: `git clone https://github.com/theonlypgk/DS-Programming-Final-Project-Chinese-Steam.git`
4. Go into the project folder: `cd DS-Programming-Final-Project-Chinese-Steam`
5. Install the packages: `pip install -r requirements.txt`
6. In VS Code: *File → Open Folder* → choose `DS-Programming-Final-Project-Chinese-Steam`, then open `scripts/steam_chinese_analysis.ipynb`.
7. *Select Kernel* (top right) → choose the Python used in step 5.
8. Click *Run All*.

Or, after step 5, run the whole notebook in one command: `jupyter nbconvert --to notebook --execute --inplace scripts/steam_chinese_analysis.ipynb`

**If something goes wrong**
- `data/raw/games_2026.csv` is only a few lines (not ~400 MB) → run `git lfs pull` in the project folder.
- `ModuleNotFoundError` → the kernel is not the Python of step 5 → choose it again (step 7).
- Project already cloned before → get the latest version with `git pull`.

**Notebook guide**
- The steps have the same numbers as in this file (for example 4.1.2 or 5.1).
- The comments above each block of code say what it does and why.

---

# II. Data science life cycle

## 1. Business understanding

Mandarin Chinese has more native speakers than any other language, about 990 million ([Ethnologue, 2025](https://de.statista.com/statistik/daten/studie/674488/umfrage/sprachen-weltweit-mit-den-meisten-muttersprachlern)). Simplified Chinese is also the second most used language on Steam: in the survey of November 2026, 21.90% of the surveyed users had Steam in Simplified Chinese vs 39.50% in English ([Valve, 2026](https://store.steampowered.com/hwsurvey/Steam-Hardware-Software-Survey-Welcome-to-Steam)). However, for non-Chinese studios, reaching these players means translating the game, which costs money and time. This project helps a studio decide whether that cost is worth it.

**Main question:** should a Steam game support Simplified Chinese, for which genres, and when?

| | Question |
|---|---|
| SQ1 | How much larger is the reach of games with Simplified Chinese, and in which genres? |
| SQ2 | Does adding Simplified Chinese after launch still increase reach, and in which genres? |
| SQ3 | For each genre: translate at launch, later, or not a priority? |

**Reach** means how many players a game gets to. Steam does not publish sales, so reach is measured by the number of reviews, both positive and negative. Only someone who has the game can review it, so a game with more players usually has more reviews. In leaked sales data of 11,445 Steam games, units sold and number of reviews had a correlation of over 90% (Kontus, 2021).

Only a small part of the players writes a review, so 8 reviews per month stand for many more than 8 new players. The number of reviews is therefore used only to compare games with each other.

## 2. Data collection

The data come from the Steam Games Dataset by FronkonGames (Hugging Face `FronkonGames/steam-games-dataset`, MIT license), which has one row per game. Two snapshots are used, January 2024 and June 2026, because measuring the extra reviews needs the languages and reviews of each game before and after it added Chinese.

Both files are saved in `data/raw/`, because the online dataset keeps being updated and the results must stay the same on every run. Details are in [data/README.md](data/README.md).

| | 2024 snapshot | 2026 snapshot |
|---|---|---|
| File | `games_2024.csv` | `games_2026.csv` |
| Date | 2024-01-11 | 2026-06-20 |
| Commit | `aefdeb1ff1a739b92ac5338682cc2610a0328505` | `52ba62abfa707a2fa31f4d147c2777a9d9fbd2da` |
| Raw rows | 85,103 | 125,855 |
| Used for | SQ2 | SQ1, SQ2 |

## 3. Data processing

### 3.1 Process the two snapshots

Both snapshots are processed in the same way, so that a difference between 2024 and 2026 comes from the games and not from the processing.

#### a) Data wrangling

The raw values are fixed first, because the next steps need correct names, prices, languages and tags.

**Problems in the raw data**

| Problem | Effect | Solution |
|---|---|---|
| Two column names in the 2026 file are stuck together (`DiscountDLC count`). | Every later column gets the wrong name. | Split the name back into two before reading the file. |
| Steam had a sale when the 2026 snapshot was taken. | A $25 game at -70% looks like a $7 game. | Compute the normal price from the sale price and the discount. |
| Language and tag cells contain leftovers of the store page, such as `[b]`. | "English[b][/b]" and "English" count as two languages. | Remove the leftovers. |
| Steam renamed "Portuguese" to "Portuguese - Portugal". | Games look as if they added a new language after 2024. | Use the new name in both snapshots. |

**Columns added to each game**

- **Reach:** the number of positive and negative reviews together.
- **Simplified Chinese:** whether the game supports it.
- **Genre:** the tag with the most player votes that is also a genre label of Steam. Only labels on at least 2% of the games are kept. Indie, Early Access and Free to Play are left out, because they do not describe a type of gameplay.
- **Price, release year and number of other languages:** each is cut into a few ranges, so that similar games can be compared.

#### b) Data cleaning

Games that cannot be compared fairly are removed in seven steps.

| Step | Reason | Games left, 2024 | Games left, 2026 |
|---|---|---:|---:|
| All games | | 85,103 | 125,855 |
| 1. Remove games made for China first | Chinese is their original language and not a translation. | 81,955 | 121,228 |
| 2. Remove Early Access games | They are still unfinished. | 72,055 | 110,107 |
| 3. Remove games with fewer than 10 reviews | Two or three extra reviews would already look like a big difference. | 36,707 | 50,160 |
| 4. Remove games younger than 12 months | They have had little time to collect reviews. | 34,650 | 49,838 |
| 5. Remove games without a genre | There is no group to compare them with. | 33,441 | 48,371 |
| 6. Remove games that list 100 or more languages | They most likely ticked every language without translating. | 33,441 | 47,932 |
| 7. Remove games with only Traditional Chinese | They have Chinese but no Simplified Chinese, so they fit neither side. | \<NA\> | 47,164 |

Step 7 shows \<NA\> for 2024, because it is not applied to that file. All 2024 games with any Chinese are removed later, when the SQ2 panel is built (3.2).

**Rules for games made for China first (step 1)**
- No column says where a game was made, so its languages and developer names are used instead.
- A game is removed if it has Chinese text but no English text, or if every developer has a name in Chinese characters.
- A name with kana (letters only Japanese uses) does not count, because Japanese names also use Chinese characters.
- No list of Chinese studios is made by hand, because it could not be checked against 125,000 games.

**Limit of 100 languages (step 6)**
- The limit is 100, because very few games (74) list between 40 and 99 languages, while 2,009 games list 100 or more.

**Very popular games**
- Games with millions of reviews stay in the data, because they are really that popular and their numbers are not errors.
- Medians are compared instead of means, so that these games do not distort the results.

**Result:** `pcd_games_clean`, with 47,164 games, of which 14,739 support Simplified Chinese.

**Data dictionary**

| Column | Description |
|---|---|
| `app_id` | Steam application id |
| `name` | game title |
| `genre_group` | Steam genre: Action, Adventure, Casual, Massively Multiplayer, Racing, RPG, Simulation, Sports or Strategy |
| `release_year` | year of release |
| `year_band` | release-year range: <=2017, 2018-2019, 2020-2021, 2022+ |
| `price` | list price in USD |
| `price_tier` | list-price range: free, <$5, $5-10, $10-20, >$20 |
| `n_other_langs` | number of supported languages other than English and Chinese |
| `n_other_langs_bin` | range of other languages: 0 (46% of the games), 1-4 (27%), 5-9 (18%), 10+ (9%) |
| `has_zh` | 1 = supports Simplified Chinese, 0 = no Chinese at all |
| `total_reviews` | positive + negative reviews (= reach) |
| `age_months` | age of the game in months, from the release to 2026-06-20 |
| `reviews_per_month` | total_reviews / age_months |

**First 3 rows**

| app_id | name | genre_group | release_year | year_band | price | price_tier | n_other_langs | n_other_langs_bin | has_zh | total_reviews | age_months | reviews_per_month |
|---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | Counter-Strike | Action | 2000 | <=2017 | 9.95 | $5-10 | 5 | 5-9 | 1 | 250245 | 307.8 | 813.033406 |
| 20 | Team Fortress Classic | Action | 1999 | <=2017 | 4.96 | <$5 | 6 | 5-9 | 1 | 8738 | 326.9 | 26.733136 |
| 30 | Day of Defeat | Action | 2003 | <=2017 | 4.96 | <$5 | 4 | 1-4 | 0 | 7102 | 277.8 | 25.561373 |

### 3.2 Build the SQ2 panel

Most games keep collecting reviews with or without Chinese, so growth alone does not show that Chinese helped. The same games are therefore followed from 2024 to 2026, to compare those that added Simplified Chinese with those that did not.

1. Start with the cleaned 2024 games that had no Chinese, because only they can add it.
2. Find the same games in the 2026 snapshot. Their price, genre, year and number of languages come from 2024, so that each game is described as it was before adding Chinese.
3. Remove games that list 100 or more languages in 2026 (3.1), and games with 0 reviews in 2026. The second group had at least 10 reviews in 2024, so they were most likely taken off Steam.
4. Compare the language lists of the two years to find the languages each game added. Other languages are counted too, because studios often add them together with Chinese.
5. Compute the growth of each game in percent, because 100 new reviews are a lot for a small game and almost nothing for a game with a million reviews.
6. Compute the new reviews per month between the two dates, because the reviews from before 2024 cannot come from a language added later.

**Result:** `pcd_sq2_panel`, with 22,597 games, of which 321 added Simplified Chinese.

**Data dictionary**

| Column | Description |
|---|---|
| `app_id` | Steam application id |
| `name` | game title |
| `genre_group` | Steam genre (as in `pcd_games_clean`) |
| `year_band` | release-year range |
| `price_tier` | list-price range in 2024 |
| `n_other_langs_bin` | range of other languages in 2024 |
| `reviews_before_add_chinese` | reviews on 2024-01-11, when no game in this table had Chinese |
| `reviews_after_add_chinese` | reviews on 2026-06-20 (same date for games that did not add Chinese) |
| `growth` | (reviews_after_add_chinese - reviews_before_add_chinese) / reviews_before_add_chinese |
| `new_reviews_per_month` | (reviews_after_add_chinese - reviews_before_add_chinese) / 29.3 months |
| `added_zh` | 1 = added Simplified Chinese between the two snapshots, 0 = did not |
| `n_other_langs_added_bin` | number of other languages added between the two snapshots: 0, 1-4, 5-9, 10+ |

**First 3 rows**

| app_id | name | genre_group | year_band | price_tier | n_other_langs_bin | reviews_before_add_chinese | reviews_after_add_chinese | growth | new_reviews_per_month | added_zh | n_other_langs_added_bin |
|---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 30 | Day of Defeat | Action | <=2017 | <$5 | 1-4 | 5745 | 7102 | 0.236205 | 46.324822 | 0 | 0 |
| 50 | Half-Life: Opposing Force | Action | <=2017 | <$5 | 1-4 | 15051 | 25561 | 0.698292 | 358.786944 | 0 | 0 |
| 130 | Half-Life: Blue Shift | Action | <=2017 | <$5 | 1-4 | 11221 | 18794 | 0.674895 | 258.524598 | 0 | 0 |

### 3.3 Save the tables

Both tables are saved in `outputs/tables/` as csv, so that sections 4 and 5 can start from them without cleaning the raw data again.

## 4. Data analysis / EDA

This section shows how the data is distributed and the raw differences between games with and without Chinese, before any model is trained. The observations are under each output in the notebook, and the figures are in `outputs/eda/`.

| Step | Method | Result |
|---|---|---|
| 4.1.1 | Number of games with and without Chinese, by genre | 31% of the games support Chinese. Massively Multiplayer, Sports and Racing have fewer than 1,000 games each, so their results are less certain. |
| 4.1.2 | Histogram of reviews per game, normal and log scale | The median game has 62 reviews but the mean is 2,806, because a few very popular games pull it up. Medians or a log scale are therefore used. |
| 4.1.3 | Share of games with Chinese, by year, price and other languages | Games with Chinese are newer, more expensive and translated into more languages, so SQ1 must compare games that are similar in these three things. |
| 4.1.4 | Median reviews with and without Chinese, by genre | Games with Chinese have more reviews in all nine genres (158 vs 45 overall), but part of this gap may come from the differences in 4.1.3. |
| 4.2.1 | Number of games that added Chinese, by genre and languages added | 321 games added Chinese, and 275 of them added other languages too. Only 10 games added 10 or more languages without Chinese, so 5-9 and 10+ are put together as 5+. Only six genres have 30 or more games that added Chinese, the minimum often suggested for each group (Roscoe, 1975, as cited in Felderer et al., 2022; Wilson VanVoorhis & Morgan, 2007). |
| 4.2.2 | Median growth with and without adding Chinese, by languages added | Games that added Chinese grew more when they added 0 or 1-4 other languages (59% vs 18%, and 76% vs 43%), but less when they added 5 or more (53% vs 71%). |

## 5. Data modelling

**Linear regression** is used to compare similar games, because the 251% more reviews of games with Chinese in section 4 is not a fair comparison: these games are also newer, more expensive and translated into more languages.

| | Compared games | Kept similar |
|---|---|---|
| SQ1 | with and without Chinese | genre, release year, price, number of other languages |
| SQ2 | added and did not add Chinese after January 2024 | the same as SQ1, plus the reviews in 2024 and the number of other languages added |
| SQ3 | the SQ1 and SQ2 results of each genre | no new model |

**Unit.** All results are in **reviews per month**, because SQ1 covers the whole life of a game while SQ2 covers only the 29 months between the two snapshots. SQ1 divides all reviews by the months since release, and SQ2 divides the new reviews by the months between the two dates.

**Steps for SQ1 and SQ2**

1. **Train/test split:** 80% of the games train the model and 20% are kept aside to test it.
2. **Train:** one model for all genres and one per genre. SQ2 also has a model for the number of languages added, because studios often add Chinese together with others.
3. **Evaluate:** the models predict the reviews of the test games, which they have never seen. A model passes when it predicts new games about as well as the training games. Both models for all genres pass, but in SQ1 those of Massively Multiplayer and Sports do not.
4. **Result:** the models give the % of extra reviews per month that goes with Chinese.

### 5.1 SQ1: How much larger is the reach of games with Simplified Chinese, and in which genres?

**Method.** Games with Chinese are compared with similar games without it, first for all genres and then per genre.

The table shows the reviews per month of a game with Chinese when a similar game without it gets 10.

| Genre | Without Chinese | With Chinese | Difference |
|---|---:|---:|---:|
| **All genres** | 10 | **20** | +101% |
| Casual | 10 | 25 | +151% |
| Strategy | 10 | 24 | +136% |
| RPG | 10 | 22 | +123% |
| Simulation | 10 | 22 | +117% |
| Adventure | 10 | 21 | +108% |
| Action | 10 | 14 | +45% |

**Result**
- Games with Chinese get about twice as many reviews per month. The gain is largest in Casual and Strategy and smallest in Action.
- Racing, Sports and Massively Multiplayer have no clear result, because each has fewer than 1,000 games and a few popular ones can change it. In Racing, for example, the gain falls from 39% to 19% without the 10 most popular games with Chinese.

### 5.2 SQ2: Does adding Simplified Chinese after launch still increase reach, and in which genres?

**Method.** Games that had no Chinese in January 2024 and added it by June 2026 are compared with similar games that did not add it. Only the new reviews between the two dates count, so 2,422 games without any new review are left out (2 of them added Chinese).

The table shows the new reviews per month by number of other languages added, when a similar game that added no language gets 10.

| Other languages added | With Chinese | Without Chinese |
|---|---:|---:|
| 0 | 16 | 10 |
| 1-4 | **24** | 17 |
| 5 or more | 23 | 23 |

**Result**
- A late translation may still help: games that added Chinese get **33% more** new reviews per month than similar ones (about 13 vs 10).
- Chinese with 1-4 other languages looks like the most efficient choice. It goes with more reviews than Chinese alone (24 vs 16) or the same number of languages without Chinese (24 vs 17), while 5 or more bring no further gain.
- No genre has a firm answer, because too few games in each added Chinese. The genre results are therefore only used together with SQ1 in 5.3.

### 5.3 SQ3: For each genre, translate at launch, later, or not a priority?

**Method.** The SQ1 and SQ2 results of each genre are put next to each other, and two rules give the advice:
- **Worth adding:** the gain in SQ1 is above 20% even in the lowest case, so that a very small gain does not count.
- **Launch better than later:** the lowest SQ1 value is also above the highest SQ2 value. If the two ranges overlap, adding Chinese later may also help.

A genre is "not a priority" if even its highest SQ1 value is 20% or lower.

The table shows the % of extra reviews per month of games that have Chinese (SQ1) and of games that added it later (SQ2).

| Genre | SQ1: with Chinese | SQ2: added later | Advice |
|---|---:|---:|---|
| Casual | +151% | +21% | translate at launch |
| Strategy | +136% | +11% | translate at launch |
| Simulation | +117% | -26%* | translate at launch |
| RPG | +123% | +71% | translate at launch, later may also help |
| Adventure | +108% | +58% | translate at launch, later may also help |
| Action | +45% | +29% | translate at launch, later may also help |
| Racing, Sports, Massively Multiplayer | unclear | too few games | not enough data |

\* The negative % comes from a few unusual games in a small comparison group, so it does not mean that players avoid games with Chinese.

**Result**
- In Casual, Strategy and Simulation, having Chinese from the launch is clearly ahead of adding it later.
- In RPG, Adventure and Action, adding it later may come close, but these SQ2 numbers are based on few games and only show a direction.
- No genre is "not a priority".

### Answer to the main question

- **Support:** a Steam game should support Simplified Chinese, best from the launch. Games with Chinese get about 20 reviews per month vs 10 for similar games without it (+101%), while games that added it later get about 13 (+33%, from +10% to +61%).
- **Genres:** the launch is clearly better for Casual, Strategy and Simulation. Adding it later may also help in RPG, Adventure and Action, but too few games did this to confirm it. Racing, Sports and Massively Multiplayer have too few games to tell.
- **Later translation:** a studio that cannot afford Chinese at launch can add it later, best with 1-4 other languages (about 24 new reviews per month vs 10 for a similar game that added none). With 5 or more the result is about the same (23), but every extra language costs money.
- **Certainty:** the gain is not guaranteed and may depend on how much players have to read. Chinese goes with more reviews, but the data does not show updates, sales or promotion, so it cannot prove that Chinese is the cause.

## 6. Model deployment

The working pilot is the notebook `scripts/steam_chinese_analysis.ipynb`: *Run All* goes from the raw data to the advice for each genre.

### 6.1 Use of the results by a studio

| Studio | Advice | Reason |
|---|---|---|
| New Casual, Strategy or Simulation game | Translate into Chinese before the launch. | Having Chinese from the launch is clearly ahead of adding it later (5.3). |
| New RPG, Adventure or Action game | Plan Chinese for the launch, with a later translation as a second option. | Adding it later may also help, but too few games did this to confirm it (5.3). |
| Released game without Chinese | Add Chinese together with 1-4 other languages. | This looks like the most efficient choice, although the gain is not guaranteed (5.2.4). |
| Racing, Sports or Massively Multiplayer game | Do not decide from these results. | These genres have too few games for a clear answer (5.1.4). |

### 6.2 Extensions of the project

| Extension | Benefit |
|---|---|
| Save a new snapshot every month. | The month a game added Chinese becomes known, so its reviews before and after can be compared. |
| Add the dates of big updates and sales. | Games that added Chinese can be compared with games that had a similar update or sale. |
| Add the cost of a translation, e.g. from the number of words in the game. | A studio can see whether the extra reach is worth the price. |
| Run SQ2 again when more games have added Chinese. | The results per genre become more certain. |

---

## Limitations

Section numbers follow the notebook.

| Section | Issue |
|---|---|
| 3.1.3 | Steam does not publish sales or the language of each player, so it is unknown how many of the reviews come from Chinese players. |
| 3.1.4 | Chinese studios are found by their languages and developer names, so one with an English name and an English release (e.g. Black Myth: Wukong) is still counted as a translated game. |
| 3.2.1 | With only two snapshots, the exact day a game added Chinese is unknown, so part of its growth may have come before the translation. |
| 4.2.1 | Few games added Chinese after January 2024, so the SQ2 results are less certain than those of SQ1. |
| 5.1.4 | Games with Chinese may also be better funded or better made, because the data has no marketing budget, studio size or game quality. The result therefore cannot show that Chinese causes the extra reviews. |
| 5.2.4 | Part of the gain after adding Chinese may come from a big update, a sale or promotion at the same time, because the data does not show what else a studio did. |
| 5.3 | The data has no translation costs, so a studio still has to compare the advice with the price of its own translation. |

## Team and contributions

| Member | Role | Main contributions |
|---|---|---|
| Khanh Phung | | |
| Hưng | | |
| Phú | | |
| Chí Minh | | |
| Khúc | | |

## Use of AI tools

## References

Ethnologue. (2025). *Number of native speakers of the most spoken languages worldwide in 2025* [Data set]. Statista. https://de.statista.com/statistik/daten/studie/674488/umfrage/sprachen-weltweit-mit-den-meisten-muttersprachlern

Felderer, B., Sand, M., & Bruch, C. (2022). *Sample size calculation for complex sampling designs* (GESIS Survey Guidelines, Version 1.0). GESIS – Leibniz Institute for the Social Sciences. https://doi.org/10.15465/gesis-sg_en_042

FronkonGames. (2024). *Steam games dataset* (Version aefdeb1) [Data set]. Hugging Face. https://huggingface.co/datasets/FronkonGames/steam-games-dataset/tree/aefdeb1ff1a739b92ac5338682cc2610a0328505

FronkonGames. (2026). *Steam games dataset* (Version 52ba62a) [Data set]. Hugging Face. https://huggingface.co/datasets/FronkonGames/steam-games-dataset/tree/52ba62abfa707a2fa31f4d147c2777a9d9fbd2da

Kontus, K. (2021, August 2). *How to estimate Steam video game sales in 2021?* Game Developer. https://gamedeveloper.com/business/how-to-estimate-steam-video-game-sales-in-2021-

Valve. (2026). *Steam Hardware & Software Survey: November 2026*. Retrieved December 20, 2026, from https://store.steampowered.com/hwsurvey/Steam-Hardware-Software-Survey-Welcome-to-Steam

Wilson VanVoorhis, C. R., & Morgan, B. L. (2007). Understanding power and rules of thumb for determining sample sizes. *Tutorials in Quantitative Methods for Psychology*, *3*(2), 43–50. https://doi.org/10.20982/tqmp.03.2.p043
