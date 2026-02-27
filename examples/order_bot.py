from stateagentgraph import StateAgent

# 1. Define logic visually (Mermaid)
flow = """
graph TD
    Start -->|User wants to buy| CollectOrder
    Start -->|User has a complaint| Support
    CollectOrder -->|User provides item name| ConfirmStock
    ConfirmStock -->|Stock available| Payment
    ConfirmStock -->|Out of stock| SuggestAlternative
"""

# 2. Initialize
agent = StateAgent(flow)


# 3. Add Logic (The "Backend")
@agent.on("ConfirmStock")
def check_inventory(memory):
    # Simulate a DB check
    print("   [System] Checking Inventory DB...")
    # In a real app, you might set a variable here that the LLM reads next
    return None


@agent.on("Payment")
def process_payment(memory):
    print("   [System] Stripe Payment Processed.")


# 4. Run the Chat Loop
print(f"--- Started at: {agent.current_node} ---")
while True:
    u_input = input("User: ")
    if u_input.lower() == "quit": break

    response = agent.step(u_input)
    print(f"Agent ({agent.current_node}): {response}")