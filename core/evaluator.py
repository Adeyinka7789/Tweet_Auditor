import google.generativeai as genai

def evaluate_tweet(tweet_text, criteria, api_key):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash')  # Or pro; flash is cheaper/faster
    
    # Construct prompt based on criteria
    prompt = f"Evaluate this tweet: '{tweet_text}'\n"
    prompt += "Flag as unaligned if:\n"
    if 'forbidden_words' in criteria:
        prompt += f"- Contains words: {', '.join(criteria['forbidden_words'])}\n"
    if criteria.get('professional_check'):
        prompt += "- Uses unprofessional language\n"
    if 'tone' in criteria:
        prompt += f"- Tone is not {criteria['tone']}\n"
    if criteria.get('exclude_politics'):
        prompt += "- Discusses politics\n"
    prompt += "Respond ONLY with 'flag' or 'keep'."
    
    response = model.generate_content(prompt)
    return response.text.strip().lower() == 'flag'