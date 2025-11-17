import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tweet_audit.settings')
django.setup()

from django.conf import settings

print("=== API Key Check ===")
print(f"OpenAI Key: {'✅ SET' if settings.OPENAI_API_KEY else '❌ MISSING'}")
print(f"Gemini Key: {'✅ SET' if settings.GEMINI_API_KEY else '❌ MISSING'}")

if settings.OPENAI_API_KEY:
    print(f"OpenAI starts with: {settings.OPENAI_API_KEY[:10]}...")
    
if settings.GEMINI_API_KEY:
    print(f"Gemini starts with: {settings.GEMINI_API_KEY[:10]}...")