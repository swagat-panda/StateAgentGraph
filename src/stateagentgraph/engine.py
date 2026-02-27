import os
import openai
from typing import Callable, Dict, Any
from .parser import MermaidGraph
from .schema import NavigationResult


class StateAgent:
    def __init__(self, mermaid_flow: str, api_key: str = None, model: str = "gpt-4o"):
        self.graph = MermaidGraph(mermaid_flow)
        self.current_node = self.graph.start_node
        self.memory: Dict[str, Any] = {}  # Shared context
        self.handlers: Dict[str, Callable] = {}  # Function registry

        self.client = openai.OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.model = model

    def on(self, node_id: str):
        """Decorator to register a function for a specific node."""

        def decorator(func):
            self.handlers[node_id] = func
            return func

        return decorator

    def step(self, user_input: str) -> str:
        """
        1. Analyzes current node's outgoing paths.
        2. Asks LLM to pick the path based on user_input.
        3. Updates state and runs handlers.
        """
        paths = self.graph.get_paths(self.current_node)

        # Case: End of flow (Leaf Node)
        if not paths:
            return "Workflow complete."

        # 1. Construct Prompt for the "Governor"
        paths_text = "\n".join([
            f"- Target: '{p['target']}' (Rule: {p['condition']})"
            for p in paths
        ])

        system_prompt = f"""
        You are the Governor of a State Machine.
        Current Node: {self.current_node}

        AVAILABLE TRANSITIONS:
        {paths_text}

        INSTRUCTIONS:
        1. Analyze the user's input.
        2. Select the 'next_node_id' that strictly matches the transition rule.
        3. If no rule matches, stay on '{self.current_node}' and ask for clarification.
        4. Provide a natural 'response_to_user'.
        """

        # 2. Call LLM with Structured Output
        response = self.client.beta.chat.completions.parse(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ],
            response_format=NavigationResult
        )
        result = response.choices[0].message.parsed

        # 3. State Transition Logic
        # Security check: Ensure LLM didn't hallucinate a node ID
        valid_targets = [p['target'] for p in paths]

        if result.next_node_id in valid_targets:
            previous_node = self.current_node
            self.current_node = result.next_node_id

            # 4. Trigger Action (if defined for the new node)
            if self.current_node in self.handlers:
                # Execute the python function, passing the memory/context
                handler_response = self.handlers[self.current_node](self.memory)
                if handler_response:
                    # Optional: Allow handler to override the LLM's message
                    return handler_response

        return result.response_to_user