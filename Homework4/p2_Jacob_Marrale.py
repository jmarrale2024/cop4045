# Homework 4

import functools
import itertools

# Formula: X_(n+1) = (A * X_n + C) mod M

M = 2 ** 32
A = 22695477
C = 1

def rnd_gen(x0: int, n: int) -> Iterator:
    """Generates the same pseudo random sequence as RndSeq"""

    if not 0 <= x0 < M:
        raise ValueError(f"didn't satisfy condition: 0 <= x0 < M")
    x = x0
    count = 0
    while n < 0 or count < n:
        x = (A * x + C) % M
        count += 1
        yield x


# Question 2a:
def gen_rndtup(m: int):
    """ Generates an infinite sequence of tuples (a, b) , 0 <= a <= b < m """

    if m <= 0:
        raise ValueError(f"m must be positive")
    numbers = rnd_gen(1, -1)
    while True:
        a = next(numbers) % m
        b = next(numbers) % m
        if a <= b:
            yield (a, b)


def main():
    """ Run the code for parts b-e """

    # Question 2b:
    big_sums = itertools.filterfalse(lambda t: t[0] + t[1] < 6, gen_rndtup(10))
    print("2b: ", list(itertools.islice(big_sums, 8)))

    # Question 2c: 
    a_values = (x % 101 for x in rnd_gen(1, -1))
    b_values = (x % 101 for x in rnd_gen(2, -1))
    ordered = ((a, b) for a, b in zip(a_values, b_values) if a <= b)
    print("2c: ", end=" ")
    for i, pair in zip(range(8), ordered):
        print(pair, end=" ")
    print()

    # Question 2d:
    in_range = map(lambda x: x % 101, rnd_gen(1, -1))
    divisible = filter(lambda x: x % 13 == 0, in_range)
    print("2d: ", list(itertools.islice(divisible, 10)))

    # Question 2e:
    chosen = itertools.islice(filter(lambda t: t[0] + t[1] >= 5, gen_rndtup(10)), 10)
    total = functools.reduce(lambda s, t: tuple(map(lambda x, y: x + y, s, t)), chosen)
    print("2e: ", total)

    print("Jacob Marrale , 23779685")

if __name__ == "__main__":
    main()