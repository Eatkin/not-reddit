import os
import requests
from datetime import datetime as dt
from dataclasses import dataclass
from flask import Flask, jsonify, render_template, request
import feedparser
from bs4 import BeautifulSoup

app = Flask(__name__)

# Cache to store the RSS feed entries
# dict[tuple[str, list[Entry]]]
# str is the dt of the last fetch
CACHE = {}
# Cache timeout in seconds
CACHE_TIMEOUT = 300

@dataclass
class Entry:
    title: str
    post_url: str
    content: str
    subreddit: str
    content_raw: str = None

# Function to parse the RSS feed
def parse_rss(feed_url=".rss", no_cache=False):
    # Need to add reddit to the feed_url if it's not there
    feed_url = feed_url.lstrip('/')
    if "reddit" not in feed_url:
        feed_url = f"https://www.reddit.com/{feed_url}"

    # Check the cache
    if feed_url in CACHE:
        last_fetch_dt, entries = CACHE[feed_url]
        last_fetch_dt = dt.strptime(last_fetch_dt, "%Y-%m-%d %H:%M:%S")
        if (dt.now() - last_fetch_dt).seconds < CACHE_TIMEOUT or no_cache:
            return entries

    print(f"Fetching RSS feed from {feed_url}")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    res = requests.get(feed_url, headers=headers)
    if res.status_code != 200:
        raise Exception(f"Failed to fetch RSS feed. Status code: {res.status_code}")
    feed = feedparser.parse(res.text)

    entries = []
    for entry in feed.entries:
        entry_obj = Entry(
            title=entry.title,
            post_url=entry.link,
            content=entry.content[0].value,
            content_raw=BeautifulSoup(entry.content[0].value, 'html.parser').text.split("submitted by")[0],
            subreddit=entry.tags[0].term if 'tags' in entry else 'Unknown'
        )
        entries.append(entry_obj)

    # Update the cache
    CACHE[feed_url] = (dt.now().strftime("%Y-%m-%d %H:%M:%S"), entries)

    return entries

@app.route('/feed/<path:feed_url>', methods=['GET'])
def home(feed_url=".rss"):
    # Reconstruct the full URL with query parameters
    # Extract query parameters from the request
    query_params = request.args.to_dict()

    if query_params:
        # If there are query parameters, append them to the base URL
        query_string = '&'.join(f"{key}={value}" for key, value in query_params.items())
        full_url = f"{feed_url}?{query_string}"
    else:
        # If no query parameters, use the base URL as is
        full_url = feed_url

    # Fetch the RSS feed using the reconstructed full URL
    entries = parse_rss(full_url)

    entries_list = [{
        'title': entry.title,
        'post_url': entry.post_url,
        'content': entry.content,
        'content_raw': entry.content_raw,
        'subreddit': entry.subreddit
    } for entry in entries]
    return render_template('index.html', entries=entries_list, feed_url=feed_url)

@app.route('/')
def root():
    # Default route to fetch the front page of Reddit
    return home()

@app.route('/<path:feed_url>/<int:post_id>', methods=['GET'])
def get_post_content(feed_url, post_id):
    print(f"Fetching post {post_id} from {feed_url}")
    entries = parse_rss(feed_url, no_cache=True)

    if entries and post_id < len(entries):
        post = entries[post_id]
        return render_template('post_content.html', post=post)
    return jsonify(error="Post not found"), 404
