# Homework 3

# Question 2a:
class ParkingPermit:
    """A parking permit sold for a number of months"""

    def __init__(self, owner: str, months: int, fees: dict[str, float]):
        if months <= 0:
            raise ValueError("months must be positive")
        self.owner = owner
        self.months = months
        self.fees = dict(fees) # copy prevents student overlap

    def cost(self) -> float:
        """ Returns the base cost, monthly fee * months bought """
        return self.fees["monthly"] * self.months

    # Question 2d:
    def __str__(self) -> str:
        """ Returns a description of the permit """
        return f"{self.owner}: {self.months} months, ${self.cost():.2f}"

    def __repr__(self) -> str:
        """ Returns a string that could recreate the permit """
        return f"ParkingPermit('{self.owner}', {self.months}, {self.fees})"

# Question 2b:
class StudentPermit(ParkingPermit):
    """A student permit that could cover different registered vehicles"""

    def __init__(self, owner: str, months: int, fees: dict[str, float], vehicles: int = 1):
        """ Initializes a student permit """
        super().__init__(owner, months, fees)
        if vehicles < 1:
            raise ValueError("vehicles must be at least 1")
        self.vehicles = vehicles

    # Question 2c:
    def cost(self) -> float:
        """ Returns monthly fee * months + one time fee per extra vechile """
        extra = (self.vehicles - 1) * self.fees["extra_vehicle"]
        return self.fees["monthly"] * self.months + extra

    # Question 2d:
    def __str__(self) -> str:
        """ Returns a description including vehicle count """
        return (f"Student {self.owner}: {self.months} months, {self.vehicles} vehicles, ${self.cost():.2f}")

    def __repr__(self) -> str:
        """ returns a string that could recreate the permit"""
        return (f"StudentPermit('{self.owner}', {self.months}, {self.fees}, vehicles={self.vehicles})")

# Question 2b:
class FacultyPermit(ParkingPermit):
    """A faculty permit with optional garage access """

    def __init__(self, owner: str, months: int, fees: dict[str, float], garage: bool = False):
        """Initializes a faculty permit """

        super().__init__(owner, months, fees)
        self.garage = garage

    # Question 2c:
    def cost(self) -> float:
        """ Returns monthly fee * months + garage fee per month"""
        monthly = self.fees["monthly"]
        if self.garage:
            monthly += self.fees["garage"]
        return monthly * self.months

    # Question 2d:
    def __str__(self) -> str:
        """ Returns description including garage access """
        if self.garage:
            access = "with garage"
        else:
            access = "no garage"

        return (f"Faculty {self.owner}: {self.months} months, {access}, ${self.cost():.2f}")

    def __repr__(self) -> str:
        """ Returns a string that could recreate the permit """
        return (f"FacultyPermit('{self.owner}', {self.months}, {self.fees}, garage={self.garage})")

# Question 2e:
def summarize_lists(permits: list[ParkingPermit]) -> float:
    """Prints each permit and returns total revenue """

    total = 0.0
    for permit in permits:
        print(permit)
        total += permit.cost()
    return total

# Question 2f:
def main():
    """ Creates a few permits, prints them and shows total revenue """
    student_fees = {"monthly": 25, "extra_vehicle": 10}
    faculty_fees = {"monthly": 40, "garage": 15}

    permits = [
        StudentPermit("James", 4, student_fees),
        StudentPermit("Jake", 2, student_fees, vehicles=3),
        FacultyPermit("Dr. Mike", 12, faculty_fees),
        FacultyPermit("Mr. Chang", 6, faculty_fees, garage=True)
    ]

    print("repr for each permit:")
    for permit in permits:
        print(repr(permit))
    print()
    print()

    print("Permit summary:")
    total = summarize_lists(permits)
    print(f"Total revenue: ${total:.2f}")
    print("Jacob Marrale , 23779685")

if __name__ == "__main__":
    main()