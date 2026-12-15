"""LangChain adapters for information capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def tell_time() -> str:
    """Tell the current time."""
    from dobby.capabilities import clock

    clock.tell_time()
    return "Told the current time."


@tool
def tell_date() -> str:
    """Tell today's date and day of the week."""
    from dobby.capabilities import clock

    clock.tell_date()
    return "Told today's date."


@tool
def time_in_city(city: str) -> str:
    """Get the current local time in a specific city/timezone.

    Args:
        city: City or timezone in 'Region/City' format (e.g. 'Asia/Kolkata', 'America/New_York').
    """
    from dobby.capabilities import clock

    clock.time_in_city(city)
    return f"Told time in {city}."


@tool
def tell_joke() -> str:
    """Tell a random joke to make the user laugh."""
    from dobby.capabilities import entertainment

    entertainment.tell_joke()
    return "Told a joke."


@tool
def tell_random_fact() -> str:
    """Share a random interesting fact."""
    from dobby.capabilities import entertainment

    entertainment.tell_random_fact()
    return "Shared a random fact."


@tool
def tell_random_quote() -> str:
    """Share a random inspirational quote."""
    from dobby.capabilities import entertainment

    entertainment.tell_random_quote()
    return "Shared a random quote."


@tool
def play_game() -> str:
    """Open a browser game (Smashkarts.io) for the user to play."""
    import dobby.capabilities.web as searching
    from dobby.audio.speech import speak

    searching.open_url_in_chrome("https://smashkarts.io")
    speak("Opening Smashkarts.io for you.")
    return "Opened a browser game."


@tool
def translate_text(text: str, target_language: str) -> str:
    """Translate text to a target language using AI.

    Args:
        text: The text to translate.
        target_language: The language to translate into (e.g. 'Hindi', 'Spanish', 'French').
    """
    from dobby.capabilities import language

    language.translate_text(text, target_language)
    return f"Translated '{text}' to {target_language}."


@tool
def define_word(word: str) -> str:
    """Look up the definition of a word in the dictionary.

    Args:
        word: The word to define.
    """
    from dobby.capabilities import language

    language.lookup_word(word)
    return f"Looked up definition of '{word}'."


@tool
def calculate(expression: str) -> str:
    """Evaluate a mathematical expression safely.

    Args:
        expression: The math expression to evaluate (e.g. '2 + 3 * 4', '100 / 5').
    """
    from dobby.capabilities import calculator

    calculator.evaluate_expression(expression)
    return f"Calculated: {expression}."


@tool
def draw_house() -> str:
    """Draw a simple house in MS Paint. MS Paint must be open first."""
    from dobby.capabilities import entertainment

    entertainment.draw_home_in_ms_paint()
    return "Drew a house in MS Paint."


@tool
def who_created_you() -> str:
    """Tell the user who created Dobby."""
    from dobby.capabilities import entertainment

    entertainment.who_created_you()
    return "Told user about my creator."


@tool
def who_are_you() -> str:
    """Introduce yourself — tell the user who you are."""
    from dobby.capabilities import entertainment

    entertainment.who_are_you()
    return "Introduced myself."
