import numpy as np
from duopoly import p, initialize_state

# Config
SEASON_LENGTH = 100
BASE_COMP_PRICE = 12.0
COMP_MAX_INVENTORY = 80  # Max inventory for competitor

np.random.seed(42)


def simulate_season():
    state = initialize_state()

    # Prices history: [own prices, competitor prices]
    prices_history = [
        [10.0],              # prices start at BASE_PRICE
        [BASE_COMP_PRICE]    # Competitor prices start at BASE_COMP_PRICE
    ]

    demand_history = []

    # start the competitor inventory
    comp_inventory = COMP_MAX_INVENTORY

    total_revenue = 0.0
    comp_total_revenue = 0.0

    for t in range(1, SEASON_LENGTH + 1):


        # Calculate the Competitor Demand

        comp_demand = max(0, int(np.random.normal(10 - 0.5 * (prices_history[1][-1] - 10), 2)))
        comp_demand = min(comp_demand, comp_inventory)
        comp_inventory = max(0, comp_inventory - comp_demand)

        comp_in_stock_bool = comp_inventory > 0

        last_comp_price = prices_history[1][-1]
        comp_price = max(1.0, last_comp_price + np.random.normal(0, 0.5))
        prices_history[1].append(comp_price)


        price, state = p(
            current_selling_season=1,
            selling_period_in_current_season=t,
            prices_historical_in_current_season=prices_history,
            demand_historical_in_current_season=demand_history,
            competitor_has_capacity_current_period_in_current_season=comp_in_stock_bool,
            information_dump=state
        )

        # Calculate our demand
        demand = max(0, int(np.random.normal(10 - 0.5 * (price - 10), 2)))
        demand = min(demand, state['inventory'])
        demand_history.append(demand)

        prices_history[0].append(price)

        period_revenue = price * demand
        total_revenue += period_revenue

        comp_period_revenue = comp_price * comp_demand
        comp_total_revenue += comp_period_revenue


        # Print Period Info

        print(
            f"Period {t:02d} | "
            f"Your Price: {price:.2f} | Demand: {demand} | Inventory: {state['inventory']} | "
            f"Revenue: {period_revenue:.2f} | "
            f"Comp Price: {comp_price:.2f} | Comp Demand: {comp_demand} | Comp Inventory: {comp_inventory}"
        )

    # Print summary of total revenue of us and competitor
    print("\n" + "=" * 60)
    print(f"FINAL RESULTS AFTER {SEASON_LENGTH} PERIODS")
    print("=" * 60)
    print(f"Your Total Revenue:        {total_revenue:.2f}")
    print(f"Competitor Total Revenue:  {comp_total_revenue:.2f}")
    print(f"Remaining Your Inventory:  {state['inventory']}")
    print(f"Remaining Comp Inventory:  {comp_inventory}")
    print("=" * 60)


if __name__ == "__main__":
    simulate_season()
