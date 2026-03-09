def is_palindrome(s):
    """Return True if the given string is a palindrome, ignoring case and non-alphanumeric characters."""
    import re
    cleaned = re.sub(r'[^A-Za-z0-9]', '', s).lower()
    return cleaned == cleaned[::-1]

if __name__ == "__main__":
    test_strings = ["Racecar", "Hello", "A man, a plan, a canal: Panama"]
    for s in test_strings:
        print(f"{s!r} -> {is_palindrome(s)}")
