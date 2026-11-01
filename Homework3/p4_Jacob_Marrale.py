# Homework 3

import os

# testif function used to test all parts
def testif(b, testname, msgOK="", msgFailed=""):
    """Function used for testing.
    param b: boolean, normally a tested condition: true if test passed, false
    otherwise
    param testname: the test name
    param msgOK: string to be printed if param b==True ( test condition true)
    param msgFailed: string to be printed if param b==False
    returns b
    """
    if b:
        print("Success: "+ testname + "; " + msgOK)
    else:
        print("Failed: "+ testname + "; " + msgFailed)
    return b

# helper functions for questions
def _read_text(filename: str) -> str:
    """ Returns all of the file as a string """
    with open(filename, "r", encoding="utf-8") as file:
        return file.read()

def _write_text(filename: str, text: str):
    """ Overwrites file with text """
    with open(filename, "w", encoding="utf-8") as file:
        file.write(text)

# Question 4a: 
def ed_read(filename: str, start: int = 0, to: int = -1) -> str: # can't use "from" like in question cause its a python keyword
    """ Returns the file content based on these parameters (start, to) """
    if start < 0:
        raise ValueError(f"start must be greater than 0, got {start}")
    if to != -1 and to < start:
        raise ValueError(f"to must not be smaller than start, to: ({to}) start: ({start})")
    text = _read_text(filename)
    if to == -1:
        return text[start:]
    if to > len(text):
        raise IndexError(f"(to: {to}), file length exceeded! (length{len(text)}) ")
    return text[start:to]

# Question 4a:
def ed_find(filename: str, search_str: str) -> list[int]:
    """Returns the positions where search_str occurs in the file """
    if search_str == "":
        raise ValueError("search_str can't be empty")
    text = _read_text(filename)
    positions = []
    pos = text.find(search_str)
    while pos != -1:
        positions.append(pos)
        pos = text.find(search_str, pos + len(search_str))
    return positions

# Question 4a:
def ed_replace(filename: str, search_str: str, replace_with: str, occurrence: int = -1) -> int:
    """ Replaces search_str with replace_with in file """
    if search_str == "":
        raise ValueError(f"occurrence must be -1 or >= 0, got {occurrence}")
    text = _read_text(filename)
    if occurrence == -1:
        count = text.count(search_str)
        new_text = text.replace(search_str, replace_with)
    else:
        positions = ed_find(filename, search_str)
        if occurrence >= len(positions):
            return 0
        pos = positions[occurrence]
        new_text = text[:pos] + replace_with + text[pos + len(search_str):]
        count = 1
    if count > 0:
        _write_text(filename, new_text)
    return count

# Question 4a:
def ed_append(filename: str, string: str) -> int:
    """ Appends string to the end of the file, creates the file if needed """
    with open(filename, "a", encoding="utf-8") as file:
        return file.write(string)

# Question 4b:
_TEST_FILE = os.path.join(os.path.dirname(__file__), "ed_test.txt")

# Question 4b:
def test_ed_find():
    """ Unit tests for ed_find using testif() """
    _write_text(_TEST_FILE, "01234567890123456789")
    testif(ed_find(_TEST_FILE, "345") == [3, 13], "find two occurances", "success", "failed")
    testif(ed_find(_TEST_FILE, "356") == [], "find none", "success", "failed")
    testif(ed_find(_TEST_FILE, "0") == [0, 10], "find at position 0", "success", "failed")
    testif(ed_find(_TEST_FILE, "9") == [9, 19], "find at the end", "success", "failed")

    try:
        ed_find(_TEST_FILE, "")
        testif(False, "find empty string to raise ValueError", "success", "failed")
    except ValueError:
        testif(True, "find empty string raise Value Error", "success", "failed")
    try:
        ed_find("no_file.txt", "345")
        testif(False, "find missing file raises", "success", "failed")
    except FileNotFoundError:
        testif(True, "find missing file raises FileNotFoundError", "success", "failed")

def test_ed_replace():
    """ Unit tests for ed_replace using testif() """
    _write_text(_TEST_FILE, "01234567890123456789")
    count = ed_replace(_TEST_FILE, "345", "ABCDE", 1)
    testif(count == 1, "replace second occurrence count", "success", "failed")
    testif(ed_read(_TEST_FILE) == "0123456789012ABCDE6789", "replace second occurrence", "success", "failed")

    _write_text(_TEST_FILE, "01234567890123456789")
    count = ed_replace(_TEST_FILE, "345", "ABCDE")
    testif(count == 2, "replace all count", "success", "failed")
    testif(ed_read(_TEST_FILE) == "012ABCDE6789012ABCDE6789", "replace all content", "success", "failed")

    _write_text(_TEST_FILE, "01234567890123456789")
    count = ed_replace(_TEST_FILE, "345", "ABCDE", 5)
    testif(count == 0, "occurrence beyond last returns 0", "success", "failed")
    testif(ed_read(_TEST_FILE) == "01234567890123456789", "occurrence beyond last leaves file unchagned", "success", "failed")

    count = ed_replace(_TEST_FILE, "zzz", "ABCDE")
    testif(count == 0, "replace not found returns 0", "success", "failed")
    try:
        ed_replace("no_file.txt", "345", "ABCDE")
        testif(False, "replace missing file raises", "success", "failed")
    except FileNotFoundError:
        testif(True, "replace missing file raises FileNotFoundError", "success", "failed")


# Question 4c:
def main():
    """Shows every ed function on a small file, then runs unit tests """
    fn = os.path.join(os.path.dirname(__file__), "file1.txt")
    if os.path.exists(fn):
        os.remove(fn)


    print("append:", ed_append(fn, "0123456789")) # creates file
    print("append:", ed_append(fn, "0123456789")) # 01234567890123456789
    print("read 3...9", ed_read(fn, 3, 9)) # 345678
    print("read 3...end:", ed_read(fn, 3)) # 34567890123456789
    print("find 345:", ed_find(fn, "345")) # [3, 13]
    print("find 356:", ed_find(fn, "356")) # []
    print("replace occurrence 1:", ed_replace(fn, "345", "ABCDE", 1))
    print("replace all:", ed_replace(fn, "345", "ABCDE")) # 0123456789012ABCDE6789
    _write_text(fn, "01234567890123456789") # reset
    print("replace all:", ed_replace(fn, "345", "ABCDE"))
    print("file now:", ed_read(fn)) # 012ABCDE6789012ABCDE6789
    try:
        ed_read(fn, 0, 100)
    except IndexError as error:
        print("read past end raises IndexError:", error)

    print()
    test_ed_find()
    test_ed_replace()
    print("Jacob Marrale , 23779685")

if __name__ == "__main__":
    main()