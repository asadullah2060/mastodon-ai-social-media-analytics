"""
Download public Mastodon posts for one hashtag, then download the replies
to the posts that have the most replies.

It does the same job as the download cells in the notebook, so you can
collect fresh data without opening Jupyter.

Run it from the project folder:
    python src/collect_mastodon_posts.py

It creates two files in the current folder:
    mastodon_posts.csv    (the posts)
    mastodon_replies.csv  (the replies)

No login or API key is needed, because only public data is read.
"""

import html
import re
import time

import pandas as pd
import requests

# ---------- Settings (change these if you want) ----------
SERVER = "https://mastodon.social"
TAG = "ai"
TOTAL_POSTS = 10000      # how many posts to download
REPLY_POSTS = 300        # download replies for this many posts (the ones with the most replies)
MAX_RETRIES = 5          # how many times to retry after a rate-limit (429) answer


def clean_html(text):
    """Turn the HTML of a post into plain text."""
    text = str(text)
    text = re.sub(r"</p>|<br\s*/?>", " ", text)      # paragraph / line breaks -> space
    text = re.sub(r"<[^>]+>", "", text)               # remove all other HTML tags
    text = html.unescape(text)                        # &amp; -> &
    text = re.sub(r"https?://\S+", " ", text)         # remove links
    text = (text.replace("\u2019", "'").replace("\u2018", "'")
                .replace("\u201c", '"').replace("\u201d", '"')
                .replace("\u2014", "-").replace("\u2013", "-"))
    text = re.sub(r"\b(Source|Link):", " ", text)     # leftover labels
    text = re.sub(r"[^\w\s.,!?'\"@:;()%$&/+\-]", " ", text)  # emojis, #, other symbols
    text = re.sub(r"\s+", " ", text)                  # extra spaces
    return text.strip()


def get_json(url, params=None):
    """Download one page. Wait and retry if Mastodon says 'too many requests'."""
    for attempt in range(MAX_RETRIES):
        response = requests.get(url, params=params, timeout=30)
        if response.status_code == 429:
            print("Rate limit hit. Waiting 60 seconds...")
            time.sleep(60)
            continue
        if response.status_code != 200:
            print("Problem:", response.status_code, "for", url)
            return None
        return response.json()
    print("Gave up after", MAX_RETRIES, "rate-limit answers for", url)
    return None


def download_posts():
    """Download posts for the hashtag, newest first, 40 at a time."""
    url = SERVER + "/api/v1/timelines/tag/" + TAG
    posts = []
    max_id = None

    print("Downloading tag:", TAG)
    while len(posts) < TOTAL_POSTS:
        params = {"limit": 40}
        if max_id is not None:
            params["max_id"] = max_id        # only posts older than this id

        data = get_json(url, params)
        if not data:                         # None (problem) or empty list (no more posts)
            print("Stopping. No more data to download.")
            break

        for p in data:
            posts.append({
                "id": p["id"],
                "search_tag": TAG,
                "created_at": p["created_at"],
                "content": p["content"],
                "language": p["language"],
                "author": p["account"]["acct"],
                "is_bot": p["account"]["bot"],
                "account_created": p["account"]["created_at"],
                "followers": p["account"]["followers_count"],
                "following": p["account"]["following_count"],
                "author_posts": p["account"]["statuses_count"],
                "replies": p["replies_count"],
                "reblogs": p["reblogs_count"],
                "favourites": p["favourites_count"],
                "has_media": len(p["media_attachments"]) > 0,
                "has_link": p["card"] is not None,
                "mentions_count": len(p["mentions"]),
                "tags": ", ".join([t["name"] for t in p["tags"]]),
                "url": p["url"],
            })

        max_id = data[-1]["id"]
        print("Collected so far:", len(posts))
        time.sleep(1)                        # be polite to the server

    df = pd.DataFrame(posts).drop_duplicates(subset="id")
    df["text"] = df["content"].apply(clean_html)
    return df


def download_replies(df):
    """Download the replies for the posts that have the most replies."""
    has_replies = df[df["replies"] > 0].sort_values("replies", ascending=False)
    print("Posts with at least 1 reply:", len(has_replies))
    has_replies = has_replies.head(REPLY_POSTS)

    reply_rows = []
    for post_id in has_replies["id"]:
        data = get_json(SERVER + "/api/v1/statuses/" + str(post_id) + "/context")
        if data:
            for reply in data["descendants"]:
                reply_rows.append({
                    "post_id": post_id,
                    "reply_id": reply["id"],
                    "reply_to": reply["in_reply_to_id"],
                    "created_at": reply["created_at"],
                    "reply": clean_html(reply["content"]),
                    "author": reply["account"]["acct"],
                    "language": reply["language"],
                    "favourites": reply["favourites_count"],
                })
        time.sleep(1.2)

    replies_df = pd.DataFrame(reply_rows)
    if len(replies_df) > 0:
        replies_df = replies_df.drop_duplicates(subset="reply_id")
    return replies_df


if __name__ == "__main__":
    posts_df = download_posts()
    posts_df.to_csv("mastodon_posts.csv", index=False, encoding="utf-8-sig")
    print("Saved mastodon_posts.csv", posts_df.shape)

    replies_df = download_replies(posts_df)
    replies_df.to_csv("mastodon_replies.csv", index=False, encoding="utf-8-sig")
    print("Saved mastodon_replies.csv", replies_df.shape)
