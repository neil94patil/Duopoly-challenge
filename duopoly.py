
import numpy as np
from collections import deque

# Configuration

INITIAL_INVENTORY = 80
SEASON_LENGTH = 100
MAX_HISTORY = 20

BASE_PRICE = 10.0
MIN_PRICE = 1.0
MAX_PRICE = 100.0

# Initialize State

def initialize_state():
    return {
        "inventory": INITIAL_INVENTORY,
        "price": BASE_PRICE,

        # Ring buffers (bounded memory)
        "sales_buffer": deque(maxlen=MAX_HISTORY),
        "comp_price_buffer": deque(maxlen=MAX_HISTORY),

        # Online mean tracking
        "mean_demand": 0.0,
        "n_obs": 0
    }

# Online Mean Update (O(1))

def update_online_mean(state, new_value):
    state["n_obs"] += 1
    delta = new_value - state["mean_demand"]
    state["mean_demand"] += delta / state["n_obs"]

# Main Required Function p
def p(
    current_selling_season: int,
    selling_period_in_current_season: int,
    prices_historical_in_current_season,
    demand_historical_in_current_season,
    competitor_has_capacity_current_period_in_current_season: bool,
    information_dump=None,
):

    if information_dump is None:
        state = initialize_state()
    else:
        state = information_dump


    # Cold Start Handling

    if selling_period_in_current_season == 1:
        # First period of season
        return state["price"], state

    # Update Inventory + Online Stats

    last_demand = demand_historical_in_current_season[-1]

    # Reduce inventory safely
    state["inventory"] = max(0, state["inventory"] - last_demand)

    # Update ring buffer
    state["sales_buffer"].append(last_demand)

    # Update incremental mean
    update_online_mean(state, last_demand)

    # Update competitor price buffer
    competitor_prices = prices_historical_in_current_season[1]
    last_comp_price = competitor_prices[-1]
    state["comp_price_buffer"].append(last_comp_price)

    # If Inventory Sold Out → Stop Selling

    if state["inventory"] <= 0:
        return MAX_PRICE, state

    # Inventory Pacing

    periods_left = max(
        1,
        SEASON_LENGTH - selling_period_in_current_season + 1
    )

    target_sales = state["inventory"] / periods_left

    avg_demand = state["mean_demand"]

    price = state["price"]

    if state["n_obs"] > 0:
        if avg_demand > target_sales:
            price *= 1.5  # selling too fast
        elif avg_demand < target_sales:
            price *= 0.50  # selling too slow

    # Competitor Anchoring (Recent Only)

    if len(state["comp_price_buffer"]) > 0:
        avg_comp_price = np.mean(state["comp_price_buffer"])
        price = 0.5 * price + 0.5 * avg_comp_price


    #  Competitor Out of Stock Advantage

    if not competitor_has_capacity_current_period_in_current_season:
        price *= 1.10  # raise price if competitor sold out

    #  Safe Bounds To Keep Price Within Range

    price = float(np.clip(price, MIN_PRICE, MAX_PRICE))

    state["price"] = price

    return price, state
