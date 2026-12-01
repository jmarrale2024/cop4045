# Homework 4


# Formula: X_(n+1) = (A * X_n + C) mod M

M = 2 ** 32
A = 22695477
C = 1

# Question 1a:
class RndSeq:
    """Iterator over a sequence of pseudo random numbers """

    def __init__(self, x0: int, n: int):
        """ Initialize the generator """

        if not 0 <= x0 < M:
            raise ValueError(f"didn't satisfy condition: 0 <= x0 < M")
        self.x = x0
        self.n = n
        self.count = 0

    def __iter__(self) -> RndSeq:
        """ Returns the iterator itself """
        return self

    def __next__(self) -> int:
        """ Returns the next pseudo random number in sequence """

        if 0 <= self.n <= self.count:
            raise StopIteration
        self.x = (A * self.x + C) % M
        self.count += 1
        return self.x


# Question 1b:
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


def main():
    """ Prints the first 10 numbers with seed 2 from the class and generator """
    from_class = list(RndSeq(2, 10))
    from_generator = list(rnd_gen(2, 10))
    print("RndSeq(2, 10): ", from_class)
    print("rnd_gen(2, 10): ", from_generator)
    print("Same sequence: ", from_class == from_generator)
    print("Jacob Marrale , 23779685")

if __name__ == "__main__":
    main()