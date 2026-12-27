"""50 scripted development conversations, sent to Alex's actual reply() function.

Usage: python playtest_50.py > playtest-transcripts-50.txt
The scripts are synthetic customer inputs, not human participant data.
Only the customer side is authored here; the bot generates every reply.
"""
import random
from bot import reply, rules

# A separate fresh memory and a reproducible seed are used for each chat.
# Some scripts deliberately test limitations; the inputs do not adapt to replies.
SCENARIOS = [
    # Ordinary shopping
    ("Shopping", "University student", ["hi", "i need a laptop", "university", "700", "how much ram?", "thanks"]),
    ("Shopping", "Office work on a tight budget", ["Hello there", "which laptop should i buy?", "office", "450", "delivery?", "bye"]),
    ("Shopping", "Programming and storage", ["hey", "i need a laptop for coding", "around 800", "what storage does it have?", "can i get linux?", "thx"]),
    ("Shopping", "Travel and portability", ["looking for a laptop for travel", "€750", "how heavy is it?", "battery life?", "is it in stock?"]),
    ("Shopping", "Light gaming", ["i want a laptop for casual gaming", "up to 850", "graphics?", "can it run minecraft?", "warranty?"]),
    ("Shopping", "Gaming, adequate budget", ["looking for a gaming laptop", "1100", "what gpu?", "how much does it cost?", "can you do it cheaper?"]),
    ("Shopping", "Gaming, inadequate budget", ["gaming laptop, budget 800", "is it available?", "what alternatives do you have?", "i do not need a laptop anymore", "ok thanks"]),
    ("Shopping", "Video editing", ["i need a laptop for video editing", "budget 1400", "processor?", "RAM?", "how long does delivery take?"]),
    ("Shopping", "Budget before purpose", ["my budget is €1,000", "programming", "which model is that?", "how much is it?", "thanks"]),
    ("Shopping", "Browsing the catalog", ["what laptops do you have?", "Nova Air", "price?", "Nova Slim", "weight?", "returns?"]),

    # Catalog and store facts
    ("Catalog", "Air specifications", ["Nova Air", "cpu?", "how much ram?", "storage?", "screen?", "price?"]),
    ("Catalog", "Slim specifications", ["Nova Slim", "processor?", "how much memory?", "battery?", "weight?", "price?"]),
    ("Catalog", "Core specifications", ["Nova Core", "specs?", "graphics?", "disk space?", "how heavy is it?", "how much is it?"]),
    ("Catalog", "Gaming specifications", ["Nova Gaming", "gpu?", "RAM?", "screen size?", "battery life?", "cost?"]),
    ("Catalog", "Pro specifications", ["Nova Pro", "specifications?", "processor?", "graphics card?", "storage?", "price?"]),
    ("Catalog", "Shop policies", ["is it in stock?", "what's your warranty?", "how long is delivery?", "can i return it?", "can you negotiate?", "Windows or Linux?"]),
    ("Catalog", "Specification before model selection", ["how much RAM?", "Pro", "storage?", "the Air", "price?"]),
    ("Catalog", "Product and price confirmation", ["is the Nova Slim €699?", "how much RAM does it have?", "Nova Core", "how much is it?", "thanks"]),

    # Memory and correction
    ("Memory", "Name and recall", ["my name is Jordan", "how are you?", "do you remember my name?", "i need a laptop", "what did i just say?", "thanks"]),
    ("Memory", "Name replacement", ["call me Mia", "what is my name?", "my name is Sam", "do you remember my name?", "bye"]),
    ("Memory", "Recall without prior details", ["what did i just say?", "what is my name?", "Hello!", "what was my last message?"]),
    ("Memory", "Budget correction", ["gaming laptop, budget 800", "actually, make that 1100", "what did i just say?", "how much is it?"]),
    ("Memory", "Currency and formal correction", ["gaming", "1,200 euros", "actually i can spend 800", "my budget is 1000", "price?"]),
    ("Memory", "Correcting intended use", ["gaming laptop, budget 1100", "no, i want it for studying", "how much is it?", "and storage?"]),
    ("Memory", "Competing uses", ["i need a laptop for university and gaming, budget 800", "gaming", "how much ram?", "thanks"]),
    ("Memory", "Negated preference", ["not gaming, just studying. budget 800", "how much does it cost?", "is it in stock?"]),
    ("Memory", "Abandoned specification", ["how much RAM?", "actually i need a laptop for programming, budget 800", "Nova Slim", "battery?"]),
    ("Memory", "Hardware quantities and prices aren't budgets", ["what RAM options do you have under 16 GB?", "is the Nova Slim €699?", "programming", "800"]),
    ("Memory", "Guard against unrelated correction", ["programming, budget 1000", "how much storage?", "actually 512", "what is the price?"]),

    # Informal wording, grammar and typos
    ("Language", "Non-native gaming customer", ["Me want gaming laptop", "1100", "How much this computer cost", "You helpful", "bye"]),
    ("Language", "Non-native battery preference", ["I search good battery", "Slim", "Me travel lot", "budget 750", "how heavy?"]),
    ("Language", "Messy grammar and budget", ["Laptop for school me budget 600", "Where delivery laptop how long", "You have laptop 16 RAM", "thx"]),
    ("Language", "Typos in key phrases", ["helo", "i need a computr", "gamng", "1200", "battary?", "thanks"]),
    ("Language", "Case, spacing and contractions", ["   HELLO!  ", "I'M looking for a laptop", "  STUDYING  ", "   600  ", "what’s the warranty?", "THANK YOU!"]),
    ("Language", "Short informal messages", ["hi 😊", "laptop pls", "coding", "800", "ram??", "👍", "bye"]),
    ("Language", "Pronoun reflection", ["i am worried about my laptop", "i am worried about my money", "i am worried about your store", "thanks"]),

    # Exceptional input and personality
    ("Exceptions", "Personal questions", ["how are you?", "what is your name?", "how old are you?", "do you work here?", "what games do you play?", "bye"]),
    ("Exceptions", "Suspicion and criticism", ["are you a bot?", "prove you are human", "you are useless", "you are helpful", "what is your name?"]),
    ("Exceptions", "Emoji-only input", ["🙂", "😁", "👎", "😡", "😢", "😂", "🤔", "❤", "👍", "🦄"]),
    ("Exceptions", "Repetition and recovery", ["Nova Core"] + ["how much RAM?"] * 7 + ["thanks", "delivery?"]),
    ("Exceptions", "Long text, blank and nonsense", ["", "asdfghjkl", "qwerty", "x" * 501, "hey", "i need a laptop"]),
    ("Exceptions", "Arithmetic and division by zero", ["what is 999 + 499?", "16*2", "1000-799", "7/3", "2/0", "3×4", "thanks"]),
    ("Exceptions", "Unsupported technical details", ["Nova Gaming", "what is the memory controller bus speed?", "what's its refresh rate?", "can it run cyberpunk at 100 fps?", "what gpu?"]),
    ("Exceptions", "Off-topic discussion", ["what is the meaning of life?", "do you follow football?", "what about politics?", "what do you sell?", "thanks"]),

    # Deliberate limitations
    ("Limitations", "Two-model comparison", ["compare Nova Air and Nova Pro", "which is better?", "what about the Pro?"]),
    ("Limitations", "Two questions in one message", ["Nova Slim", "how much is it and what's the warranty?", "and storage?", "thanks"]),
    ("Limitations", "Ordinal product reference", ["what laptops do you have?", "the second one", "what is its price?", "Nova Slim"]),
    ("Limitations", "Unsupported RAM requirement", ["i need a laptop with 64 GB RAM", "Nova Pro", "does it have 64 GB of RAM?", "could i upgrade it?"]),
    ("Limitations", "Cheaper and better alternatives", ["programming, budget 800", "anything better?", "something cheaper?", "how much is the Nova Slim?"]),
    ("Limitations", "Ambiguous number after recommendation", ["gaming laptop, budget 1100", "actually 900?", "make it 4", "what did i just say?", "how much is it?"]),
]


def run():
    assert len(SCENARIOS) == 50
    print("ALEX — 50 SCRIPTED DEVELOPMENT CONVERSATIONS")
    print("Customer messages are scripted. Every Alex reply is generated by the actual Python chatbot.")
    print("These are development simulations, not human blind-test results.")
    print("Each conversation begins with a fresh memory and uses seed 1000 + conversation number.")
    for number, (category, title, messages) in enumerate(SCENARIOS, 1):
        random.seed(1000 + number)
        memory = {"used_responses": {rules["opening"]},
                  "history": [{"speaker": "bot", "message": rules["opening"]}]}
        print(f"\n=== {number:02d}/50 | {category} | {title} ===")
        print(f"{rules['name']}: {rules['opening']}")
        for message in messages:
            print("Tester:", message if message else "[empty message]")
            response = reply(message, memory)
            print(f"{rules['name']}:", response if response else "[no response — nothing relayed]")
    print("\nEND OF DEVELOPMENT SIMULATIONS")


if __name__ == "__main__":
    run()
