# Python Project Template

A well-structured Python project template with proper testing and dependency management.

## Features

- Clean project structure with separate source and test directories
- Comprehensive test suite with unit and integration tests
- Dependency management using requirements.txt
- Environment variable support using python-dotenv
- Structured logging with structlog
- Type validation with Pydantic 2.x
- Error handling and retry mechanisms for API calls

## Prerequisites

- Python 3.8+
- pip (Python package manager)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/intern-2025-q4.git
   cd intern-2025-q4
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   # source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root for any environment variables:
   ```
   # Example:
   # API_KEY=your_api_key_here
   ```

## Project Structure

```
intern-2025-q4/
├── .env                    # Environment variables
├── .gitignore              # Git ignore file
├── README.md               # This file
├── requirements.txt        # Project dependencies
├── src/
│   └── main.py            # Main application code
└── tests/
    ├── test_main.py       # Basic test cases
    └── test_tweet_generator.py  # Comprehensive test suite
```

## Usage

Run the main application with command-line arguments:

```bash
python src/main.py --topic "AI" --tone "excited" --max-words 20
```

## Testing

### Test Suite Overview

The test suite includes:

1. **Unit Tests**
   - Model validation and serialization
   - Input validation and error handling
   - Edge cases for all public methods

2. **Integration Tests**
   - API interaction with mocked responses
   - Environment variable handling
   - Command-line argument parsing

3. **Error Handling**
   - Rate limiting and retries
   - Network timeouts
   - Invalid API keys
   - Malformed responses

### Running Tests

Run all tests:
```bash
pytest -v
```

Run with coverage report:
```bash
pytest --cov=src --cov-report=term-missing
```

Run specific test file:
```bash
pytest tests/test_tweet_generator.py -v
```

Run with detailed output:
```bash
pytest -v -s
```

## Dependencies

- `python-dotenv`: Environment variable management
- `openai`: OpenAI API client
- `pytest`: Testing framework
- `structlog`: Structured logging
- `pydantic`: Data validation and settings
- `pytest-cov`: Test coverage reporting

## License

MIT
