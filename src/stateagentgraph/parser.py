import re


class MermaidGraph:
    def __init__(self, mermaid_code: str):
        self.transitions = {}  # { "Start": [ {to: "Next", condition: "user says yes"} ] }
        self.start_node = None
        self._parse(mermaid_code)

    def _parse(self, code):
        # Regex to capture: NodeA -->|Condition Logic| NodeB
        # Supports: A[Label] -->|Condition| B[Label] or just A -->|Condition| B
        pattern = r'(\w+)(?:\[.*?\])?\s*-->\s*\|(.*?)\|\s*(\w+)(?:\[.*?\])?'
        matches = re.findall(pattern, code)

        if not matches:
            raise ValueError("No valid transitions found. Use syntax: A -->|Condition| B")

        # Assume the first source node mentioned is the START node
        self.start_node = matches[0][0]

        for src, condition, dst in matches:
            if src not in self.transitions:
                self.transitions[src] = []

            self.transitions[src].append({
                "target": dst,
                "condition": condition.strip()
            })

            # Ensure destination exists in dict (even if it's a dead end)
            if dst not in self.transitions:
                self.transitions[dst] = []

    def get_paths(self, node_id):
        return self.transitions.get(node_id, [])