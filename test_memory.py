
from memory import ConversationMemory


def test_add_and_retrieve_messages():
    memory = ConversationMemory()

    memory.add_message("user", "My name is Ishita.")
    memory.add_message("assistant", "Nice to meet you, Ishita!")
    memory.add_message("user", "I am studying BTech IT.")

    history = memory.get_history()

    assert len(history) == 3
    assert history[0]["role"] == "user"
    assert history[0]["message"] == "My name is Ishita."
    assert history[1]["role"] == "assistant"
    assert history[2]["message"] == "I am studying BTech IT."


def test_memory_starts_empty():
    memory = ConversationMemory()

    assert memory.get_history() == []
