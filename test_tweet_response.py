import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.abspath('.'))

# Try to import the TweetResponse class
try:
    print("Attempting to import TweetResponse from src.main...")
    from src.main import TweetResponse
    print("Successfully imported TweetResponse!")
    
    # Test creating a TweetResponse
    print("\nTesting TweetResponse creation...")
    try:
        tweet = TweetResponse(
            tweet="This is a test tweet",
            word_count=5,
            sentiment="positive"
        )
        print(f"Successfully created TweetResponse: {tweet}")
        print(f"Tweet: {tweet.tweet}")
        print(f"Word count: {tweet.word_count}")
        print(f"Sentiment: {tweet.sentiment}")
    except Exception as e:
        print(f"Error creating TweetResponse: {e}")
        import traceback
        traceback.print_exc()
    
except ImportError as e:
    print(f"Import error: {e}")
    print("\nCurrent sys.path:")
    for path in sys.path:
        print(f"  {path}")
    
    # Try to find the module
    print("\nLooking for main.py...")
    for root, dirs, files in os.walk('.'):
        if 'main.py' in files:
            print(f"Found main.py at: {os.path.join(root, 'main.py')}")

print("\nTest script completed.")
