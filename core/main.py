import csv
import json
from tweet_parser import load_tweets, get_tweet_url

def main():
    # Load config
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    archive_path = config['archive_path']
    # Assume username from archive or hardcode for now; in real, parse from archive
    username = 'your_username_here'  # TODO: Extract from archive
    
    tweets = load_tweets(archive_path)
    
    # Placeholder: Flag all for now; we'll add Gemini evaluation
    flagged = []
    for tweet in tweets:
        tweet_obj = tweet.get('tweet', tweet)  # Handle nested structure
        tweet_id = tweet_obj['id_str']
        url = get_tweet_url(username, tweet_id)
        flagged.append({'tweet_url': url, 'deleted': False})
    
    # Write CSV
    with open('output.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['tweet_url', 'deleted'])
        writer.writeheader()
        writer.writerows(flagged)

if __name__ == '__main__':
    main()