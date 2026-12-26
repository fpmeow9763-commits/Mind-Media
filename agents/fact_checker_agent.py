"""Agent that checks consistency and source labeling before the final answer."""
class FactCheckerAgent:
    name = "Fact-checking Agent"

    def run(self, gathered_context):
        return {
            "agent": self.name,
            "instruction": (
                "Before answering, check that every current claim is supported by "
                "a supplied source. Preserve source names and URLs. Mark missing or "
                "conflicting details as unverified. Never turn an editorial review "
                "into an audience rating. Upcoming release dates can change."
            ),
            "context": gathered_context
        }
