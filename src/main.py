import os
import time
import random
import json
from dotenv import load_dotenv
from openai import OpenAI
import structlog
from pydantic import BaseModel, Field, ValidationError, ConfigDict
from typing import Dict, Any, Literal, ClassVar

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

class TweetResponse(BaseModel):
    """Pydantic model for structured tweet response."""
    tweet: str = Field(..., min_length=1, max_length=280, description="The generated tweet text")
    word_count: int = Field(..., ge=1, le=50, description="Number of words in the tweet")
    sentiment: Literal["positive", "negative", "neutral"] = Field(..., description="Sentiment analysis of the tweet")
    
    # Pydantic v2 style configuration
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "tweet": "AI is transforming our world in amazing ways! #AI #Technology",
                "word_count": 12,
                "sentiment": "positive"
            }
        }
    )

class TweetGenerator:
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo", max_retries: int = 3):
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.max_retries = max_retries
    
    def create_structured_prompt(self, topic: str, tone: str, max_words: int) -> str:
        """Create a prompt that requests structured JSON output."""
        template = f"""
        Write a tweet about {topic} in a {tone} tone, keeping it under {max_words} words.
        
        You must respond with valid JSON in exactly this format:
        {{
            "tweet": "your tweet text here",
            "word_count": actual_word_count_as_number,
            "sentiment": "positive" or "negative" or "neutral"
        }}
        
        Requirements:
        - The tweet should be engaging for social media
        - Include relevant hashtags if appropriate
        - word_count must be the actual number of words in the tweet
        - sentiment must be one of: positive, negative, neutral
        - Respond ONLY with the JSON, no other text
        """
        return template.strip()
    
    def _exponential_backoff(self, attempt: int, base_delay: float = 1.0) -> float:
        """Calculate exponential backoff delay with jitter."""
        delay = base_delay * (2 ** attempt) + random.uniform(0, 1)
        return min(delay, 60)
    
    def _extract_json_from_response(self, response_text: str) -> dict:
        """Extract JSON from LLM response, handling potential formatting issues."""
        response_text = response_text.strip()
        
        # Try to find JSON in the response
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}')
        
        if start_idx == -1 or end_idx == -1:
            raise ValueError("No JSON object found in response")
        
        json_str = response_text[start_idx:end_idx + 1]
        
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error("Failed to parse JSON", json_str=json_str, error=str(e))
            raise ValueError(f"Invalid JSON in response: {e}")
    
    def generate_structured_tweet(self, topic: str, tone: str, max_words: int) -> TweetResponse:
        """Generate a tweet with structured output validated by Pydantic."""
        prompt = self.create_structured_prompt(topic, tone, max_words)
        
        messages = [
            {"role": "user", "content": prompt}
        ]
        
        params = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 300,
            "response_format": { "type": "json_object" }
        }
        
        request_id = f"req_{int(time.time())}_{random.randint(1000, 9999)}"
        
        logger.info(
            "Starting structured tweet generation",
            request_id=request_id,
            topic=topic,
            tone=tone,
            max_words=max_words
        )
        
        for attempt in range(self.max_retries + 1):
            try:
                logger.info(
                    "Making API request",
                    request_id=request_id,
                    attempt=attempt + 1
                )
                
                start_time = time.time()
                response = self.client.chat.completions.create(**params)
                end_time = time.time()
                
                logger.info(
                    "API response received",
                    request_id=request_id,
                    response_time_ms=round((end_time - start_time) * 1000, 2)
                )
                
                # Extract and parse response
                response_text = response.choices[0].message.content.strip()
                
                logger.info(
                    "Raw LLM response received",
                    request_id=request_id,
                    response_length=len(response_text)
                )
                
                # Extract JSON from response
                try:
                    json_data = self._extract_json_from_response(response_text)
                    logger.info("JSON extracted successfully", request_id=request_id, json_data=json_data)
                except ValueError as e:
                    logger.error("JSON extraction failed", request_id=request_id, error=str(e))
                    raise Exception(f"Failed to extract valid JSON: {e}")
                
                # Validate with Pydantic
                try:
                    tweet_response = TweetResponse(**json_data)
                    logger.info(
                        "Structured tweet generation successful",
                        request_id=request_id,
                        tweet_length=len(tweet_response.tweet),
                        word_count=tweet_response.word_count,
                        sentiment=tweet_response.sentiment
                    )
                    return tweet_response
                    
                except ValidationError as e:
                    logger.error("Pydantic validation failed", request_id=request_id, error=str(e))
                    raise Exception(f"Response validation failed: {e}")
                
            except Exception as e:
                error_msg = str(e)
                if "timed out" in error_msg.lower() or "timeout" in error_msg.lower():
                    if attempt < self.max_retries:
                        delay = self._exponential_backoff(attempt)
                        logger.warning("Request timeout, retrying", request_id=request_id, delay_seconds=delay)
                        time.sleep(delay)
                        continue
                    else:
                        logger.error("Max retries exceeded for timeout", request_id=request_id)
                        raise Exception("Request timeout after max retries")
                else:
                    logger.error("Request failed", request_id=request_id, error=error_msg)
                    if attempt < self.max_retries and ("rate limit" in error_msg.lower() or "server" in error_msg.lower()):
                        delay = self._exponential_backoff(attempt)
                        time.sleep(delay)
                        continue
                    raise Exception(f"Request failed: {error_msg}")

def main():
    load_dotenv()
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in environment variables")
    
    generator = TweetGenerator(api_key, max_retries=3)
    
    # Sample configurations
    samples = [
        {"topic": "artificial intelligence", "tone": "enthusiastic", "max_words": 25},
        {"topic": "climate change", "tone": "informative", "max_words": 30},
        {"topic": "coffee", "tone": "humorous", "max_words": 20}
    ]
    
    logger.info("Starting structured tweet generation batch", total_samples=len(samples))
    
    for i, config in enumerate(samples, 1):
        try:
            logger.info(f"Processing sample {i}", config=config)
            tweet_response = generator.generate_structured_tweet(**config)
            
            print(f"\n=== Sample {i}: {config['topic']} ({config['tone']}) ===")
            print(f"Tweet: {tweet_response.tweet}")
            print(f"Word Count: {tweet_response.word_count}")
            print(f"Sentiment: {tweet_response.sentiment}")
            print("-" * 60)
            
        except Exception as e:
            logger.error(f"Failed to generate sample {i}", error=str(e), config=config)
            print(f"Error generating sample {i}: {e}")
    
    logger.info("Structured tweet generation batch completed")
    return 0

if __name__ == "__main__":
    exit(main())
