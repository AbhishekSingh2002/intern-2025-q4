import sys
import os

# Add the parent directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

# Try to import the modules
try:
    print("Attempting to import TweetGenerator and TweetResponse...")
    from src.main import TweetGenerator, TweetResponse
    print("Successfully imported TweetGenerator and TweetResponse!")
    
    # Create a simple test
    print("\nTesting TweetResponse model...")
    try:
        tweet = TweetResponse(
            tweet="Test tweet",
            word_count=2,
            sentiment="positive"
        )
        print(f"Successfully created TweetResponse: {tweet}")
    except Exception as e:
        print(f"Error creating TweetResponse: {e}")
    
    # Test the generator with a mock
    print("\nTesting TweetGenerator with mock...")
    try:
        from unittest.mock import MagicMock, patch
        
        # Create a mock client
        mock_client = MagicMock()
        mock_chat = MagicMock()
        mock_completions = MagicMock()
        mock_client.chat = mock_chat
        mock_chat.completions = mock_completions
        
        # Mock the response
        mock_response = MagicMock()
        mock_choice = MagicMock()
        mock_message = MagicMock()
        mock_message.content = '{"tweet": "Mock tweet", "word_count": 2, "sentiment": "positive"}'
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_completions.create.return_value = mock_response
        
        # Create the generator with the mock client
        generator = TweetGenerator("dummy_key")
        generator.client = mock_client
        
        # Test the method
        result = generator.generate_structured_tweet("test", "test", 20)
        print(f"Successfully generated tweet: {result}")
        
    except Exception as e:
        print(f"Error testing TweetGenerator: {e}")
        
except ImportError as e:
    print(f"Import error: {e}")
    print("Current sys.path:")
    for path in sys.path:
        print(f"  {path}")
    
    # Try to find the module
    print("\nLooking for main.py...")
    for root, dirs, files in os.walk('.'):
        if 'main.py' in files:
            print(f"Found main.py at: {os.path.join(root, 'main.py')}")
    
    print("\nCurrent directory contents:")
    for item in os.listdir('.'):
        print(f"  {item} {'(dir)' if os.path.isdir(item) else ''}")
    
    if os.path.exists('src'):
        print("\nsrc directory contents:")
        for item in os.listdir('src'):
            print(f"  {item}")
