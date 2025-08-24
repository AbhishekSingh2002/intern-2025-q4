import pytest
from unittest.mock import MagicMock, patch, ANY
import json
import os
import sys
import time
from openai import APIError, RateLimitError, APITimeoutError

# Add the parent directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import the modules to test
from src.main import TweetGenerator, TweetResponse
from pydantic import ValidationError

# Mock classes for OpenAI client
class MockMessage:
    def __init__(self, content):
        self.content = content
        self.role = 'assistant'

class MockChoice:
    def __init__(self, content):
        self.message = MockMessage(content)
        self.finish_reason = 'stop'
        self.index = 0

class MockCompletion:
    def __init__(self, content):
        self.choices = [MockChoice(content)]
        self.created = 1234567890
        self.model = 'gpt-3.5-turbo'
        self.usage = {
            'prompt_tokens': 10,
            'completion_tokens': 20,
            'total_tokens': 30
        }

@pytest.fixture
def mock_openai():
    with patch('src.main.OpenAI') as mock_openai_class:
        # Create a mock client
        mock_client = MagicMock()
        mock_chat = MagicMock()
        mock_completions = MagicMock()
        
        # Set up the chain: client.chat.completions
        mock_client.chat = mock_chat
        mock_chat.completions = mock_completions
        
        # Set the mock to return our mock client
        mock_openai_class.return_value = mock_client
        
        yield mock_client

@pytest.fixture
def generator(mock_openai):
    # Create a generator with a dummy API key
    return TweetGenerator("dummy_api_key", max_retries=2)

def test_tweet_response_model():
    """Test that TweetResponse validates correct data."""
    data = {
        "tweet": "AI is amazing! #AI #Tech",
        "word_count": 5,
        "sentiment": "positive"
    }
    response = TweetResponse(**data)
    assert response.tweet == data["tweet"]
    assert response.word_count == data["word_count"]
    assert response.sentiment == data["sentiment"]

def test_generate_structured_tweet_success(generator, mock_openai):
    """Test successful structured tweet generation."""
    # Setup mock response
    response_content = json.dumps({
        "tweet": "AI is revolutionizing everything! #AI #Tech",
        "word_count": 6,
        "sentiment": "positive"
    })
    
    # Create a mock response object
    mock_response = MockCompletion(response_content)
    
    # Configure the mock to return our response
    mock_openai.chat.completions.create.return_value = mock_response
    
    # Call the method
    result = generator.generate_structured_tweet("AI", "excited", 20)
    
    # Assertions
    assert isinstance(result, TweetResponse)
    assert "AI" in result.tweet
    assert result.word_count == 6
    assert result.sentiment == "positive"
    
    # Verify the mock was called with the right parameters
    mock_openai.chat.completions.create.assert_called_once()

def test_generate_structured_tweet_invalid_response(generator, mock_openai):
    """Test handling of invalid JSON response."""
    # Create a mock that returns invalid JSON
    mock_response = MockCompletion("Invalid response without proper JSON")
    mock_openai.chat.completions.create.return_value = mock_response
    
    # Test that the correct exception is raised
    with pytest.raises(Exception, match="Failed to extract valid JSON"):
        generator.generate_structured_tweet("AI", "excited", 20)

def test_generate_structured_tweet_validation_error(generator, mock_openai):
    """Test handling of Pydantic validation errors."""
    # Create a mock that returns invalid data
    invalid_data = {
        "tweet": "AI tweet",
        "word_count": 2,
        "sentiment": "invalid_sentiment"  # Invalid sentiment
    }
    mock_response = MockCompletion(json.dumps(invalid_data))
    mock_openai.chat.completions.create.return_value = mock_response
    
    # Test that the correct exception is raised
    with pytest.raises(Exception, match="Response validation failed"):
        generator.generate_structured_tweet("AI", "excited", 20)


def test_rate_limiting_retry(generator, mock_openai):
    """Test that the generator properly handles rate limiting with retries."""
    # First call raises rate limit error, second call succeeds
    rate_limit_error = RateLimitError(
        message="Rate limit exceeded",
        response=MagicMock(),
        body={}
    )
    mock_openai.chat.completions.create.side_effect = [
        rate_limit_error,
        MagicMock(choices=[MagicMock(message=MagicMock(content=json.dumps({
            "tweet": "Test tweet after retry",
            "word_count": 4,
            "sentiment": "positive"
        })))])
    ]

    result = generator.generate_structured_tweet("AI", "excited", 20)
    assert result.tweet == "Test tweet after retry"
    assert result.word_count == 4
    assert result.sentiment == "positive"
    assert mock_openai.chat.completions.create.call_count == 2


def test_network_timeout_retry(generator, mock_openai):
    """Test that the generator properly handles network timeouts with retries."""
    # First call times out, second call succeeds
    timeout_error = APITimeoutError("Request timed out")
    success_response = MockCompletion(json.dumps({
        "tweet": "AI is the future!",
        "word_count": 4,
        "sentiment": "positive"
    }))
    
    mock_openai.chat.completions.create.side_effect = [timeout_error, success_response]
    
    result = generator.generate_structured_tweet("AI", "excited", 20)
    assert result.tweet == "AI is the future!"
    assert mock_openai.chat.completions.create.call_count == 2


def test_invalid_api_key():
    """Test that an invalid API key raises an appropriate error."""
    with patch('src.main.OpenAI') as mock_openai_class:
        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = APIError(
            message="Invalid API key",
            request=MagicMock(),
            body={}
        )
        mock_openai_class.return_value = mock_client

        # Initialize with a dummy API key
        generator = TweetGenerator(api_key="dummy_key")
        with pytest.raises(Exception, match="Invalid API key"):
            generator.generate_structured_tweet("AI", "excited", 20)


def test_malformed_response(generator, mock_openai):
    """Test handling of malformed JSON response."""
    # Response is valid JSON but missing required fields
    malformed_data = {"tweet": "AI is cool"}  # Missing word_count and sentiment
    mock_response = MockCompletion(json.dumps(malformed_data))
    mock_openai.chat.completions.create.return_value = mock_response

    with pytest.raises(Exception, match="Response validation failed"):
        generator.generate_structured_tweet("AI", "excited", 20)


@patch.dict(os.environ, {"OPENAI_API_KEY": "test_key"}, clear=True)
def test_integration_with_mock_api():
    """Integration test with a mock API key."""
    with patch('src.main.OpenAI') as mock_openai_class:
        # Setup mock
        mock_client = MagicMock()
        mock_chat = MagicMock()
        mock_client.chat = mock_chat
        mock_completions = MagicMock()
        mock_chat.completions = mock_completions

        # Configure mock response for all calls
        success_response = MockCompletion(json.dumps({
            "tweet": "Test tweet content",
            "word_count": 10,
            "sentiment": "positive"
        }))
        mock_completions.create.return_value = success_response
        mock_openai_class.return_value = mock_client

        # Test the full flow
        from src.main import main
        
        # Run main() - it will use hardcoded samples
        result = main()

        # Verify successful execution
        assert result == 0  # Success exit code
        
        # Get all API calls
        calls = mock_completions.create.call_args_list
        
        # Expected samples from main()
        expected_samples = [
            {"topic": "artificial intelligence", "tone": "enthusiastic", "max_words": 25},
            {"topic": "climate change", "tone": "informative", "max_words": 30},
            {"topic": "coffee", "tone": "humorous", "max_words": 20}
        ]
        
        # Verify the number of calls matches the number of samples
        assert len(calls) == len(expected_samples), \
            f"Expected {len(expected_samples)} API calls, got {len(calls)}"
        
        # Verify each call contains the expected content
        for i, (call, expected) in enumerate(zip(calls, expected_samples)):
            _, kwargs = call
            content = kwargs['messages'][0]['content'].lower()
            
            # Check if the content contains the expected topic, tone, and max_words
            assert expected['topic'].lower() in content, \
                f"Call {i+1} missing topic '{expected['topic']}'. Content: {content[:200]}..."
                
            assert expected['tone'].lower() in content, \
                f"Call {i+1} missing tone '{expected['tone']}'. Content: {content[:200]}..."
                
            assert str(expected['max_words']) in content, \
                f"Call {i+1} missing max_words '{expected['max_words']}'. Content: {content[:200]}..."
        
        # Verify model is set correctly
        assert mock_completions.create.call_args[1]['model'] == 'gpt-3.5-turbo'
