import pathlib
import unittest

class CapacityTest(unittest.TestCase):
    def test_demand_fits_capacity(self):
        capacity = int(pathlib.Path("capacity.txt").read_text().strip())
        demand = int(pathlib.Path("demand.txt").read_text().strip())
        self.assertLessEqual(demand, capacity, "Demand exceeds capacity")

if __name__ == "__main__":
    unittest.main()
