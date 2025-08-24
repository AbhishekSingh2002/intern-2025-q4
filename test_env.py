import sys
import os

print("=== Python Environment Test ===")
print(f"Python version: {sys.version}")
print(f"Current working directory: {os.getcwd()}")
print("\nPython path:")
for path in sys.path:
    print(f"  {path}")

print("\n=== Testing imports ===")

def test_import(module_name, display_name=None):
    try:
        __import__(module_name)
        version = sys.modules[module_name].__version__ if hasattr(sys.modules[module_name], '__version__') else "(version not available)"
        print(f"✓ {display_name or module_name}: {version}")
        return True
    except ImportError as e:
        print(f"✗ {display_name or module_name}: Not found ({e})")
        return False

# Test standard library imports
test_import("json")
test_import("unittest")

# Test third-party imports
test_import("pytest", "pytest")
test_import("openai", "OpenAI")
test_import("pydantic", "Pydantic")
test_import("structlog", "Structlog")

# Check for src directory and main.py
print("\n=== Checking project structure ===")
src_path = os.path.join(os.getcwd(), 'src')
main_py = os.path.join(src_path, 'main.py')

def check_file_exists(path, description):
    exists = os.path.exists(path)
    status = "✓" if exists else "✗"
    print(f"{status} {description}: {path}")
    return exists

check_file_exists(src_path, "Source directory")
check_file_exists(main_py, "Main module")

# Try to read main.py if it exists
if os.path.exists(main_py):
    try:
        with open(main_py, 'r', encoding='utf-8') as f:
            first_line = f.readline().strip()
            print(f"\nFirst line of main.py: {first_line}")
    except Exception as e:
        print(f"Error reading main.py: {e}")

print("\n=== Test complete ===")
