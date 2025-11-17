import json

def load_tweets(archive_path):
    with open(archive_path, 'r', encoding='utf-8') as f:
        # X archive tweets.json starts with 'window.YTD.tweets.part0 = ' sometimes; strip if needed
        data = f.read().strip()
        if data.startswith('window.YTD'):
            data = data.split('=', 1)[1].strip()
        tweets = json.loads(data)
    return tweets  # List of dicts with 'tweet' key usually

def get_tweet_url(username, tweet_id):
    return f"https://x.com/{username}/status/{tweet_id}"