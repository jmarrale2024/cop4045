# Homework 3

import time
import turtle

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

# Question 5a:
def _draw_veins(level: int, length: float):
    """ Recursively draw a line segement with a vein on each side """
    if level == 0:
        turtle.forward(length)
        turtle.backward(length)
        return
    turtle.forward(length)
    turtle.left(45)
    _draw_veins(level - 1, length * 0.6)
    turtle.right(90)
    _draw_veins(level - 1, length * 0.6)
    turtle.left(45)
    _draw_veins(level - 1, length * 0.7)
    turtle.backward(length)

def draw_leaf_straight(level: int, petiole: float):
    """ Draw vertical leaf skeleton, a petiole and recursive veins """
    turtle.setup(600, 720)
    turtle.delay(0)
    turtle.speed(0)
    turtle.hideturtle()
    turtle.up()
    turtle.goto(0, -330)
    turtle.setheading(90) # turn left 90 degrees from east
    turtle.down()
    turtle.forward(petiole)
    _draw_veins(level, petiole)
    turtle.backward(petiole)

# Question 5b:
_DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def strB(n: int, base: int = 10) -> str:
    """ Returns n written in the given base using A-Z for digits above 9"""
    if n < 0:
        raise ValueError(f"n must be not negative, got {n}")
    if not 2 <= base <= 26:
        raise ValueError(f"base must be between 2 and 26, got {base}")
    if n < base:
        return _DIGITS[n]
    return strB(n // base, base) + _DIGITS[n % base]

# Question 5c:
def Cnk(n: int, k: int) -> int:
    """ Returns n-k by recursions, no memoization """
    if not 0 <= k <= n:
        raise ValueError(f"need 0 <= k <= n, got n={n}, k={k}")
    if k == 0 or k == n:
        return 1
    return Cnk(n - 1, k - 1) + Cnk(n - 1, k)

def Cnk_m(n: int, k: int, memo: dict | None = None) -> int:
    """ Returns n-k by recursion with memoization """
    if not 0 <= k <= n:
        raise ValueError(f"need 0 <= k <= n, got n={n}, k={k}")
    if memo is None:
        memo = {}
    if k == 0 or k == n:
        return 1
    if (n, k) in memo:
        return memo[(n, k)]
    result = Cnk_m(n - 1, k - 1, memo) + Cnk_m(n - 1, k, memo)
    memo[(n, k)] = result
    return result

def run_Cnk(n: int, k: int):
    """ prints C(n, k) from Cnk_m and how long it took """
    start = time.perf_counter()
    result = Cnk_m(n, k)
    elapsed = time.perf_counter() - start
    print(f"C({n}, {k}) = {result} (memoized, {elapsed:.6f} s)")

# Question 5d:
def make_pairs(seq1: list, seq2: list, acc: list | None = None) -> list:
    """ Returns a list of (x, y) tuples pairing seq1 and seq2 by index """
    if acc is None:
        acc = []
    if not seq1 or not seq2:
        return acc
    return make_pairs(seq1[1:], seq2[1:], acc + [(seq1[0], seq2[0])])

# Question 5c:
def test_strB():
    """ Four unit tests for strB """
    testif(strB(0) == "0", "strB zero", "success", "failed")
    testif(strB(1024, base=16) == "400", "strB 1024 base 16", "success", "failed")
    testif(strB(100, base=2) == "1100100", "strB 100 base 2", "success", "failed")
    testif(strB(123456789, base=26) == "AA44A1", "strB base 26", "success", "failed")

def test_Cnk_m():
    """ Four unit tests for Cnk_m (values confirmed with online calculator, https://www.omnicalculator.com/math/binomial-coefficient) """
    testif(Cnk_m(5, 2) == 10, "C(5,2)", "success", "failed")
    testif(Cnk_m(10, 0) == 1 and Cnk_m(10, 10) == 1, "C(n,0) and C(n,n)", "success", "failed")
    testif(Cnk_m(20, 10) == 184756, "C(20,10)", "success", "failed")
    testif(Cnk_m(60, 30) == 118264581564861424, "C(60,30)", "success", "failed")

def test_make_pairs():
    """ Five unit tests for make_pairs, including boundary cases """
    testif(make_pairs([1, 2, 3], [4, 5, 6]) == [(1, 4), (2, 5), (3, 6)], "equal lengths", "success", "failed")
    testif(make_pairs([1, 2, 3], [4, 5]) == [(1, 4), (2, 5)], "second shorter", "success", "failed")
    testif(make_pairs([1, 2, 3], [4, 5, 6, 7, 8, 9]) == [(1, 4), (2, 5), (3, 6)], "first shorter", "success", "failed")
    testif(make_pairs([], [4, 5, 6]) == [], "first empty", "success", "failed")
    testif(make_pairs([1, 2, 3], []) == [], "second empty", "success", "failed")

def main():
    """ Runs the unit tests, shows the functions, draws the leaf """
    test_strB()
    test_Cnk_m()
    test_make_pairs()
    print()
    print("strB(255, 16) =", strB(255, 16))
    print("strB(2026, 7) =", strB(2026, 7))
    run_Cnk(100, 50)
    print("make_pairs(['a', 'b'], [1, 2, 3]) =", make_pairs(['a', 'b'], [1, 2, 3]))
    print("Jacob Marrale , 23779685")

    draw_leaf_straight(6, 120)
    turtle.done()

if __name__ == "__main__":
    main()