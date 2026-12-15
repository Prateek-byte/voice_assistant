"""
Conversational Memory module for Dobby Voice Assistant.
Tracks the short-term context of the user's commands.
"""


class DobbyMemory:
    """Short-term history; the application shares the instance below."""

    def __init__(self, max_history=10):
        self.history = []
        self.max_history = max_history
        self.awake = False

    def add_interaction(self, user_command, assistant_response=None):
        self.history.append({"command": user_command, "response": assistant_response})
        if len(self.history) > self.max_history:
            self.history.pop(0)

    def get_last_command(self):
        if self.history:
            return self.history[-1]["command"]
        return None

    def get_context_string(self):
        """Returns the recent history formatted for an LLM prompt if needed."""
        context = ""
        for i, interaction in enumerate(self.history):
            context += f"User: {interaction['command']}\n"
            if interaction["response"]:
                context += f"Dobby: {interaction['response']}\n"
        return context

    def clear(self):
        self.history = []


# Global singleton instance
memory = DobbyMemory()
