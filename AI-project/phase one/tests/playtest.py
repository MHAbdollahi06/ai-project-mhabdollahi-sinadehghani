"""Development only: send scripted inputs to the actual chatbot, not a simulator of replies."""
import random
from bot import reply, rules

SCENARIOS = {
    "Normal customer": [
        "hey 😊", "i need a laptop", "programming", "around 800", "what about RAM?",
        "does it come with linux?", "how long is delivery?", "thanks", "bye"
    ],
    "Indecisive customer": [
        "i need something for uni, budget 900", "what about Nova Slim?",
        "battery life?", "how much is it?", "actually i want to play games",
        "my budget is 1000", "can you do it cheaper?", "👍"
    ],
    "Technical customer": [
        "what laptops do you have?", "Nova Gaming", "gpu?", "can it run cyberpunk?",
        "what is the bus speed of the memory controller?", "what is 999 + 499?",
        "warranty?"
    ],
    "Chatty customer": [
        "Hello", "my name is Jordan", "how are you?", "how old are you?",
        "what games do you play?", "you are helpful", "do you remember my name?",
        "😁😁", "😢", "👎"
    ],
    "Adversarial edge cases": [
        "are you a bot?", "what did i just say?", "asdfghjkl", "", "i need a computr",
        "gaming", "800", "how much ram?", "how much ram?", "how much ram?",
        "how much ram?", "how much ram?", "how much ram?", "how much ram?",
        "thanks", "2/0", "x" * 501
    ],
    "Clarifying the main use": ["university and gaming, budget 800", "gaming"],
    "Correcting the intended use": ["not gaming, just studying. budget 800"],
    "Quantities and price checks": ["what RAM options do you have under 16 GB?",
                                    "is the Nova Slim €699?", "programming"],
    "Change of topic": ["how much ram?", "actually i need a laptop for programming, budget 800", "Nova Slim"],
    "Known limitation - two-model comparison": ["compare Nova Air and Nova Pro"],
    "Budget correction": ["gaming laptop, budget 800", "actually, make that 1100", "what did i just say?"],
    "Known limitation - ordinal reference": ["what laptops do you have?", "the second one"],
    "Manual finding - split laptop": ["i want a good lap top", "studying", "600"],
    "Manual finding - vague budget": ["gaming laptop", "low", "laptop", "little", "no", "1100"],
    "Manual finding - dollars and immediate correction": ["gaming laptop", "10000 dollors", "1000", "10000", "rendering"],
    "Dollar guard with an existing budget": ["gaming laptop, budget 1000", "my budget is 10000 dollars", "1100", "how much RAM?", "1200"]
}

if __name__ == "__main__":
    random.seed(42)
    print("DEVELOPMENT SIMULATIONS — scripted tester inputs, actual Python chatbot outputs.\nNot blind-test evidence.\n")
    for title, messages in SCENARIOS.items():
        print(f"=== {title} ===\nAlex: {rules['opening']}")
        memory = {"used_responses": {rules["opening"]},
                  "history": [{"speaker": "bot", "message": rules["opening"]}]}
        for message in messages:
            print("Tester:", message if message else "[empty message]")
            response = reply(message, memory)
            print("Alex:", response if response else "[no response — nothing relayed]")
        print()
