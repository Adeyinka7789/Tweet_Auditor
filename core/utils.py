import json
import zipfile
import os
from glob import glob
from google.generativeai import GenerativeModel, configure
import openai
import tweepy
from django.conf import settings
import time
import logging

logger = logging.getLogger(__name__)

def extract_archive(archive_path):
    """Extracts the Twitter archive zip and returns the extraction directory."""
    extract_dir = archive_path.replace('.zip', '')
    os.makedirs(extract_dir, exist_ok=True)
    with zipfile.ZipFile(archive_path, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)
    return extract_dir

def load_tweets(extract_dir):
    """Loads original tweets + replies + retweets from modern X archives"""
    data_dir = os.path.join(extract_dir, 'data')
    all_items = []
    
    # 1. Original tweets
    for pattern in ['tweet*.js', 'tweets*.js']:
        for path in sorted(glob(os.path.join(data_dir, pattern))):
            all_items.extend(_load_js_file(path))
    
    # 2. Replies
    for path in sorted(glob(os.path.join(data_dir, 'reply*.js'))):
        all_items.extend(_load_js_file(path))
    
    # 3. Retweets
    for path in sorted(glob(os.path.join(data_dir, 'retweet*.js'))):
        all_items.extend(_load_js_file(path))
    
    return all_items

def _load_js_file(path):
    """Helper to load and normalize any .js data file"""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = f.read().strip()
            if data.startswith('window.YTD'):
                data = data.split('=', 1)[1].strip()
            items = json.loads(data)
            normalized = []
            for item in items:
                tweet = item.get('tweet') or item.get('reply') or item.get('retweet') or item
                normalized.append(tweet)
            return normalized
    except Exception as e:
        logger.error(f"Error loading file {path}: {e}")
        return []

def get_tweet_url(username, tweet_id):
    """Generates the X (Twitter) URL for a given tweet."""
    return f"https://x.com/{username}/status/{tweet_id}"

def get_username_from_archive(extract_dir):
    """Tries to extract the username from the account.js file in the archive."""
    account_path = os.path.join(extract_dir, 'data', 'account.js')
    if not os.path.exists(account_path):
        return None
    try:
        with open(account_path, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if content.startswith('window.YTD'):
                content = content.split('=', 1)[1].strip()
            data = json.loads(content)
            return data[0]['account']['username']
    except Exception as e:
        logger.error(f"Error extracting username: {e}")
        return None

def evaluate_batch_with_openai(batch_tweets, criteria, api_key):
    """Evaluate tweets using OpenAI API - more reliable than Gemini free tier"""
    if not api_key:
        logger.error("No OpenAI API key provided")
        return _get_fallback_results(len(batch_tweets), "No OpenAI API key provided")
    
    try:
        client = openai.OpenAI(api_key=api_key)
        
        prompt = _build_evaluation_prompt(batch_tweets, criteria)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # Cheapest and most reliable
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,  # Low temperature for consistent results
            max_tokens=1000   # Enough for batch responses
        )
        
        raw_response = response.choices[0].message.content.strip()
        logger.info(f"✅ OpenAI analysis successful")
        logger.debug(f"OpenAI raw response: {raw_response}")
        
        results = _parse_gemini_response(raw_response, len(batch_tweets))
        
        if results and len(results) == len(batch_tweets):
            return results
        else:
            logger.warning("Invalid response format from OpenAI")
            return _get_fallback_results(len(batch_tweets), "Invalid OpenAI response format")
            
    except Exception as e:
        logger.error(f"OpenAI API error: {e}")
        return _get_fallback_results(len(batch_tweets), f"OpenAI error: {e}")

def evaluate_batch_with_gemini(batch_tweets, criteria, api_key, max_retries=2):
    """Evaluates a batch of tweets using the Gemini API with models that might have quota"""
    
    if not api_key:
        logger.error("No Gemini API key provided")
        return _get_fallback_results(len(batch_tweets), "No API key provided")
    
    # Configure Gemini
    configure(api_key=api_key)
    
    # UPDATED: Models that might still have free quota
    available_models = [
        'gemini-1.5-flash',           # Older version might have quota
        'gemini-1.5-pro',             # Older version might have quota
        'gemini-2.0-flash',           # Newer but might have different quota
        'gemini-2.0-flash-lite',      # Lite version
        'gemini-flash-latest',        # Latest flash
        'gemini-pro-latest',          # Latest pro
        'gemini-2.0-flash-001',       # Specific version
    ]
    
    for model_name in available_models:
        for attempt in range(max_retries):
            try:
                logger.info(f"Trying model: {model_name} (attempt {attempt + 1})")
                model = GenerativeModel(model_name)
                
                prompt = _build_evaluation_prompt(batch_tweets, criteria)
                
                response = model.generate_content(prompt)
                raw_response = response.text.strip()
                
                logger.info(f"✅ Success with model: {model_name}")
                logger.debug(f"Raw response: {raw_response}")
                
                results = _parse_gemini_response(raw_response, len(batch_tweets))
                
                if results and len(results) == len(batch_tweets):
                    logger.info(f"Successfully used model: {model_name}")
                    return results
                else:
                    logger.warning(f"Invalid response format from {model_name}")
                    
            except Exception as e:
                error_msg = str(e)
                logger.error(f"Model {model_name} failed on attempt {attempt + 1}: {error_msg}")
                
                # Check if it's a quota error - skip to next model
                if "quota" in error_msg.lower() or "429" in error_msg or "exceeded" in error_msg.lower():
                    logger.info(f"Quota exceeded for {model_name}, trying next model...")
                    break  # Break retry loop and try next model
                
                # If it's a model not found error, try next model
                if "404" in error_msg and "not found" in error_msg.lower():
                    logger.info(f"Model {model_name} not available, trying next...")
                    break
                
                # If it's a permission error, the model might not be accessible
                if "permission" in error_msg.lower() or "not allowed" in error_msg.lower():
                    logger.info(f"Model {model_name} not accessible, trying next...")
                    break
                
                # For other errors, retry with backoff
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
    
    # If all models fail, use fallback
    logger.error("All Gemini models failed due to quota limits, using fallback")
    return _get_fallback_results(len(batch_tweets), "All models failed - free tier quota likely exceeded")

def evaluate_batch_smart(batch_tweets, criteria):
    """Smart evaluation: Try OpenAI first, then Gemini as fallback"""
    # Try OpenAI first (more reliable)
    if getattr(settings, 'OPENAI_API_KEY', None):
        logger.info("Trying OpenAI first...")
        results = evaluate_batch_with_openai(batch_tweets, criteria, settings.OPENAI_API_KEY)
        if results and any(r['flag'] for r in results) or len(results) == len(batch_tweets):
            logger.info("✅ OpenAI analysis successful")
            return results
        else:
            logger.warning("OpenAI returned incomplete results, trying Gemini...")
    
    # Fall back to Gemini
    if getattr(settings, 'GEMINI_API_KEY', None):
        logger.info("Falling back to Gemini...")
        return evaluate_batch_with_gemini(batch_tweets, criteria, settings.GEMINI_API_KEY)
    
    # Final fallback
    logger.error("No AI APIs available, using fallback")
    return _get_fallback_results(len(batch_tweets), "No AI APIs available")

def _build_evaluation_prompt(batch_tweets, criteria):
    """Builds the evaluation prompt for AI"""
    prompt = """You are a tweet auditor. Your ONLY job is to flag tweets that violate ANY of these rules.
Rules:
"""
    if criteria.get("forbidden_words"):
        prompt += f"- Contains any of these exact words (case-insensitive): {', '.join(criteria['forbidden_words'])}\n"
    if criteria.get("professional_check"):
        prompt += "- Contains unprofessional, toxic, immature, or cringe language\n"
    if criteria.get("tone"):
        prompt += f"- Tone is not {criteria['tone']}\n"
    if criteria.get("exclude_politics"):
        prompt += "- Mentions politics, politicians, elections, or controversial topics\n"

    prompt += "\nCRITICAL INSTRUCTIONS:\n"
    prompt += "- Respond with EXACTLY this format, one line per tweet, nothing else:\n"
    prompt += "  ID | FLAG or KEEP | short reason if FLAG\n"
    prompt += "- If even slightly unsure → FLAG it\n"
    prompt += "- Never write explanations outside the lines\n"
    prompt += "- Never number the tweets differently\n\n"

    for i, text in enumerate(batch_tweets):
        # Clean the text and truncate if necessary
        clean_text = text.replace('\n', ' ').replace('|', ' ')  # Remove pipes and newlines
        prompt += f"{i} | {clean_text[:500]}\n"  # Truncate to avoid token limits
    
    return prompt

def _parse_gemini_response(raw_response, expected_count):
    """Parses the AI response and validates the format"""
    results = []
    lines = raw_response.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        if not line or '|' not in line:
            continue
            
        parts = [p.strip() for p in line.split('|', 2)]
        if len(parts) < 2:
            continue
            
        idx_str, decision = parts[0], parts[1].upper()
        reason = parts[2] if len(parts) > 2 else "Flagged by rules"
        
        if not idx_str.isdigit():
            continue
            
        idx = int(idx_str)
        if idx < expected_count:  # Ensure index is within bounds
            results.append({
                'index': idx,
                'flag': decision == 'FLAG',
                'reason': reason
            })
    
    # Sort by index and ensure we have all expected results
    results.sort(key=lambda x: x['index'])
    
    # If we're missing some results, fill in the gaps with flagged tweets
    if len(results) < expected_count:
        existing_indices = {r['index'] for r in results}
        for i in range(expected_count):
            if i not in existing_indices:
                results.append({
                    'index': i,
                    'flag': False,  # Keep by default if missing
                    'reason': 'Missing from AI response - kept for safety'
                })
        results.sort(key=lambda x: x['index'])
    
    return results

def _get_fallback_results(count, reason):
    """Provides fallback results when AI evaluation fails"""
    return [{
        'index': i,
        'flag': False,  # Keep by default on failure for safety
        'reason': f"AI evaluation failed: {reason} - kept for manual review"
    } for i in range(count)]

def delete_tweet_on_x(tweet_id):
    """Deletes a tweet using the X (Twitter) API."""
    if not all([settings.X_API_KEY, settings.X_API_SECRET, settings.X_ACCESS_TOKEN, settings.X_ACCESS_SECRET]):
        return False, "X API keys missing in settings."
    
    try:
        client = tweepy.Client(
            consumer_key=settings.X_API_KEY,
            consumer_secret=settings.X_API_SECRET,
            access_token=settings.X_ACCESS_TOKEN,
            access_token_secret=settings.X_ACCESS_SECRET
        )
        client.delete_tweet(tweet_id)
        return True, "Tweet successfully deleted."
    except Exception as e:
        logger.error(f"Error deleting tweet {tweet_id}: {e}")
        return False, str(e)