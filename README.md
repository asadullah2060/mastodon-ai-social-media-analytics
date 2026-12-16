# Mastodon #ai: What Makes a Post Get Favourites?

A data analytics project built on **10,000 public Mastodon posts** about AI. It collects the data from the Mastodon API, cleans it, explores it, scores the tone of posts and replies with VADER, and tests whether favourites can be predicted.

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-notebook-F37626?logo=jupyter&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-data%20analysis-150458?logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-models-F7931E?logo=scikitlearn&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

![Overview of the results: Spearman correlations, sentiment of posts vs replies, feature importance and a word cloud](figures/overview.png)

## The question

On Mastodon, a post's popularity is shown by its favourites (likes). **What decides how many favourites an `#ai` post gets: who posts it, what it says, or how people feel about it?**

## At a glance

| | |
|---|---|
| Posts collected | 10,000 (public `#ai` posts, mostly 9 to 16 December 2026) |
| Posts after cleaning | 9,568 |
| English posts scored for sentiment | 6,634 |
| Replies collected | 1,076 (458 English replies from other people scored) |
| Best model | Random Forest, R² 0.286 on the test split (5-fold average 0.175) |

## Key findings

1. **Favourites are rare.** 84% of the cleaned posts have none, and the average is 0.24.
2. **Who posts matters more than what they post.** Follower count has the strongest Spearman link with favourites (0.322). In the Random Forest, followers is the most important feature by far (0.209, nearly twice the next one). Account features together make up about half of the model's importance (0.505), the content of the post about a third (0.322).
3. **Tone barely matters.** 44.7% of English posts are positive, 28.9% negative and 26.4% neutral. Post sentiment and favourites have almost no link (Spearman r = -0.028, p = 0.025). It is statistically significant only because the sample is large, and it explains under 0.1% of the variation.
4. **Replies are a little more positive than posts** (49.3% positive against 44.7%) and loosely follow the tone of the post (Spearman r = 0.185, p = 0.0162, 168 posts). Reply tone does not predict favourites (r = -0.067, p = 0.386).
5. **Prediction is hard.** The Random Forest cuts the error by about 22% compared with guessing the average (MAE 0.274 against 0.352), but the 5-fold cross-validation average R² is only 0.175. Most of what drives popularity, such as timing and early reshares, is not in the data.
6. **About 3 in 10 posts come from bots.** 29.0% of the cleaned posts are from accounts flagged as bots, and the 10 most active authors write 27.1% of all posts. Automated news feeds such as `ai@eventmonitor.social` (920 posts) dominate the top authors and the most common words.

## Charts

| Favourites are rare | Followers lead the model |
|---|---|
| ![Distribution of favourites](figures/favourites_distribution.png) | ![Feature importance](figures/feature_importance.png) |

| Posts vs replies: sentiment | Predictions vs reality |
|---|---|
| ![Sentiment of posts vs replies](figures/sentiment_posts_vs_replies.png) | ![Random Forest actual vs predicted](figures/actual_vs_predicted.png) |

More charts (correlation heatmaps, outliers before and after, posting hours, hashtags, authors) are in [`figures/`](figures/) and in the notebook.

## How it works

```mermaid
flowchart LR
    A["Mastodon public API<br/>hashtag ai"] --> B["Download<br/>10,000 posts + 1,076 replies"]
    B --> C["Clean<br/>missing values, duplicates, outliers"]
    C --> D["Explore<br/>charts + Pearson and Spearman"]
    D --> E["Sentiment<br/>VADER on posts and replies"]
    E --> F["Predict favourites<br/>Linear Regression, Random Forest"]
```

- **Collect.** The public hashtag feed is read 40 posts at a time, moving back in time with `max_id`, with a pause between requests and a wait when the server says "too many requests". Replies are downloaded for the 300 posts with the most replies. No login or API key is needed.
- **Clean.** HTML is turned into plain text, missing values are filled, duplicate ids are checked, and posts above the 95th percentile of favourites (more than 3) are removed as outliers. The usual IQR rule would remove too many rows because most posts have 0 favourites.
- **Explore.** Charts and Pearson and Spearman correlations with p-values. Spearman is the more reliable one here because the counts are very skewed.
- **Sentiment.** [VADER](https://github.com/cjhutto/vaderSentiment) scores each English post and reply from -1 to +1 (at least 0.05 is positive, at most -0.05 is negative). Replies written by the post's own author are removed first, because they continue the author's thread and are not a reaction from other people.
- **Predict.** Linear Regression and Random Forest predict log(favourites + 1) from things known when a post is made (reblogs and replies are not inputs, because they happen afterwards). A "guess the average" baseline and 5-fold cross-validation show whether the models really learn anything.

### Model results

| Model | R² | Error (MAE) |
|---|---|---|
| Baseline (guess the average) | 0 | 0.352 |
| Linear Regression | 0.122 | 0.323 |
| Random Forest | 0.286 | 0.274 |

The 5-fold cross-validation R² for the Random Forest is -0.045, 0.274, 0.283, 0.327 and 0.039 (average 0.175). One split is worse than guessing the average, so the 0.286 above is probably on the optimistic side. The same inputs predict reblogs (R² 0.354) better than favourites, and replies (R² 0.096) much worse.

## Repository structure

```
.
├── README.md
├── Social_Media_Mastodon_AI_Analysis_with_Reply_Sentiment.ipynb   full analysis, with outputs
├── mastodon_posts_clean.csv                                       cleaned posts (9,568 rows)
├── mastodon_replies.csv                                           replies (1,076 rows)
├── src/
│   └── collect_mastodon_posts.py                                  download the data without Jupyter
├── docs/
│   └── data_dictionary.md                                         every column explained
├── figures/                                                       charts used in this README
├── requirements.txt
└── LICENSE
```

## Run it yourself

```bash
git clone https://github.com/YOUR-USERNAME/mastodon-ai-social-media-analytics.git
cd mastodon-ai-social-media-analytics
pip install -r requirements.txt
jupyter lab
```

Open the notebook and run the cells from top to bottom. The notebook was developed with Python 3.14. The saved outputs are already in the file, so you can read the results without running anything.

- **Running the notebook downloads new data.** The `#ai` feed always returns the newest posts, so your numbers will differ slightly from the ones above. The download takes several minutes because the code pauses between requests. The CSV files in this repository are the data behind the results shown here.
- **Only want the data?** Run `python src/collect_mastodon_posts.py`. It creates `mastodon_posts.csv` and `mastodon_replies.csv` in the current folder. Change the settings at the top of the script to use another hashtag or server.

## Data and ethics

All data comes from public posts on the Mastodon API. The CSV files contain public account handles and post text, and a few posts (about 20) contain what look like email addresses that their authors made public. Please use the data for study only, and do not use it to identify or contact individuals. If you wrote a post in this dataset and want it removed, open an issue.

Every column is described in [`docs/data_dictionary.md`](docs/data_dictionary.md).

## Known data quirks

- **Two backdated posts.** 9,564 of the 9,568 posts were created between 9 and 16 December 2026. Two were created on 8 December, and two blog-feed posts carry old dates (21 November 2026 and 1 January 2024). They stretch the time axis of the "average sentiment over time" chart and the "post age vs favourites" scatter plot in the notebook, and `age_hours` reaches 25,934 for one post.
- **The weekday chart is lopsided.** The data covers two Wednesdays (9 and 16 December), so Wednesday looks busiest. This reflects the date range, not a real weekly pattern.
- **Bots.** 29.0% of posts come from bot-flagged accounts, and they average 0.15 favourites against 0.28 for other accounts (calculated from the CSV).
- **Language.** About 16% of the posts have no language tag. Only the 69.3% tagged as English were scored for sentiment.
- **Account age.** Four posts have a small negative `account_age_days` (minimum -10).

## Limitations

- One topic (`#ai`), one server (mastodon.social), about one week of data, and a hashtag feed instead of full-text search.
- Mastodon has no public view counts, so favourites, reblogs and replies are the popularity measures.
- Removing the top 5% of posts removed the viral ones (the most-favourited post had 1,094 favourites).
- VADER only works well on English and can misread sarcasm and news headlines.
- Reply results come from English replies to the 300 posts with the most replies, and the post-versus-reply comparison uses only 168 posts, so they are not a random sample.
- The results show association, not cause. Random Forest importance scores also tend to favour features with many different values.

## Tools

Python, pandas, NumPy, matplotlib, seaborn, SciPy, scikit-learn, VADER (`vaderSentiment`), WordCloud, Jupyter Lab.

## Author

Asad Ullah

Released under the [MIT License](LICENSE). The post and reply text in the data files was written by other people and stays theirs.
