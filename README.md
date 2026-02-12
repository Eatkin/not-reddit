# Not Reddit

Do you want to browse Reddit without having to visit Reddit?

Well good news, everyone! Reddit has RSS feed support which we can use to get the latest posts, including RSS feeds for your own Reddit account!

Simply set the environment variable `REDDIT_RSS_URL` to an RSS feed URL of your choice, e.g.:

```bash
export REDDIT_RSS_URL="https://www.reddit.com/r/learnprogramming/.rss"
```

Make sure you have a venv and requirements set up:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Then run the app with Flask:

```bash
flask run
```

Now your very own Reddit feed is available at `http://localhost:5000/`! Finally, we can browse Reddit without having to visit Reddit!