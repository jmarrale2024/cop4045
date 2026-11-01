# Homework 3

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

# Question 1a:
class NVector:
    """ N-dimensional vector of real numbers stored in a list

        Attributes:
            _elements: The list holding the vectors elements, 
            access elements through indexing (v[i]) and len(v)
    """

    # Question 1a and 1b:
    def __init__(self, *args: float | list | tuple):
        """ Initializes the vector from a sequence of numbers
        """

        if len(args) == 0:
            raise TypeError("NVector requires at lest one argument")
        if len(args) == 1:
            elements = list(args[0])
        else:
            elements = list(args)
        for value in elements:
            if not isinstance(value, (int, float)):
                raise TypeError(f"Vector elements must be numbers")
        self._elements = elements

    # Question 1c:
    def __len__(self) -> int:
        """ Returns the number of elements of the vector """
        return len(self._elements)

    # Question 1d: 
    def __getitem__(self, index: int) -> float:
        """ Returns the element at position index """
        if not isinstance(index, int):
            raise TypeError("NVector indexes must be integers")
        return self._elements[index]

    # Question 1e:
    def __setitem__(self, index: int, value: float):
        """ Assigns value to the element position index """
        if not isinstance(index, int):
            raise TypeError("NVector indexes must be integers")
        if not isinstance(value, (int, float)):
            raise TypeError("Vector elements must be numbers")
        self._elements[index] = value

    # Question 1f:
    def __str__(self) -> str:
        """ Returns the vector as a string """
        return f"NVector({self._elements})"

    # Question 1g: 
    def __eq__(self, other: object) -> bool:
        """ Returns True if other is an NVector with the same elements """
        if not isinstance(other, NVector):
            return False
        return self._elements == other._elements

    def __ne__(self, other: object) -> bool:
        """ Returns True if other is not an equal NVector """
        return not self == other

    # Question 1h:
    def __add__(self, other: "NVector | float") -> "NVector":
        """ Adds another NVector element wise or a number to every element """
        if isinstance(other, NVector):
            if len(self) != len(other):
                raise ValueError("Cannot add vectors of different dimensions")
            return NVector([a + b for a, b in zip(self._elements, other._elements)])

        if isinstance(other, (int, float)):
            return NVector([a + other for a in self._elements])
        raise TypeError(f"Can't add NVector and {type(other).__name__}")

    def __radd__(self, other: float) -> "NVector":
        """ Handles number + NVector """
        return self + other

    # Question 1i:
    def __mul__(self, other: "NVector | float") -> float:
        """ computes the dot product with an NVector  """
        if isinstance(other, NVector):
            if len(self) != len(other):
                raise ValueError("Cannot multiply vectors of different dimensions") # linear algebra basics, not mentioned in question but I included it
            return sum(a * b for a, b in zip(self._elements, other._elements))
        if isinstance(other, (int, float)):
            return sum(a * other for a in self._elements)
        raise TypeError(f"Can't multiply NVector and {type(other).__name__}")

    def __rmul__(self, other: float) -> float:
        """ Handles number * NVector by reusing __mul__ method """
        return self * other

    # Question 1j:
    @classmethod
    def zeros(cls, n: int) -> "NVector":
        """ Returns a new n dimension vector with every element 0"""
        if n < 0:
            raise ValueError("Dimension cannot be negative")
        return cls([0] * n)


# Question 1k:
def main():
    """Tests NVector with testif"""
    # Question 1a and 1b tests:
    v = NVector([3, 0, 1, -1])
    testif(len(v) == 4, "list contructor", "success", "failed")
    t = NVector((3, 0, 1, -1))
    testif(t == v, "tuple contructor", "success", "failed")
    w = NVector(3, 0, 1, -1)
    testif(w == v, "varargs contructor", "success", "failed")
    source = [1, 2, 3]
    copied = NVector(source)
    source[0] = 99
    testif(copied[0] == 1, "constructor copies list", "success", "failed")

    try:
        NVector(5)
        testif(False, "scalar should raise type error", "success", "failed")
    except TypeError:
        testif(True, "scalar arg raise TypeError", "success", "failed")

    # Question 1c test:
    testif(len(NVector.zeros(7)) == 7, "len method", "success", "failed")

    # Question 1d tests:
    testif(v[1] == 0, "getitem method", "success", "failed")
    testif(v[-2] == 1, "negative getitem", "success", "failed")
    try:
        v[10]
        testif(False, "bad index should raise Index error", "success", "failed")
    except IndexError:
        testif(True, "bad index raises IndexError", "success", "failed")

    # Question 1e tests:
    x = NVector(1, 2, 3, 4)
    x[3] = 10
    testif(x[3] == 10, "setitem method", "success", "failed")
    x[-1] = 7
    testif(x[3] == 7, "negative setitem", "success", "failed")

    # Question 1f test:
    testif(str(v) == "NVector([3, 0, 1, -1])", "str method", "success", "failed")

    # Question 1g tests:
    testif(v == NVector(3, 0, 1, -1), "eq method", "success", "failed")
    testif(v != NVector(3, 0, 1, 2), "ne method", "success", "failed")
    testif(not v == [3, 0, 1, -1], "eq with non NVector", "success", "failed")

    # Question 1h tests:
    testif(v + NVector([1, 2, 3, 4]) == NVector ([4, 2, 4, 3]), "vector add", "success", "failed")
    testif(v + 10 == NVector([13, 10, 11, 9]), "scalar add", "success", "failed")
    testif(10 + v == NVector([13, 10, 11, 9]), "radd method", "success", "failed")

    # Question 1i tests:
    testif(v * NVector([1, 2, 3, 4]) == 2, "dot product", "success", "failed")
    testif(v * 2 == 6, "scalar * ", "success", "failed")
    testif(2 * v == 6, "rmul method", "success", "failed")

    # Question 1j test:
    testif(NVector.zeros(3) == NVector(0, 0, 0), "Zeros method", "success", "failed")

    print("Jacob Marrale , 23779685")

if __name__ == "__main__":
    main()