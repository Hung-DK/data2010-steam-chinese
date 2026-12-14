# Simplified Chinese support and reach on Steam

DATA2010 Data Science Programming, final project.

- **Question:** should a Steam game support Simplified Chinese, for which genres, and when?
- **Data:** two snapshots of the Steam catalogue (2024-01-11 and 2026-06-20).
- **Approach:** reach = number of reviews. SQ1 compares games with and without Simplified Chinese; SQ2 compares games that added Simplified Chinese after launch with games that did not.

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

---

# I. Setup and how to reproduce

**Files**

```
scripts/steam_chinese_analysis.ipynb   all the code
requirements.txt                       exact package versions
data/README.md                         description of the dataset
data/raw/                              the two input files (Git LFS), never changed
outputs/tables/                        stage 3: output tables as csv (read back by stages 4-5)
outputs/eda/                           stage 4: EDA tables and figures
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
3. Download the project: `git clone https://github.com/theonlypgk/data2010-steam-chinese.git`
4. Go into the project folder: `cd data2010-steam-chinese`
5. Install the packages: `pip install -r requirements.txt`
6. In VS Code: *File → Open Folder* → choose `data2010-steam-chinese`, then open `scripts/steam_chinese_analysis.ipynb`.
7. *Select Kernel* (top right) → choose the Python used in step 5.
8. Click *Run All*.

Or, after step 5, run the whole notebook in one command: `jupyter nbconvert --to notebook --execute --inplace scripts/steam_chinese_analysis.ipynb`

**If something goes wrong**
- `data/raw/games_a.csv` is only a few lines (not ~400 MB) → run `git lfs pull` in the project folder.
- `ModuleNotFoundError` → the kernel is not the Python of step 5 → choose it again (step 7).
- Project already cloned before → get the latest version with `git pull`.

**How to read section 3 of the notebook**
- Steps are numbered 3.1.1, 3.1.2, ... Each step = a table (problem, solution, output; problems lettered a, b, c), then its code cell.
- In the code, `# 3.1.1e · ...` stands above the lines that solve problem e.
- Each step runs on both snapshots right after its functions, then prints its counts and a preview of the first 3 games of A and of C.

---

# II. Data science life cycle

## 1. Business understanding

- **Context:** Chinese-speaking players are one of the largest groups on Steam; a translation costs money and time.
- **Main question:** should a Steam game support Simplified Chinese, for which genres, and when?
- **Reach** = number of reviews because: Steam publishes no sales.

| | Question |
|---|---|
| SQ1 | How much larger is the reach of games with Simplified Chinese, and in which genres? |
| SQ2 | Does adding Simplified Chinese after launch still increase reach, and in which genres? |
| SQ3 | For each genre: translate at launch, later, or not a priority? |

## 2. Data collection

- **Source:** Steam Games Dataset by FronkonGames (Hugging Face `FronkonGames/steam-games-dataset`), one row per game.
- **License:** MIT (as given on the Hugging Face page).
- **Two snapshots** because: SQ2 needs to see which games added Chinese over time.
- **Saved in `data/raw/`** because: the dataset keeps being updated. Details: [data/README.md](data/README.md).

| | Snapshot A ("now") | Snapshot C ("before") |
|---|---|---|
| Commit | `52ba62abfa707a2fa31f4d147c2777a9d9fbd2da` | `aefdeb1ff1a739b92ac5338682cc2610a0328505` |
| Date | 2026-06-20 | 2024-01-11 |
| Raw rows | 125,855 | 85,103 |
| Used for | SQ1, SQ2 | SQ2 |

## 3. Data processing

### 3.1 Clean data

**Data issues fixed**
- Header of A merges two names (`DiscountDLC count`) → later columns shifted → split back.
- Prices in A are sale prices (Hades 7.49 = 24.99 at -70%) → list price.
- Junk in language and tag cells (`[b]*[/b]`, HTML) → removed.
- One genre label is written two ways ("Free To Play" in snapshot A, "Free to Play" in snapshot C and in the tags) → compared in lower case.
- Some games list (almost) every Steam language (2,009 games in A list 100 or more, only 61 list 40-99) → most likely a bulk listing → dropped (>= 100 languages).
- One language renamed between the snapshots ("Portuguese" in C = "Portuguese - Portugal" in A) → the new name is used in both.
- No id or repeated id → row dropped (first kept); none in the current data. Unreadable date → missing.

**Columns added**
- Reach: `total_reviews = positive + negative`.
- Simplified Chinese support: `has_zh`.
- Confounders: genre group, price tier, year band, number of other languages.
- Genre group = the first user tag (most voted) that is a Steam genre. The genre list is taken from the data by code: Steam's genre labels on >= 2% of games, without Indie, Early Access, Free to Play (not a type of gameplay). Not a hand-made tag list because: it cannot be checked against 125k games.
- Price, release year and number of other languages are cut into ranges, each saved by its name (e.g. "<=2017", "<$5", "5+").

**Games removed**

Applied in this order (notebook 3.1.8); games left in snapshot A after each rule:

| Rule | Reason | Games left in A |
|---|---|---:|
| (start) | | 125,855 |
| drop Chinese-first games | original language is Chinese → not a translation | 121,228 |
| drop Early Access | unfinished game | 110,107 |
| keep >= 10 reviews | below that, reach is noise | 50,160 |
| keep released >= 1 year before the snapshot | time to collect reviews | 49,838 |
| keep games with genre, price and year | needed to compare similar games; not imputed because: an invented value → wrong comparison | 48,371 |
| drop games listing >= 100 languages | bulk listing of every Steam language; 100 because: almost no game lists 40-99 | 47,932 |
| drop Traditional-Chinese-only (A only) | neither "with" nor "without" Simplified Chinese | 47,164 |

**Chinese-first games**
- **Rules:** a game is flagged if
  1. it has Chinese text without English text, or
  2. every developer's name is in Chinese characters, without kana.
- **Not used:**
  - hand-made lists of cities or companies because: dataset too large → cannot check row by row.
  - voice-over languages because: Japanese games are dubbed in Chinese too.
  - names with kana because: kana = Japanese.

**Not changed**
- Very large review counts are kept because: they are real; EDA uses medians.

**Output:** `pcd_games_clean` (47,164 games, 14,739 with Simplified Chinese)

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
| `n_other_langs_bin` | range of other languages: 0, 1-4, 5+ |
| `has_zh` | 1 = supports Simplified Chinese, 0 = no Chinese at all |
| `total_reviews` | positive + negative reviews (= reach) |

**First 3 rows**

| app_id | name | genre_group | release_year | year_band | price | price_tier | n_other_langs | n_other_langs_bin | has_zh | total_reviews |
|---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | Counter-Strike | Action | 2000 | <=2017 | 9.95 | $5-10 | 5 | 5+ | 1 | 250245 |
| 20 | Team Fortress Classic | Action | 1999 | <=2017 | 4.96 | <$5 | 6 | 5+ | 1 | 8738 |
| 30 | Day of Defeat | Action | 2003 | <=2017 | 4.96 | <$5 | 4 | 1-4 | 0 | 7102 |

### 3.2 SQ2 panel: games followed from C to A

- **Rule:** follow games with no Chinese in C to A, one row per game; flag what each game added.
- **Reason:** every game gains reviews over time anyway → SQ2 compares games that added Simplified Chinese with games that did not.
- **Games:** C filtered as A (3.1.8), no Chinese in C, still in A, fewer than 100 languages in A. Characteristics from C because: the state before adding Chinese.
- **Dropped:** 0 reviews in A because: delisted → -100% growth is not real.
- **Growth** = (reviews in A - reviews in C) / reviews in C.
- **Languages added:** `added_zh` = added Simplified Chinese; `n_other_langs_added_bin` = number of other languages added (0, 1-4, 5+, same ranges as 3.1.7) because: a game that adds Chinese often adds other languages too → SQ2 compares games in the same range. Not a hand-made list of "major" languages because: it cannot be justified from the data.

**Output:** `pcd_sq2_panel` (22,597 games; 321 added Simplified Chinese)

**Data dictionary**

| Column | Description |
|---|---|
| `app_id` | Steam application id |
| `name` | game title |
| `genre_group` | Steam genre (as in `pcd_games_clean`) |
| `year_band` | release-year range |
| `price_tier` | list-price range in C |
| `n_other_langs_bin` | range of other languages in C |
| `reviews_c` | reviews in C (2024-01-11) |
| `reviews_a` | reviews in A (2026-06-20) |
| `growth` | (reviews_a - reviews_c) / reviews_c |
| `added_zh` | 1 = added Simplified Chinese between C and A |
| `n_other_langs_added_bin` | number of languages added between C and A other than Simplified Chinese: 0, 1-4, 5+ |

**First 3 rows**

| app_id | name | genre_group | year_band | price_tier | n_other_langs_bin | reviews_c | reviews_a | growth | added_zh | n_other_langs_added_bin |
|---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 30 | Day of Defeat | Action | <=2017 | <$5 | 1-4 | 5745 | 7102 | 0.236205 | 0 | 0 |
| 50 | Half-Life: Opposing Force | Action | <=2017 | <$5 | 1-4 | 15051 | 25561 | 0.698292 | 0 | 0 |
| 130 | Half-Life: Blue Shift | Action | <=2017 | <$5 | 1-4 | 11221 | 18794 | 0.674895 | 0 | 0 |

### 3.3 Save the tables

- The two output tables are written to `outputs/tables/` as csv, never edited by hand.

| Table | One row per | Used for | Rows |
|---|---|---|---:|
| `pcd_games_clean` | game of snapshot A after cleaning | SQ1 | 47,164 |
| `pcd_sq2_panel` | game followed from C to A | SQ2 | 22,597 |

## 4. Data analysis / EDA

- Describes the two tables and the **raw** differences, before the confounders are held fixed (that is section 5). Figures in `outputs/eda/`.

| Step | What | Looks for |
|---|---|---|
| 4.1.1 | games, numeric columns, games per genre | size of the data; genres with few games |
| 4.1.2 | histogram of reviews, normal and log scale | how skewed reviews are → medians or a log scale |
| 4.1.3 | % with Simplified Chinese by year, price, other languages | confounders that SQ1 must hold fixed |
| 4.1.4 | median reviews with vs without Chinese, all and per genre | raw gap → first look at SQ1 |
| 4.2.1 | games that added / did not add Simplified Chinese, by number of other languages added (0, 1-4, 5+) and by genre | both sides in every range; genres with enough games for SQ2 (>= 30) |
| 4.2.2 | median growth of reviews, added vs did not add Simplified Chinese, by range of other languages added (not by genre: groups too small) | gap inside each range → first look at SQ2 |

## 5. Data modelling

## 6. Model deployment

---

## Limitations

- Reach = reviews in all languages → Chinese-speaking players cannot be separated.
- SQ1 is an association, not a cause: marketing, studio size and quality are not measured.
- SQ2 does not hold price fixed.
- Single- vs multiplayer is not held fixed.
- The date a language was added is unknown (between 2024-01 and 2026-06).
- SQ2: only 60 games added 5+ other languages without Simplified Chinese → the comparison in that range is the weakest.
- Chinese-first games: dataset too large to check row by row → found by two rules. A Chinese
  studio with an English name and an English release (Black Myth: Wukong) is missed.
- Genre = Steam's own genre list, so there is no Visual Novel or Puzzle group: those games (the most text-heavy ones)
  fall into other genres (e.g. Adventure, Casual, Simulation) → their result is mixed into those genres.
- One genre per game (the most-voted user tag that is a Steam genre) → a game that is both, e.g. Action and RPG, counts
  only in one. The 2% cut-off for a genre is a choice.
- Snapshot A is from 2026-06-20, not today.

## Team and contributions

| Member | Role | Main contributions |
|---|---|---|
| Khanh Phung | Leader | |
| Hưng | Tech lead | |
| Phú | Data & EDA | |
| Chí Minh | SQ1 & testing | |
| Khúc | Bonus app & slides | |

## Use of AI tools
