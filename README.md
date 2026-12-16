# Simplified Chinese support and reach on Steam

DATA2010 Data Science Programming, final project.

- **Question:** should a Steam game support Simplified Chinese, for which genres, and when?
- **Data:** two snapshots of the Steam catalogue (2024-01-11 and 2026-06-20).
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
- `data/raw/games_2026.csv` is only a few lines (not ~400 MB) → run `git lfs pull` in the project folder.
- `ModuleNotFoundError` → the kernel is not the Python of step 5 → choose it again (step 7).
- Project already cloned before → get the latest version with `git pull`.

**How to read the notebook**
- The steps have the same numbers as in this file (for example 3.1.4 or 4.1.2).
- The comments above each block of code explain what the block does and why it is needed.

---

# II. Data science life cycle

## 1. Business understanding

Chinese-speaking players are one of the largest groups on Steam, but a translation costs a studio money and time. We want to help a studio decide whether that cost is worth it.

**Main question:** should a Steam game support Simplified Chinese, for which genres, and when?

| | Question |
|---|---|
| SQ1 | How much larger is the reach of games with Simplified Chinese, and in which genres? |
| SQ2 | Does adding Simplified Chinese after launch still increase reach, and in which genres? |
| SQ3 | For each genre: translate at launch, later, or not a priority? |

Because Steam does not publish sales, we measure **reach** by the number of reviews a game has.

## 2. Data collection

We use the Steam Games Dataset by FronkonGames (Hugging Face `FronkonGames/steam-games-dataset`, MIT license), which has one row per game. SQ2 wants to know how many % more reviews games get after adding Chinese, compared to games of the same genre that did not add it. So we need the languages and the number of reviews of every game at two dates, before (January 2024) and after (June 2026). Both are saved in `data/raw/`, because the online dataset keeps being updated and our results must stay the same on every run. Details are in [data/README.md](data/README.md).

| | 2024 snapshot | 2026 snapshot |
|---|---|---|
| File | `games_2024.csv` | `games_2026.csv` |
| Date | 2024-01-11 | 2026-06-20 |
| Commit | `aefdeb1ff1a739b92ac5338682cc2610a0328505` | `52ba62abfa707a2fa31f4d147c2777a9d9fbd2da` |
| Raw rows | 85,103 | 125,855 |
| Used for | SQ2 | SQ1, SQ2 |

## 3. Data processing

### 3.1 Clean the data

Both snapshots are cleaned in the same way. Otherwise, a difference between 2024 and 2026 could come from our cleaning and not from the games.

**Problems in the raw data and how we fixed them**

| Problem | Why it matters | What we did |
|---|---|---|
| Two column names in the 2026 file are stuck together (`DiscountDLC count`). | Every later column gets the wrong name. | We split the name back into two before reading the file. |
| Steam had a sale when the 2026 snapshot was taken. | A $25 game at -70% looks like a $7 game. | We computed the normal price from the sale price and the discount. |
| Language and tag cells contain leftovers of the store page, such as `[b]`. | "English[b][/b]" and "English" count as two languages. | We removed the leftovers. |
| Steam renamed "Portuguese" to "Portuguese - Portugal". | Games look as if they added a new language after 2024. | We use the new name in both snapshots. |
| 2,009 games in 2026 list 100 or more languages. | They most likely ticked every language on Steam without translating, so they would wrongly count as "with Chinese". | We removed them. The limit is 100 because very few games (74) list between 40 and 99. |

**What we added to each game**

- **Reach:** the number of positive and negative reviews together.
- **Simplified Chinese:** whether the game supports it.
- **Genre:** Steam lets players vote for tags, so we take the most voted tag that is a genre. The genre names come from Steam's own labels. We kept the labels that appear on at least 2% of the games, and left out Indie, Early Access and Free to Play because they do not describe a type of gameplay.
- **Price, release year and number of other languages:** each is cut into a few ranges, so that we can compare games that are similar in these three things.

**Which games we removed**

| Step | Why | Games left in 2026 |
|---|---|---:|
| All games | | 125,855 |
| Remove games made for China first | Chinese is their original language, so it is not a translation. | 121,228 |
| Remove Early Access games | They are still unfinished. | 110,107 |
| Keep games with 10 or more reviews | With fewer, two or three extra reviews already look like a big difference. | 50,160 |
| Keep games at least 1 year old | Newer games have not had time to collect reviews. | 49,838 |
| Keep games with a genre | Without one, we do not know which games to compare them with. | 48,371 |
| Remove games that list 100 or more languages | This is most likely not a real translation. | 47,932 |
| Remove games with only Traditional Chinese | They are neither "with" nor "without" Chinese: Chinese players can read them, but they have no Simplified Chinese. | 47,164 |

**How we found the games made for China first.** No column says where a game was made, so we use two rules. A game is removed if it has Chinese text but no English text, or if every developer has a name in Chinese characters. Japanese names also use Chinese characters, so a name that contains kana (letters only Japanese uses) does not count. We did not write a list of Chinese studios by hand, because we could not check it against 125,000 games.

**Very popular games stay in the data.** Some games have millions of reviews. These games are really that popular and the numbers are not errors, so we did not remove them or change their numbers. To stop them from distorting the results, we compare medians and not means.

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
| `n_other_langs_bin` | range of other languages: 0, 1-4, 5+ |
| `has_zh` | 1 = supports Simplified Chinese, 0 = no Chinese at all |
| `total_reviews` | positive + negative reviews (= reach) |
| `months_since_release` | months from the release to 2026-06-20 |
| `reviews_per_month` | total_reviews / months_since_release |

**First 3 rows**

| app_id | name | genre_group | release_year | year_band | price | price_tier | n_other_langs | n_other_langs_bin | has_zh | total_reviews | months_since_release | reviews_per_month |
|---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | Counter-Strike | Action | 2000 | <=2017 | 9.95 | $5-10 | 5 | 5+ | 1 | 250245 | 307.6 | 813.540312 |
| 20 | Team Fortress Classic | Action | 1999 | <=2017 | 4.96 | <$5 | 6 | 5+ | 1 | 8738 | 326.6 | 26.754440 |
| 30 | Day of Defeat | Action | 2003 | <=2017 | 4.96 | <$5 | 4 | 1-4 | 0 | 7102 | 277.7 | 25.574361 |

### 3.2 Build the SQ2 panel

Most games keep collecting reviews over time with or without Chinese, so growth alone does not show that Chinese helped. We therefore follow the same games from 2024 to 2026, and compare the games that added Simplified Chinese with the games that did not.

1. We start with the cleaned 2024 games that had no Chinese yet, because only these games can add it.
2. We find the same games in the 2026 snapshot. Their price, genre, year and number of languages are taken from 2024, because we want to describe each game before it added Chinese.
3. We remove games that list 100 or more languages in 2026, for the same reason as in 3.1. We also remove games with 0 reviews in 2026: they had at least 10 in 2024, so they were most likely taken off Steam.
4. We compare the language lists of the two years to see which languages each game added. Studios often add Chinese together with other languages, so we also count those. This lets SQ2 compare games that added a similar number of languages.
5. We compute the growth of each game in percent, because 100 new reviews are a lot for a small game and almost nothing for a game with a million reviews.
6. We also compute the new reviews per month between the two dates, because the reviews a game already had in 2024 cannot come from a language it added later.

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
| `n_other_langs_added_bin` | number of other languages added between the two snapshots: 0, 1-4, 5+ |

**First 3 rows**

| app_id | name | genre_group | year_band | price_tier | n_other_langs_bin | reviews_before_add_chinese | reviews_after_add_chinese | growth | new_reviews_per_month | added_zh | n_other_langs_added_bin |
|---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 30 | Day of Defeat | Action | <=2017 | <$5 | 1-4 | 5745 | 7102 | 0.236205 | 46.356552 | 0 | 0 |
| 50 | Half-Life: Opposing Force | Action | <=2017 | <$5 | 1-4 | 15051 | 25561 | 0.698292 | 359.032688 | 0 | 0 |
| 130 | Half-Life: Blue Shift | Action | <=2017 | <$5 | 1-4 | 11221 | 18794 | 0.674895 | 258.701669 | 0 | 0 |

### 3.3 Save the tables

Both tables are saved in `outputs/tables/` as csv, so that sections 4 and 5 can start from them without cleaning the raw data again.

## 4. Data analysis / EDA

Before building a model, we looked at how the data is distributed and at the raw differences between games with and without Chinese. The observations are written under each output in the notebook, and the figures are in `outputs/eda/`.

| Step | What we did | What we found |
|---|---|---|
| 4.1.1 | We counted the games with and without Chinese in each genre, to see whether both sides are large enough to compare. | 31% of the games support Chinese. Massively Multiplayer, Sports and Racing have fewer than 1,000 games each, so their results are less certain. |
| 4.1.2 | We drew a histogram of the reviews per game, once on the normal scale and once on a log scale. | The median game has 62 reviews but the mean is 2,806, because a few very popular games pull the mean up. We therefore use medians or a log scale. |
| 4.1.3 | We computed the share of games with Chinese by release year, price and number of other languages. | Games with Chinese are newer, more expensive and translated into more languages. SQ1 must therefore compare games that are similar in these three things. |
| 4.1.4 | We compared the median reviews of games with and without Chinese, for all games and in each genre. | Games with Chinese have more reviews in all nine genres (158 against 45 overall). Part of this gap may come from the differences found in 4.1.3. |
| 4.2.1 | We counted how many games added Chinese, by genre and by number of other languages added. | 321 games added Chinese, and 275 of them added other languages at the same time. Only six genres have 30 or more such games. |
| 4.2.2 | We compared the median growth of games that added Chinese and games that did not, among games that added a similar number of other languages. | Games that added Chinese grew more when they added 0 or 1-4 other languages (59% against 18%, and 76% against 43%), but less when they added 5 or more (53% against 71%). |

## 5. Data modelling

In section 4, games with Chinese had 251% more reviews, but they are also newer, more expensive and translated into more languages, so the comparison was not fair. Here we use **linear regression**, because it can compare games that are similar in those things and tell us how many % more reviews go with Chinese alone.

SQ1 looks at a game since its release, while SQ2 only looks at the 29 months between the two snapshots, so their numbers of reviews cannot be compared directly. We therefore measure both in **reviews per month**: SQ1 uses all reviews divided by the months since release, and SQ2 uses only the new reviews divided by the months between the two dates. In SQ2, we leave out 2,422 games without any new review, of which only 2 added Chinese.

For SQ1 and SQ2, the notebook follows the same four steps:

1. **Train/test split:** 80% of the games are used to train the model and 20% are kept aside to test it.
2. **Train:** one model for all genres, and one model for each genre. SQ2 also has one model for what a game added (only Chinese, Chinese with other languages, or other languages without Chinese), because studios often add Chinese together with other languages.
3. **Evaluate:** the models predict the reviews of the test games, which they have never seen, and the predictions are compared with the real reviews. The total models passed for both questions. For SQ1, the models of Massively Multiplayer and Sports did not pass, because they predict new games much worse than the training games.
4. **Conclusion:** the trained models tell how many % more reviews per month go with Chinese.

| | What we compare | What we keep similar |
|---|---|---|
| SQ1 | games with and without Chinese | genre, release year, price, number of other languages |
| SQ2 | games that added and did not add Chinese after 2024 | the same as SQ1, plus the reviews in 2024 and the number of other languages added |
| SQ3 | the SQ1 and SQ2 results of each genre | no new model |

For SQ1 and SQ2 we first compute one result for all games (total), and then one result per genre. In SQ2, we also compare what a game added, to see whether the extra reviews go with Chinese or with the other languages. SQ3 then puts SQ1 and SQ2 next to each other.

**Notice:** The conclusions below should not be applied to Racing, Sports and Massively Multiplayer games, because each of these genres has fewer than 1,000 games and at most 8 games that added Chinese, so a few popular games can change the result. For example, Racing games with Chinese get 50% more reviews per month than similar games without it, but only 25% more when the 10 most popular ones are left out.

### SQ1: How much larger is the reach of games with Simplified Chinese, and in which genres?

**What we did.** We compared games with Chinese to similar games without it, first for all genres and then for each genre.

The table below shows how many reviews per month a game with Chinese gets when a similar game without it gets 10.

| Genre | Without Chinese | With Chinese | Difference |
|---|---:|---:|---:|
| **All genres** | 10 | **21** | +107% |
| Casual | 10 | 25 | +151% |
| Strategy | 10 | 25 | +146% |
| Simulation | 10 | 23 | +129% |
| RPG | 10 | 23 | +128% |
| Adventure | 10 | 22 | +117% |
| Action | 10 | 15 | +52% |

**What it shows.** Games with Chinese get about twice as many reviews per month. The difference is largest in Casual and Strategy and smallest in Action. Racing, Sports and Massively Multiplayer are not in the table, because they have too few games for a clear result.

### SQ2: Does adding Simplified Chinese after launch still increase reach, and in which genres?

**What we did.** We took games that had no Chinese in January 2024 and compared those that added it by June 2026 with similar games that did not. We only counted the new reviews between these two dates. Games that added Chinese got **33% more** new reviews per month, about 13 instead of 10.

Most of these games added other languages at the same time, so we also checked which combination goes with the most reviews. The table below shows the new reviews per month of each combination when a similar game that added no language gets 10.

| Other languages added | With Chinese | Without Chinese |
|---|---:|---:|
| 0 | 16 | 10 |
| 1-4 | **24** | 17 |
| 5 or more | 23 | 23 |

**What it shows.** Adding Chinese together with 1-4 other languages goes with more reviews than adding only Chinese (24 against 16) or the same number of languages without Chinese (24 against 17). Adding 5 or more languages brings no further gain. Therefore, a studio with a small translation budget can choose Chinese and a few other languages instead of translating into many.

Each genre has too few games that added Chinese to say where it works best, so we only use the genre results together with SQ1 below.

### SQ3: For each genre, should a studio translate at launch, later, or not as a priority?

**What we did.** We put the results of SQ1 and SQ2 next to each other. If having Chinese is better than adding it later even in the worst case, the advice to translate at launch is strongest.

The table below shows how many % more reviews per month games with Chinese get (SQ1), how many % more games get after adding it later (SQ2), and our advice.

| Genre | SQ1: with Chinese | SQ2: added later | Advice |
|---|---:|---:|---|
| Casual | +151% | +22% | translate at launch (strongest case) |
| Strategy | +146% | +12% | translate at launch (strongest case) |
| Simulation | +129% | -26%* | translate at launch (strongest case) |
| RPG | +128% | +73% | translate at launch, later may also help |
| Adventure | +117% | +58% | translate at launch, later may also help |
| Action | +52% | +29% | translate at launch, later may also help |
| Racing, Sports, Massively Multiplayer | unclear | too few games | not enough data |

\* A negative % means fewer new reviews than similar games. Here it comes from a few unusual games in a small comparison group, so it does not mean that players avoid games with Chinese.

**What it shows.** In Casual, Strategy and Simulation, games with Chinese are clearly ahead of games that added it later. In RPG, Adventure and Action, adding it later may come close, but these SQ2 numbers are based on few games and only show a direction.

### Answer to the main question

A developer should include Simplified Chinese in the launch budget, especially for Casual, Strategy and Simulation games. A studio whose game is already out can still add it, best together with 1-4 other languages. Our results show that Chinese goes with more reviews, but they do not prove that it is the cause.

## 6. Model deployment

---

## Limitations

The section numbers are those of the notebook, where each limitation is written under the step it belongs to.

| Section | Issue |
|---|---|
| 3.1.3 | Because Steam does not publish sales or the language of each player, reach is measured with all reviews, so it is unknown how many of them come from Chinese players. |
| 3.1.4 | Because Chinese studios are found by their languages and developer names, a studio with an English name and an English release (e.g. Black Myth: Wukong) is still counted as a translated game. |
| 3.2.1 | Because there are only two snapshots, the exact day a game added Chinese is unknown, so part of its growth may have happened before the translation. |
| 4.2.1 | Because only 321 games added Chinese after January 2024, the SQ2 results are less certain than the SQ1 results, and SQ2 has no result for Racing, Sports and Massively Multiplayer. |
| 5.1.4A | Because the data has no marketing budget, studio size or game quality, games with Chinese may also be better funded or better made, so the result shows that Chinese goes with more reviews and cannot show that it causes them. |
| 5.1.4B | Because Massively Multiplayer, Sports and Racing have fewer than 1,000 games each, a few popular games can change their results, so SQ1 stays "not sure" for these three genres. |
| 5.2.1 | Because games without any new review since January 2024 are left out, the SQ2 results only apply to games that people still review. |
| 5.2.4B | Because studios that add several languages may also invest more in updates and promotion, these gains go with the languages but may partly come from that effort. There are also too few games to repeat this comparison per genre (3 to 32 training games with Chinese in each group). |
| 5.2.4C | Because each genre has only 26 to 60 training games that added Chinese, the ranges are wide and the "yes" of Adventure changes with the games used, so SQ2 cannot tell which genre gains the most. |
| 5.2 | Because a game usually gets many reviews around its release, SQ1 (since release) includes this period and SQ2 (January 2024 to June 2026) mostly does not, so the two results are still not fully comparable per month. Both show that reviews go with Chinese, without proving that Chinese is the cause. |
| 5.3 | Because the 2026 data shows that a game has Chinese but not since when, some games in SQ1 may have added it after launch, so "translate at launch" is a conclusion drawn from comparing SQ1 with SQ2. The data also has no translation costs, so a studio still has to compare the advice with the price of its own translation. |

## Team and contributions

| Member | Role | Main contributions |
|---|---|---|
| Khanh Phung | Leader | |
| Hưng | Tech lead | |
| Phú | Data & EDA | |
| Chí Minh | SQ1 & testing | |
| Khúc | Bonus app & slides | |

## Use of AI tools
