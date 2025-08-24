import pytest
from unittest.mock import patch, Mock, MagicMock, ANY, PropertyMock, call
import json
import sys
import os
from typing import Dict, Any, List, Optional

# Add src directory to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import the modules to test
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.main import TweetGenerator, TweetResponse
from pydantic import ValidationError
from unittest.mock import patch, MagicMock

# Test setup
print("Setting up test environment...")

# Mock classes for OpenAI client
class MockMessage:
    def __init__(self, content):
        self.content = content
        self.role = 'assistant'
        print(f"Created MockMessage with content: {content[:50]}...")

class MockChoice:
    def __init__(self, content):
        self.message = MockMessage(content)
        self.finish_reason = 'stop'
        self.index = 0
        print("Created MockChoice")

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
        print(f"Created MockCompletion with content: {content[:50]}...")

@pytest.fixture
def mock_openai():
    print("\nSetting up mock_openai fixture...")
    with patch('src.main.OpenAI') as mock_openai_class:
        # Create a mock client
        mock_client = MagicMock()
        
        # Create a mock chat object
        mock_chat = MagicMock()
        
        # Create a mock completions object with a create method
        mock_completions = MagicMock()
        
        # Set up the chain: client.chat.completions
        mock_client.chat = mock_chat
        mock_chat.completions = mock_completions
        
        # Set the mock to return our mock client
        mock_openai_class.return_value = mock_client
        
        print("Mock OpenAI client created successfully")
        yield mock_client
        print("Tearing down mock_openai fixture...")

@pytest.fixture
def generator(mock_openai):
    print("\nCreating TweetGenerator with mock client...")
    # Create a generator with a dummy API key since we'll be mocking the client
    gen = TweetGenerator("dummy_api_key", max_retries=2)
    print(f"TweetGenerator created with model: {gen.model}")
    return gen

def test_tweet_response_model_valid():
    """Test that TweetResponse validates correct data."""
    data = {
        "tweet": "AI is amazing! #AI #Tech",
        "word_count": 5,
        "sentiment": "positive"
    }
    response = TweetResponse(**data)
    assert response.tweet == "AI is amazing! #AI #Tech"
    assert response.word_count == 5
    assert response.sentiment == "positive"

def test_tweet_response_model_invalid_sentiment():
    """Test that TweetResponse rejects invalid sentiment."""
    data = {
        "tweet": "AI is amazing!",
        "word_count": 3,
        "sentiment": "invalid_sentiment"
    }
    with pytest.raises(ValidationError):
        TweetResponse(**data)

def test_tweet_response_model_invalid_word_count():
    """Test that TweetResponse validates word count range."""
    data = {
        "tweet": "AI",
        "word_count": 100,  # Too high
        "sentiment": "positive"
    }
    with pytest.raises(ValidationError):
        TweetResponse(**data)

def test_extract_json_from_response(generator):
    """Test JSON extraction from LLM response."""
    response_text = '''Here's the tweet:
    {
        "tweet": "AI is great!",
        "word_count": 3,
        "sentiment": "positive"
    }
    Hope you like it!'''
    
    result = generator._extract_json_from_response(response_text)
    assert result["tweet"] == "AI is great!"
    assert result["word_count"] == 3
    assert result["sentiment"] == "positive"

def test_extract_json_no_json(generator):
    """Test error handling when no JSON is found."""
    response_text = "This is just plain text without any JSON."
    
    with pytest.raises(ValueError, match="No JSON object found"):
        generator._extract_json_from_response(response_text)

def test_generate_structured_tweet_success(generator, mock_openai):
    """Test successful structured tweet generation."""
    print("\nRunning test_generate_structured_tweet_success...")
    
    # Setup mock response
    response_content = json.dumps({
        "tweet": "AI is revolutionizing everything! #AI #Tech",
        "word_count": 6,
        "sentiment": "positive"
    })
    
    print("Creating mock response...")
    # Create a mock response object
    mock_response = MockCompletion(response_content)
    
    print("Configuring mock...")
    # Configure the mock to return our response
    mock_openai.chat.completions.create.return_value = mock_response
    
    print("Calling generate_structured_tweet...")
    # Call the method
    try:
        result = generator.generate_structured_tweet("AI", "excited", 20)
        print(f"Result: {result}")
        
        # Assertions
        assert isinstance(result, TweetResponse), "Result is not a TweetResponse"
        assert "AI" in result.tweet, "Tweet content doesn't contain expected text"
        assert result.word_count == 6, f"Expected word_count 6, got {result.word_count}"
        assert result.sentiment == "positive", f"Expected sentiment 'positive', got {result.sentiment}"
        
        # Verify the mock was called with the right parameters
        mock_openai.chat.completions.create.assert_called_once()
        print("Test passed successfully!")
        
    except Exception as e:
        print(f"Test failed with error: {str(e)}")
        raise

def test_generate_structured_tweet_invalid_response(generator, mock_openai):
    """Test handling of invalid JSON response."""
    print("\nRunning test_generate_structured_tweet_invalid_response...")
    
    # Create a mock that returns invalid JSON
    print("Creating mock response with invalid JSON...")
    mock_response = MockCompletion("Invalid response without proper JSON")
    mock_openai.chat.completions.create.return_value = mock_response
    
    # Test that the correct exception is raised
    print("Testing for Exception...")
    with pytest.raises(Exception, match="Failed to extract valid JSON"):
        generator.generate_structured_tweet("AI", "excited", 20)
    
    print("Test passed: Correctly raised ValueError for invalid JSON")

def test_generate_structured_tweet_validation_error(generator, mock_openai):
    """Test handling of Pydantic validation errors."""
    print("\nRunning test_generate_structured_tweet_validation_error...")
    
    # Create a mock that returns invalid data
    invalid_data = {
        "tweet": "AI tweet",
        "word_count": 2,
        "sentiment": "invalid_sentiment"  # Invalid sentiment
    }
    print("Creating mock response with invalid data...")
    mock_response = MockCompletion(json.dumps(invalid_data))
    mock_openai.chat.completions.create.return_value = mock_response
    
    # Test that the correct validation error is raised
    print("Testing for Exception with validation error...")
    with pytest.raises(Exception, match="Response validation failed"):
        generator.generate_structured_tweet("AI", "excited", 20)
    
    print("Test passed: Correctly raised ValidationError for invalid data")
