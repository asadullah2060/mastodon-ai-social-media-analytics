# Data dictionary

Two CSV files are included. Both come from the public Mastodon API (mastodon.social, hashtag `ai`). Counts such as favourites and followers are the values at the moment of download.

## `mastodon_posts_clean.csv` (9,568 rows, 31 columns)

The cleaned posts used for the analysis. Cleaning steps: missing values filled, duplicate ids checked (none found), and posts above the 95th percentile of favourites (more than 3) removed.

| Column | Type | Description |
|---|---|---|
| `id` | integer | Mastodon post id |
| `search_tag` | text | The hashtag that was searched (`ai`) |
| `created_at` | datetime (UTC) | When the post was created |
| `language` | text | Language tag set by the posting server. `unknown` when the post has no tag |
| `author` | text | Account handle (`user@server`) |
| `is_bot` | 0 / 1 | 1 if the account is flagged as a bot |
| `followers` | integer | Number of followers of the author |
| `following` | integer | Number of accounts the author follows |
| `author_posts` | integer | Total number of posts by the author |
| `replies` | integer | Number of replies to the post |
| `reblogs` | integer | Number of reblogs (boosts) of the post |
| `favourites` | integer | Number of favourites (likes) of the post. Main target of the analysis |
| `has_media` | 0 / 1 | 1 if the post has an image, video or other attachment |
| `has_link` | 0 / 1 | 1 if the post has a link preview card |
| `mentions_count` | integer | Number of accounts mentioned in the post |
| `tags` | text | Hashtags on the post, separated by commas |
| `text` | text | Post text with HTML, links, emoji and symbols removed |
| `hour` | integer | Hour of the day (0 to 23, UTC) when the post was created |
| `weekday` | text | Day of the week of the post |
| `day` | date | Date of the post |
| `account_age_days` | integer | Days between the account's creation date and the post. Four posts have small negative values (minimum -10) |
| `age_hours` | float | Hours between the post and the newest post in the dataset |
| `text_length` | integer | Number of characters in `text` |
| `word_count` | integer | Number of words in `text` |
| `tag_count` | integer | Number of hashtags on the post |
| `log_followers` | float | log(followers + 1) |
| `log_favourites` | float | log(favourites + 1). The value the models predict |
| `log_reblogs` | float | log(reblogs + 1) |
| `log_replies` | float | log(replies + 1) |
| `post_time` | text | Time of the post (HH:MM:SS, UTC) |
| `month` | text | Month name of the post |

## `mastodon_replies.csv` (1,076 rows, 8 columns)

Replies to the 300 posts with the most replies. The file holds every reply that was downloaded, including replies written by the post's own author. The notebook removes those (405 replies), plus empty replies, before it scores sentiment.

| Column | Type | Description |
|---|---|---|
| `post_id` | integer | `id` of the post the reply was downloaded for (matches `id` in the posts file) |
| `reply_id` | integer | Mastodon id of the reply |
| `reply_to` | integer | Id of the post or reply this reply answers |
| `created_at` | datetime (UTC) | When the reply was created |
| `reply` | text | Reply text with HTML, links, emoji and symbols removed |
| `author` | text | Account handle of the person who replied |
| `language` | text | Language tag of the reply. Empty when the server gave none |
| `favourites` | integer | Number of favourites of the reply |
