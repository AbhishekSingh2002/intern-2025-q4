import sys
import os
import subprocess

def run_tests():
    # Set the PYTHONPATH to include the src directory
    src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'src'))
    os.environ['PYTHONPATH'] = src_dir + os.pathsep + os.environ.get('PYTHONPATH', '')
    
    # Run pytest with the test file
    cmd = [sys.executable, '-m', 'pytest', 'tests/test_main.py', '-v', '-s']
    
    print(f"Running command: {' '.join(cmd)}")
    print(f"PYTHONPATH: {os.environ.get('PYTHONPATH', '')}")
    
    try:
        result = subprocess.run(
            cmd,
            cwd=os.path.dirname(os.path.abspath(__file__)),
            check=True,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        print("=== STDOUT ===")
        print(result.stdout)
        if result.stderr:
            print("=== STDERR ===")
            print(result.stderr)
        return 0
    except subprocess.CalledProcessError as e:
        print(f"Tests failed with return code {e.returncode}")
        print("=== STDOUT ===")
        print(e.stdout)
        print("=== STDERR ===")
        print(e.stderr)
        return e.returncode

if __name__ == "__main__":
    sys.exit(run_tests())
