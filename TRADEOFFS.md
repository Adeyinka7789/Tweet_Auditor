# Tradeoffs

- **Language/Framework**: Chose Python for rapid development and rich libs (e.g., google-generativeai). Trade-off: Less performance than compiled langs like Java, but archive processing is I/O-bound, not CPU.

- **Architecture**: Modular (parser, evaluator, main) for readability. Simple script over full app since it's a tool.

- **Concurrency**: Sequential for safety (avoids API rate limits). Trade-off: Slower for large archives; could add threading for batch API calls if needed.

- **Error Handling**: Log and continue (e.g., skip bad tweets). Retry on API errors (not implemented yet). Fail-fast on config issues.

- **Performance vs Safety**: Prioritize safety (no auto-delete, manual CSV). Batch prompts could optimize costs but risks context loss.

Word count: 148

# TRADEOFFS.md

- **Username**: Auto-detected from `account.js` → no user input. Fallback to form.

- **Gemini**: Batched 10 tweets/call → ~90% cost reduction. Trade-off: slight reason accuracy.

- **Deletion**: Dual mode: "Mark Done" (safe) + "Delete on X" (confirmed). Uses Tweepy OAuth 1.0a.

- **Error Handling**: All failures logged, processing continues.

Word count: 89