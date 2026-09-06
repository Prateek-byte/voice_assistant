"""
Conversational Memory module for Dobby Voice Assistant.
Tracks the short-term context of the user's commands.
"""

class DobbyMemory:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DobbyMemory, cls).__new__(cls)
            cls._instance.history = []
            cls._instance.max_history = 10
            cls._instance.awake = False # For Wake Word mode
        return cls._instance

    def add_interaction(self, user_command, assistant_response=None):
        self.history.append({
            "command": user_command,
            "response": assistant_response
        })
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
