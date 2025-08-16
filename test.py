# test.py
# A simple test file

def hello_world():
    """Returns a greeting message."""
    return "Hello, World!"

def add_numbers(a, b):
    """Adds two numbers and returns the result."""
    return a + b

if __name__ == "__main__":
    print(hello_world())
    print(f"2 + 3 = {add_numbers(2, 3)}")
