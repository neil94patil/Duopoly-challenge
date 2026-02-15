import unittest
from duopoly import initialize_state, update_online_mean, p, MAX_PRICE, MIN_PRICE

class TestDuopoly(unittest.TestCase):

    def test_ring_buffer_rollover(self):
        """
        Test that the sales_buffer ring buffer keeps only the last MAX_HISTORY items
        """
        state = initialize_state()
        # Fill more than MAX_HISTORY
        for i in range(25):
            state["sales_buffer"].append(i)
        self.assertEqual(len(state["sales_buffer"]), 20)
        self.assertEqual(state["sales_buffer"][0], 5)  # Oldest should be 5

    def test_online_mean_update(self):
        """
        Test that the online mean updates correctly
        """
        state = initialize_state()
        data = [10, 20, 30]
        for val in data:
            update_online_mean(state, val)
        expected_mean = sum(data)/len(data)
        self.assertAlmostEqual(state["mean_demand"], expected_mean)

    def test_price_bounds(self):
        """
        Test that the returned price is clipped between MIN_PRICE and MAX_PRICE
        """
        state = initialize_state()
        # Prepare proper 2D price history: [own prices, competitor prices]
        prices_history = [[MAX_PRICE + 50], [12]]
        demand_history = [0]

        # Force price above MAX_PRICE
        state["price"] = MAX_PRICE + 50
        price, _ = p(1, 2, prices_history, demand_history, True, state)
        self.assertLessEqual(price, MAX_PRICE)

        # Force price below MIN_PRICE
        state["price"] = MIN_PRICE - 50
        price, _ = p(1, 2, [[MIN_PRICE - 50], [12]], [0], True, state)
        self.assertGreaterEqual(price, MIN_PRICE)

    def test_inventory_sold_out(self):
        """
        Test that if inventory is zero, price returned is MAX_PRICE
        """
        state = initialize_state()
        state["inventory"] = 0
        # Provide proper 2D price history
        price, _ = p(1, 2, [[10], [12]], [0], True, state)
        self.assertEqual(price, MAX_PRICE)

if __name__ == "__main__":
    unittest.main()
