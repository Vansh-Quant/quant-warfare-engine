import logging
import json
import re

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class SentimentWordCounter:
    def __init__(self):
        # Explicitly tracking localized string keyword dictionaries to isolate news metrics
        self.bullish_lexicon = {"surge", "rally", "growth", "breakout", "bullish", "upside", "profit", "gain", "beat"}
        self.bearish_lexicon = {"drop", "plummet", "crash", "slump", "bearish", "downside", "loss", "risk", "miss", "tank"}

    def extract_sentiment_scores(self, text_content: str) -> dict:
        logger.info("Parsing streaming tracking wire text lines against sentiment lexicons...")
        
        # Clean and tokenize the input string using regular expressions
        cleaned_tokens = re.sub(r'[^a-zA-Z\s]', '', text_content.lower()).split()
        
        bullish_hits = 0
        bearish_hits = 0
        matches_logged = {"bullish": [], "bearish": []}

        for token in cleaned_tokens:
            if token in self.bullish_lexicon:
                bullish_hits += 1
                matches_logged["bullish"].append(token)
            elif token in self.bearish_lexicon:
                bearish_hits += 1
                matches_logged["bearish"].append(token)

        total_signals = bullish_hits + bearish_hits
        # Derive an asymmetric index scaling score bounded between -1.0 and +1.0
        sentiment_index = (bullish_hits - bearish_hits) / total_signals if total_signals > 0 else 0.0

        return {
            "total_tokens_processed": len(cleaned_tokens),
            "bullish_token_count": bullish_hits,
            "bearish_token_count": bearish_hits,
            "calculated_sentiment_index": round(sentiment_index, 4),
            "isolated_matches": matches_logged
        }

if __name__ == "__main__":
    sample_news_feed = "Tech shares surge after earnings beat expectations, while global index markers risk a minor drop."
    analyzer = SentimentWordCounter()
    sentiment_metrics = analyzer.extract_sentiment_scores(sample_news_feed)
    print(json.dumps(sentiment_metrics, indent=4))