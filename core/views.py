from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.conf import settings
from django.core.files.storage import default_storage
import shutil
import os
import json

from .forms import AuditForm
from .models import AuditSession, FlaggedTweet
from .utils import (
    extract_archive,
    load_tweets,
    get_username_from_archive,
    evaluate_batch_smart,  # CHANGED: Use the smart evaluator
    delete_tweet_on_x
)

BATCH_SIZE = 10

def start_audit(request):
    if request.method == 'POST':
        form = AuditForm(request.POST, request.FILES)
        if form.is_valid():
            session = form.save(commit=False)
            
            # FIX: criteria_json is already a dict from form cleaning
            session.criteria = form.cleaned_data['criteria_json'] 
            session.save()
            
            extract_dir = None 

            try:
                # 1. Extract archive
                archive_path = session.archive_file.path
                extract_dir = extract_archive(archive_path)

                # 2. Load tweets from the extracted folder
                tweets = load_tweets(extract_dir)
                
                if not tweets:
                    messages.error(request, "No tweets found in the archive. Please check your archive file.")
                    return redirect('start_audit')

                messages.info(request, f"Scanned {len(tweets)} items (tweets + replies + retweets). Applying your rules...")

                # 3. Auto-detect username
                username = get_username_from_archive(extract_dir)
                if not username:
                    messages.error(request, "Could not detect username from archive.")
                    return redirect('start_audit')
                
                # Set username in session
                session.username = username
                session.save()
                
                messages.info(request, f"Loaded {len(tweets)} tweets. Analyzing in batches of {BATCH_SIZE}...")

                flagged_count = 0
                processed_count = 0

                # 4. Process in batches
                for i in range(0, len(tweets), BATCH_SIZE):
                    batch_tweets = tweets[i:i + BATCH_SIZE]
                    batch_data = []
                    
                    # Prepare batch data
                    for tweet in batch_tweets:
                        text = tweet.get('full_text') or tweet.get('text', '') or ''
                        tweet_id = tweet.get('id_str') or str(tweet.get('id', ''))

                        if not tweet_id or not text.strip():
                            continue
                            
                        batch_data.append({
                            'id': tweet_id,
                            'text': text,
                            'url': f"https://x.com/{username}/status/{tweet_id}"
                        })

                    # Skip empty batches
                    if not batch_data:
                        continue

                    # CHANGED: Use smart evaluation (OpenAI first, then Gemini)
                    try:
                        results = evaluate_batch_smart(
                            [b['text'] for b in batch_data],
                            session.criteria
                        )
                    except Exception as e:
                        messages.error(request, f"AI analysis failed: {str(e)}")
                        continue

                    # Save flagged tweets
                    for res in results:
                        if res['index'] < len(batch_data):  # Safety check
                            tweet_data = batch_data[res['index']]
                            if res['flag']:
                                FlaggedTweet.objects.create(
                                    session=session,
                                    tweet_id=tweet_data['id'],
                                    tweet_text=tweet_data['text'][:500],  # Limit text length
                                    tweet_url=tweet_data['url'],
                                    reason=res['reason'][:200] or "Flagged by AI"  # Limit reason length
                                )
                                flagged_count += 1
                    
                    processed_count += len(batch_data)
                    messages.info(request, f"Processed {processed_count}/{len(tweets)} tweets...")

                # Clean up extracted files
                if extract_dir and os.path.exists(extract_dir):
                    shutil.rmtree(extract_dir)

                if flagged_count == 0:
                    messages.success(request, "Audit complete! No tweets were flagged for deletion.")
                else:
                    messages.success(request, f"Audit complete! {flagged_count} tweets flagged for review.")

                return redirect('view_flagged', session_id=session.id)

            except Exception as e:
                # Cleanup on error
                if extract_dir and os.path.exists(extract_dir):
                    shutil.rmtree(extract_dir)
                    
                messages.error(request, f"Processing failed: {str(e)}")
                import traceback
                traceback.print_exc()
                return redirect('start_audit')

    else:
        # Default criteria for new form
        default_criteria = {
            "forbidden_words": ["crypto", "NFT", "hustlegrindset"],
            "professional_check": True,
            "tone": "professional",
            "exclude_politics": True
        }
        
        form = AuditForm(initial={
            'criteria_json': json.dumps(default_criteria, indent=2)
        })

    return render(request, 'core/start_audit.html', {'form': form})

# ... rest of your view functions remain the same ...
def view_flagged(request, session_id):
    session = get_object_or_404(AuditSession, id=session_id)
    flagged = session.flagged_tweets.all().order_by('-id')
    
    # Add summary statistics
    total_flagged = flagged.count()
    deleted_count = flagged.filter(deleted=True).count()
    
    return render(request, 'core/view_flagged.html', {
        'session': session,
        'flagged': flagged,
        'total_flagged': total_flagged,
        'deleted_count': deleted_count,
        'pending_count': total_flagged - deleted_count
    })

def mark_deleted(request, tweet_id):
    tweet = get_object_or_404(FlaggedTweet, id=tweet_id)
    tweet.deleted = True
    tweet.save()
    messages.success(request, "Marked as deleted (local only).")
    return redirect('view_flagged', session_id=tweet.session.id)

def delete_on_x(request, tweet_id):
    tweet = get_object_or_404(FlaggedTweet, id=tweet_id)

    if tweet.deleted:
        messages.info(request, "Already marked as deleted.")
        return redirect('view_flagged', session_id=tweet.session.id)

    success, msg = delete_tweet_on_x(tweet.tweet_id)
    if success:
        tweet.deleted = True
        tweet.save()
        messages.success(request, "Successfully deleted on X!")
    else:
        messages.error(request, f"Failed to delete on X: {msg}")

    return redirect('view_flagged', session_id=tweet.session.id)

def bulk_delete_on_x(request, session_id):
    """Bulk delete all flagged tweets for a session"""
    session = get_object_or_404(AuditSession, id=session_id)
    flagged_tweets = session.flagged_tweets.filter(deleted=False)
    
    success_count = 0
    fail_count = 0
    
    for tweet in flagged_tweets:
        success, msg = delete_tweet_on_x(tweet.tweet_id)
        if success:
            tweet.deleted = True
            tweet.save()
            success_count += 1
        else:
            fail_count += 1
            # Log individual failures
            messages.warning(request, f"Failed to delete {tweet.tweet_id}: {msg}")
    
    if success_count > 0:
        messages.success(request, f"Successfully deleted {success_count} tweets on X!")
    if fail_count > 0:
        messages.error(request, f"Failed to delete {fail_count} tweets.")
    
    return redirect('view_flagged', session_id=session_id)