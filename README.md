# 🧹 Tweet Audit

> **Clean up your digital footprint with AI-powered tweet analysis**

A Django-powered web application that analyzes your X (Twitter) archive using OpenAI GPT and Google Gemini AI to identify and flag tweets for deletion based on customizable criteria. Perfect for professionals looking to maintain a clean online presence.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Django](https://img.shields.io/badge/Django-4.0+-green.svg)](https://www.djangoproject.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🎯 Features

- **🤖 Dual AI Analysis**: Leverages OpenAI GPT-3.5 as primary analyzer with Google Gemini as intelligent fallback
- **📊 Comprehensive Coverage**: Analyzes original tweets, replies, and retweets from your X archive
- **🎨 Web Interface**: Beautiful Django-powered UI for viewing and managing flagged tweets
- **⚙️ Custom Criteria**: Define your own rules for what constitutes an "unaligned" tweet
- **📈 Batch Processing**: Efficiently processes large archives in configurable batches
- **🔄 Smart Fallback**: Automatically switches between AI providers for maximum reliability
- **🗑️ Flexible Deletion**: Mark tweets locally or delete directly via X API (optional)
- **📊 Session Management**: Track multiple audit sessions with detailed statistics

---

## 📸 Screenshots

### Upload & Configure Criteria
![Start Audit](https://via.placeholder.com/800x400?text=Upload+Your+Archive+%26+Set+Criteria)

### Review Flagged Tweets
![Flagged Tweets](https://via.placeholder.com/800x400?text=Review+%26+Delete+Flagged+Tweets)

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Django 4.0+
- OpenAI API key (recommended) and/or Google Gemini API key
- Your X (Twitter) archive

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/tweet-audit.git
cd tweet-audit
```

2. **Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

Create a `.env` file in the project root:
```env
# Required: At least one AI provider
OPENAI_API_KEY=your_openai_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here

# Optional: For automated deletion on X
X_API_KEY=your_x_api_key
X_API_SECRET=your_x_api_secret
X_ACCESS_TOKEN=your_x_access_token
X_ACCESS_SECRET=your_x_access_secret

# Django settings
SECRET_KEY=your_django_secret_key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

5. **Run migrations**
```bash
python manage.py migrate
```

6. **Start the development server**
```bash
python manage.py runserver
```

7. **Access the application**
Open your browser and navigate to `http://localhost:8000`

---

## 📋 How to Get Your X Archive

1. Log in to [X (Twitter)](https://x.com)
2. Navigate to: **More → Settings and privacy → Your account → Download an archive of your data**
3. Verify your identity
4. Wait 24-48 hours for the email with download link
5. Download and extract the ZIP file
6. Upload the ZIP file to Tweet Audit

---

## 🔑 Getting API Keys

### OpenAI (Recommended - Most Reliable)

1. Visit [OpenAI Platform](https://platform.openai.com/)
2. Create an account or sign in
3. Navigate to **API Keys**
4. Click **Create new secret key**
5. Copy and save the key securely

**Cost**: ~$0.002 per 1,000 tweets (extremely affordable)

### Google Gemini (Free Tier Available)

1. Visit [Google AI Studio](https://aistudio.google.com/)
2. Sign in with your Google account
3. Click **Get API Key**
4. Create a new API key
5. Copy and save the key

**Cost**: Free tier available with generous quotas

### X API (Optional - Only for Automated Deletion)

⚠️ **Note**: This is overkill for most users. Manual deletion via the web interface is simpler and free.

1. Go to [Twitter Developer Portal](https://developer.twitter.com/)
2. Create a Project and App
3. Generate API keys and tokens with **write permissions**
4. Add keys to your `.env` file

---

## ⚙️ Configuration

### Default Audit Criteria

The application comes with sensible defaults that you can customize:

```json
{
  "forbidden_words": ["crypto", "NFT", "hustlegrindset"],
  "professional_check": true,
  "tone": "professional",
  "exclude_politics": true
}
```

### Customizing Criteria

When starting an audit, you can modify the JSON criteria in the web form:

- **forbidden_words**: List of words that trigger a flag (case-insensitive)
- **professional_check**: Boolean - flags unprofessional/toxic language
- **tone**: Expected tone (e.g., "professional", "respectful", "thoughtful")
- **exclude_politics**: Boolean - flags political discussions

### Batch Size Configuration

Adjust batch size in `views.py`:
```python
BATCH_SIZE = 10  # Process 10 tweets per API call
```

**Recommendations**:
- Small archives (<1,000 tweets): `BATCH_SIZE = 10-20`
- Large archives (>5,000 tweets): `BATCH_SIZE = 5-10`
- Very large archives (>20,000 tweets): `BATCH_SIZE = 5`

---

## 🏗️ Architecture

### Tech Stack

- **Backend**: Django 4.2+ (Python web framework)
- **Frontend**: Bootstrap 5 (responsive UI)
- **Database**: SQLite (default) / PostgreSQL (production)
- **AI Providers**: 
  - OpenAI GPT-3.5 Turbo (primary)
  - Google Gemini 1.5/2.0 Flash (fallback)
- **Optional**: Tweepy (X API integration)

### Key Components

```
tweet-audit/
├── core/                   # Main Django app
│   ├── models.py          # AuditSession, FlaggedTweet models
│   ├── views.py           # Request handlers
│   ├── utils.py           # Archive processing & AI logic
│   ├── forms.py           # Django forms
│   └── templates/         # HTML templates
├── media/                 # Uploaded archives (gitignored)
├── static/                # CSS, JS, images
├── requirements.txt       # Python dependencies
├── manage.py             # Django management script
└── .env                  # Environment variables (gitignored)
```

### Smart AI Provider Strategy

The application uses a **fallback chain** for maximum reliability:

1. **Primary**: OpenAI GPT-3.5 Turbo
   - Most reliable
   - Consistent response format
   - Low cost (~$0.002/1K tweets)

2. **Fallback**: Google Gemini
   - Free tier available
   - Multiple model versions tried automatically
   - Activates if OpenAI fails or is unavailable

3. **Safety Net**: Local fallback
   - Returns "keep" recommendations for manual review
   - Prevents data loss if both APIs fail

---

## 📊 Usage Guide

### Step 1: Start an Audit

1. Click **"Start New Audit"**
2. Upload your X archive ZIP file
3. Review/customize the audit criteria JSON
4. Click **"Process Archive"**

### Step 2: Review Flagged Tweets

- View all flagged tweets in a clean table interface
- See the **reason** each tweet was flagged
- Click **"View"** to see the original tweet on X
- Review statistics: Total flagged, deleted, pending

### Step 3: Take Action

**Option A: Manual Deletion (Recommended)**
1. Click **"View"** to open the tweet on X
2. Manually delete it on X
3. Click **"Mark Deleted"** to track locally

**Option B: Automated Deletion (Requires X API)**
1. Ensure X API credentials are configured
2. Click **"Delete on X"** for individual tweets
3. Or use **"Bulk Delete"** for all flagged tweets

### Step 4: Track Progress

- Monitor deletion progress in the statistics panel
- Start new audit sessions anytime
- Review historical audit sessions

---

## 🔒 Privacy & Security

- ✅ **All processing happens locally** on your machine
- ✅ **Archives are deleted** after processing (not stored permanently)
- ✅ Only tweet IDs and minimal text stored in database
- ✅ AI providers only see tweet text (no personal metadata)
- ✅ `.env` file keeps API keys secure (never committed to git)
- ⚠️ **Recommendation**: Delete audit sessions after cleanup to remove all data

---

## 🛠️ Development

### Project Structure Details

**Models** (`core/models.py`):
- `AuditSession`: Tracks each archive upload and analysis
- `FlaggedTweet`: Stores individual flagged tweets with reasons

**Utilities** (`core/utils.py`):
- `extract_archive()`: Extracts ZIP files
- `load_tweets()`: Parses modern X archive format (tweets, replies, retweets)
- `evaluate_batch_smart()`: Smart AI provider selection
- `evaluate_batch_with_openai()`: OpenAI integration
- `evaluate_batch_with_gemini()`: Gemini integration with fallback models
- `delete_tweet_on_x()`: Optional X API deletion

**Views** (`core/views.py`):
- `start_audit`: Archive upload and processing
- `view_flagged`: Display flagged tweets
- `mark_deleted`: Local deletion tracking
- `delete_on_x`: X API deletion
- `bulk_delete_on_x`: Batch X API deletion

### Running Tests

```bash
python manage.py test
```

### Code Quality

```bash
# Format code
black .

# Lint
flake8 .

# Type checking
mypy .
```

---

## 📝 Example Criteria Configurations

### Professional Profile Cleanup
```json
{
  "forbidden_words": ["damn", "wtf", "lmao", "yolo"],
  "professional_check": true,
  "tone": "professional and respectful",
  "exclude_politics": true
}
```

### Crypto/NFT Purge
```json
{
  "forbidden_words": ["crypto", "NFT", "web3", "blockchain", "HODL", "moon", "wen"],
  "professional_check": false,
  "tone": "any",
  "exclude_politics": false
}
```

### Political Neutrality
```json
{
  "forbidden_words": ["trump", "biden", "election", "democrat", "republican"],
  "professional_check": true,
  "tone": "neutral and factual",
  "exclude_politics": true
}
```

### Conservative Approach (Flag Aggressively)
```json
{
  "forbidden_words": ["hate", "stupid", "idiot", "dumb", "worst", "terrible"],
  "professional_check": true,
  "tone": "respectful, thoughtful, and constructive",
  "exclude_politics": true
}
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Setup

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run linting
flake8 .

# Run tests
python manage.py test
```

---

## ⚠️ Troubleshooting

### "No tweets found in archive"
- Ensure you uploaded the complete X archive ZIP (not just tweets.js)
- Check that the archive contains the `data/` folder

### "AI evaluation failed"
- Verify API keys are correct in `.env`
- Check API quota/billing for OpenAI
- Gemini free tier may have rate limits - retry after a few minutes

### "Failed to delete on X"
- Ensure X API credentials have **write permissions**
- Check that the tweet still exists (may have been manually deleted)
- Verify API credentials are up to date

### "Invalid response format from AI"
- This is handled automatically with fallback logic
- Check logs for detailed error messages
- The app will continue with remaining tweets

---

## 📈 Performance

- **Processing Speed**: ~100-500 tweets/minute (depends on API latency)
- **Cost**: $0.002 per 1,000 tweets with OpenAI (very affordable)
- **Memory**: Handles archives with 50,000+ tweets efficiently
- **Database**: SQLite suitable for up to 100,000 flagged tweets

---

## 🗺️ Roadmap

- [ ] Add support for Claude AI as third AI provider
- [ ] Export flagged tweets to CSV
- [ ] Advanced filtering (date range, engagement metrics)
- [ ] Bulk edit criteria and re-analyze
- [ ] Docker containerization
- [ ] One-click deployment to Heroku/Railway
- [ ] Multi-user support with authentication
- [ ] Tweet statistics dashboard
- [ ] Scheduled audits
- [ ] Email notifications

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [OpenAI](https://openai.com/) for GPT-3.5 Turbo API
- [Google](https://ai.google.dev/) for Gemini AI API
- [Django](https://www.djangoproject.com/) framework team
- [Tweepy](https://www.tweepy.org/) for X API integration
- X (Twitter) for archive export functionality

---

## 📧 Contact & Support

- **Issues**: [GitHub Issues](https://github.com/Adeyinka7789/tweet-audit/issues)
- **Discussions**: [GitHub Discussions](https://github.com/Adeyinka7789/tweet-audit/discussions)
- **Email**: DOtunm85@gmail.com
- **Twitter/X**: [@Mike7789](https://x.com/Mike7789)

---

## ⭐ Star History

If this project helped you clean up your digital footprint, consider giving it a star! ⭐

[![Star History Chart](https://api.star-history.com/svg?repos=Mike7789/tweet-audit&type=Date)](https://star-history.com/#Mike7789/tweet-audit&Date)

---

**Made with ❤️ by [Your Name](https://github.com/yourusername)**

*Helping professionals maintain clean digital footprints, one tweet at a time.*
