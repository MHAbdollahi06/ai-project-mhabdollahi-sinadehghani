import unittest
from bot import normalize, reflect, reply

class BotTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(normalize("  I’m TIRED!!!  "), "i am tired")

    def test_word_boundaries(self):
        memory = {}
        reply("this", memory)
        self.assertEqual(memory["last_rule"], "fallback")

    def test_priority(self):
        for text, expected in [("Thanks, I need a laptop", "shopping"),
                               ("I don't want a laptop", "negation"),
                               ("I am worried about my laptop", "worry")]:
            memory = {}
            reply(text, memory)
            self.assertEqual(memory["last_rule"], expected)

    def test_reflection(self):
        self.assertEqual(reflect("i am worried about my laptop"),
                         "you are worried about your laptop")
        self.assertIn("your laptop", reply("I am worried about my laptop", {}))

    def test_typo_tolerance(self):
        for text, expected in [("I want a computr", "shopping"),
                               ("I need a latpop", "shopping"),
                               ("thnks", "thanks"), ("helo", "greeting")]:
            memory = {}
            reply(text, memory)
            self.assertEqual(memory["last_rule"], expected)

    def test_no_repetition_in_available_pool(self):
        memory = {}
        results = [reply("hi", memory) for _ in range(5)]
        self.assertEqual(len(set(results)), len(results))
        self.assertEqual(reply("hi", memory), "")
        self.assertEqual(reply("hi", memory), "")
        self.assertTrue(reply("thanks", memory))
        self.assertEqual(memory["repeat_count"], 1)

    def test_independent_sessions(self):
        memory_a, memory_b = {}, {}
        reply("hi", memory_a)
        reply("thanks", memory_b)
        self.assertFalse(memory_a["used_responses"] & memory_b["used_responses"])

    def test_exact_recall(self):
        memory = {}
        original = "I'm Looking for a LAPTOP!!!"
        reply(original, memory)
        self.assertIn(original, reply("what did I just say?", memory))

    def test_no_previous_message(self):
        self.assertIn("just started", reply("what did i just say?", {}))

    def test_name_memory(self):
        memory = {}
        reply("My name is Jordan", memory)
        self.assertEqual(memory["facts"]["name"], "jordan")
        self.assertIn("jordan", reply("what is my name?", memory))
        self.assertEqual(reply("what is my name?", {}), "dont think you told me")

    def test_expected_budget(self):
        memory = {}
        reply("I want a laptop", memory)
        self.assertEqual(memory["awaiting"], "usage")
        reply("programming", memory)
        self.assertEqual(memory["awaiting"], "budget")
        reply("around 800", memory)
        self.assertEqual(memory["facts"], {"usage": "programming", "budget": 800, "product": "core"})
        self.assertIsNone(memory["awaiting"])

    def test_standalone_number_is_not_budget(self):
        memory = {}
        reply("800", memory)
        self.assertNotIn("budget", memory["facts"])

    def test_budget_then_usage(self):
        memory = {}
        reply("my budget is €1,200", memory)
        self.assertEqual(memory["facts"]["budget"], 1200)
        self.assertEqual(memory["awaiting"], "usage")
        reply("gaming", memory)
        self.assertEqual(memory["facts"]["usage"], "gaming")
        self.assertIsNone(memory["awaiting"])

    def test_both_facts_and_correction(self):
        memory = {}
        reply("gaming laptop, my budget is 1000", memory)
        self.assertEqual(memory["facts"], {"usage": "gaming", "budget": 1000, "product": "gaming"})
        reply("my budget is 850", memory)
        self.assertEqual(memory["facts"]["budget"], 850)

    def test_bounded_history_and_repeat_count(self):
        memory = {}
        for _ in range(25):
            reply("hi", memory)
        self.assertEqual(len(memory["history"]), 20)
        self.assertEqual(memory["repeat_count"], 25)
        self.assertEqual(memory["turn"], 25)
        reply("thanks", memory)
        self.assertEqual(memory["repeat_count"], 1)

    def test_purchase_recommendations(self):
        for text, expected in [("studying, budget 800", "air"),
                               ("programming, budget 800", "core"),
                               ("travel, budget 750", "slim"),
                               ("gaming, budget 1100", "gaming"),
                               ("video editing, budget 1400", "pro")]:
            memory = {}
            response = reply(text, memory)
            self.assertEqual(memory["facts"]["product"], expected)
            self.assertIn("Nova " + expected.title(), response)

    def test_over_budget(self):
        response = reply("gaming, budget 600", {})
        self.assertIn("Nova Gaming", response)
        self.assertIn("999", response)
        self.assertTrue(any(word in response for word in ("over", "nothing", "bigger budget")))

    def test_direct_product_specification(self):
        memory = {}
        self.assertIn("32 GB", reply("how much RAM does Nova Pro have?", memory))
        self.assertEqual(memory["facts"]["product"], "pro")
        self.assertIn("1299", reply("how much does it cost?", memory))

    def test_direct_product_selection_and_followup(self):
        memory = {}
        reply("Nova Slim", memory)
        self.assertEqual(memory["facts"]["product"], "slim")
        self.assertIn("512 GB", reply("what about storage?", memory))

    def test_pending_specification(self):
        memory = {}
        reply("how much ram?", memory)
        self.assertEqual(memory["awaiting"], "product")
        response = reply("Nova Air", memory)
        self.assertIn("8 GB", response)
        self.assertEqual(memory["last_rule"], "spec_ram")
        self.assertIsNone(memory["awaiting"])

    def test_catalog(self):
        response = reply("show me the catalog", {})
        for model in ["Air", "Slim", "Core", "Gaming", "Pro"]:
            self.assertIn("Nova " + model, response)

    def test_gaming_product_not_usage(self):
        memory = {}
        reply("Nova Gaming", memory)
        self.assertEqual(memory["facts"]["product"], "gaming")
        self.assertNotIn("usage", memory["facts"])

    def test_budget_update_before_comma(self):
        memory = {}
        reply("programming, budget 800", memory)
        response = reply("my budget is 600, gaming", memory)
        self.assertEqual(memory["facts"]["budget"], 600)
        self.assertIn("999", response)
        self.assertTrue(any(word in response for word in ("over", "nothing", "bigger budget")))
        self.assertEqual(memory["facts"]["product"], "gaming")

    def test_exceptional_inputs(self):
        for text, expected in [("", "?"), ("   ", "?"), ("???", "?"),
                               ("asdfghjkl", "?"), ("x" * 501, "TL;DR")]:
            self.assertEqual(reply(text, {}), expected)

    def test_emoji_only_and_emoji_with_text(self):
        for emoji in ["👍", "👎", "😊", "😁", "😡", "😢", "😂", "❤️", "🤔"]:
            memory = {}
            self.assertTrue(reply(emoji * 2, memory))
            self.assertEqual(memory["last_rule"], "emoji")
        memory = {}
        reply("hi 😊", memory)
        self.assertEqual(memory["last_rule"], "greeting")
        self.assertIn("hi 😊", reply("what did I just say?", memory))

    def test_arithmetic(self):
        for expression, solution in [("2+2", "4"), ("39-12", "27"),
                                      ("7×8", "56"), ("9 / 3", "3")]:
            self.assertIn(solution, reply(expression, {}))
        self.assertEqual(reply("2/0", {}), "cant divide by zero")

    def test_shop_policies(self):
        for text, target in [("what about warranty?", "12-month"),
                             ("can i get linux?", "Linux"),
                             ("delivery?", "3-5 working days"),
                             ("returns?", "14 days"),
                             ("discount?", "fixed prices"),
                             ("in stock?", "in stock")]:
            self.assertIn(target, reply(text, {}))

    def test_persona_and_bot_accusation(self):
        memory = {}
        reply("are you a bot?", memory)
        self.assertEqual(memory["last_rule"], "bot_accusation")
        self.assertIn("23", reply("how old are you?", {}))

    def test_distinct_emoji_not_same_repeat(self):
        memory = {}
        reply("👍", memory)
        reply("👎", memory)
        self.assertEqual(memory["repeat_count"], 1)

    def test_exhausted_fallback_only_once(self):
        memory = {}
        results = [reply(f"unmatched phrase {i}", memory) for i in range(14)]
        nonempty = [r for r in results if r]
        self.assertEqual(len(set(nonempty)), len(nonempty))
        self.assertIn("", results)

    def test_personal_question_does_not_store_usage(self):
        memory = {}
        reply("what games do you play?", memory)
        self.assertNotIn("usage", memory["facts"])

    def test_fuzzy_before_generic_question(self):
        memory = {}
        reply("what is this computr?", memory)
        self.assertEqual(memory["last_rule"], "shopping")

    def test_unsupported_technical_and_unknown_emoji(self):
        memory = {}
        reply("Nova Gaming", memory)
        response = reply("what is the bus speed of the memory controller?", memory)
        self.assertEqual(memory["last_rule"], "unsupported_technical")
        self.assertNotIn("16 GB", response)
        self.assertEqual(reply("🦄", {}), "?")

    def test_conflicting_uses(self):
        memory = {}
        reply("i need a laptop for university and gaming, budget 800", memory)
        self.assertEqual(memory["awaiting"], "usage")
        self.assertEqual(memory["facts"], {"budget": 800})
        reply("gaming", memory)
        self.assertEqual(memory["facts"]["product"], "gaming")

    def test_equivalent_uses(self):
        memory = {}
        reply("programming and coding, budget 800", memory)
        self.assertEqual(memory["facts"]["product"], "core")

    def test_negated_uses(self):
        for text in ["not gaming, just studying", "studying, not for gaming",
                     "i don't play games, just studying", "no gaming, studying"]:
            memory = {}
            reply(text + ". budget 800", memory)
            self.assertEqual(memory["facts"]["usage"], "studying")
            self.assertEqual(memory["facts"]["product"], "air")

    def test_negated_previous_use(self):
        memory = {}
        reply("gaming", memory)
        reply("actually not gaming", memory)
        self.assertNotIn("usage", memory["facts"])
        self.assertEqual(memory["awaiting"], "usage")

    def test_hardware_is_not_money(self):
        for text in ["what RAM options do you have under 16 GB?", "up to 512GB SSD",
                     "screen under 144 Hz", "under 32 GiB"]:
            memory = {}
            reply(text, memory)
            self.assertNotIn("budget", memory["facts"])

    def test_quoted_price_preserves_budget(self):
        for text in ["is the Nova Slim €699?", "is Nova Slim 699 euros?"]:
            memory = {}
            reply("programming, budget 800", memory)
            self.assertIn("€699", reply(text, memory))
            self.assertEqual(memory["facts"]["budget"], 800)

    def test_spending_limits(self):
        for text in ["under 1000", "up to €1,000", "€1000", "1000 euros",
                     "gaming laptop for €1000", "i need a laptop for 1000 euros"]:
            memory = {}
            reply(text, memory)
            self.assertEqual(memory["facts"]["budget"], 1000)

    def test_abandoned_spec(self):
        memory = {}
        reply("how much ram?", memory)
        reply("actually i need a laptop for programming, budget 800", memory)
        self.assertNotIn("pending_spec", memory)
        reply("Nova Slim", memory)
        self.assertEqual(memory["last_rule"], "product_full")

    def test_contextual_budget_corrections(self):
        for text, amount in [("actually, make that 900", 900), ("actually 800", 800),
                             ("make it €1,100", 1100), ("actually, 900 euros", 900)]:
            memory = {}
            reply("gaming laptop, budget 1200", memory)
            reply(text, memory)
            self.assertEqual(memory["facts"]["budget"], amount)
            self.assertEqual(memory["last_rule"], "budget_explicit")

    def test_correction_when_awaiting_budget(self):
        memory = {}
        reply("programming", memory)
        self.assertEqual(memory["awaiting"], "budget")
        self.assertIn("Nova Core", reply("actually, make that 800", memory))
        self.assertEqual(memory["facts"]["budget"], 800)

    def test_correction_requires_budget_context(self):
        memory = {}
        reply("actually 900", memory)
        self.assertNotIn("budget", memory["facts"])
        reply("programming, budget 1000", memory)
        reply("actually 16 GB", memory)
        self.assertEqual(memory["facts"]["budget"], 1000)
        reply("how much storage?", memory)
        reply("actually 512", memory)
        self.assertEqual(memory["facts"]["budget"], 1000)

    def test_split_laptop_spelling(self):
        for text in ["i want a good lap top", "i need a LAP   TOP!", "lap tops"]:
            memory = {}
            reply(text, memory)
            self.assertEqual(memory["awaiting"], "usage")
            self.assertEqual(memory["last_rule"], "shopping")
            self.assertEqual(memory["history"][-2]["message"], text)
        memory = {}
        reply("what lap tops do you have?", memory)
        self.assertEqual(memory["last_rule"], "list_catalog")
        self.assertEqual(normalize("overlap top"), "overlap top")

    def test_vague_budget_phrases(self):
        for text in ["low", "little", "cheap", "low budget", "not much",
                     "as cheap as possible", "something affordable", "a tight budget"]:
            memory = {}
            reply("gaming laptop", memory)
            reply(text, memory)
            self.assertEqual(memory["last_rule"], "budget_vague")
            self.assertEqual(memory["awaiting"], "budget")
            self.assertNotIn("budget", memory["facts"])
            self.assertIn("Nova Gaming", reply("1100", memory))
            self.assertEqual(memory["facts"]["budget"], 1100)

    def test_vague_budget_context_guard(self):
        for text in ["low", "little", "cheap", "something affordable"]:
            memory = {}
            reply(text, memory)
            self.assertNotEqual(memory["last_rule"], "budget_vague")
            self.assertNotIn("budget", memory["facts"])
        memory = {}
        reply("gaming laptop", memory)
        reply("low battery", memory)
        self.assertEqual(memory["last_rule"], "spec_battery")

    def test_manual_vague_budget_sequence(self):
        memory = {}
        reply("gaming laptop", memory)
        first = reply("low", memory)
        reply("laptop", memory)
        second = reply("little", memory)
        self.assertNotEqual(first, second)
        self.assertEqual(memory["last_rule"], "budget_vague")
        self.assertNotIn("budget", memory["facts"])
        reply("no", memory)
        self.assertEqual(memory["last_rule"], "fallback")
        self.assertEqual(memory["awaiting"], "budget")

    def test_dollar_amounts_require_euros(self):
        for text in ["10000 dollors", "10000 dollars", "10,000 USD", "$10000",
                     "USD 10000", "10000 $", "10000 dollers", "10000 dolars",
                     "10,000.50 dollars", "10000 US dollars"]:
            memory = {}
            reply("gaming laptop", memory)
            self.assertIn("euros", reply(text, memory))
            self.assertEqual(memory["last_rule"], "budget_dollars")
            self.assertEqual(memory["awaiting"], "budget")
            self.assertNotIn("budget", memory["facts"])
            reply("1000", memory)
            self.assertEqual(memory["facts"]["budget"], 1000)

    def test_dollar_markers_do_not_overwrite_euro_budget(self):
        for text in ["budget 10000 dollars", "my budget is $10,000",
                     "budget 10000 USD", "under 10000 dollors", "budget 10000 $",
                     "budget 10000 US dollars", "budget 1,000 dollars"]:
            memory = {}
            reply("gaming laptop, budget 800", memory)
            self.assertIn("euros", reply(text, memory))
            self.assertEqual(memory["facts"]["budget"], 800)
            self.assertEqual(memory["awaiting"], "budget")
            reply("1100", memory)
            self.assertEqual(memory["facts"]["budget"], 1100)

    def test_immediate_bare_budget_correction(self):
        for initial in ["1000", "budget 1000", "€1000", "1000 euros"]:
            memory = {}
            reply("gaming laptop", memory)
            reply(initial, memory)
            reply("10,000", memory)
            self.assertEqual(memory["facts"]["budget"], 10000)
            self.assertEqual(memory["last_rule"], "budget_explicit")
            self.assertIn("Nova Pro", reply("rendering", memory))
            self.assertEqual(memory["facts"]["product"], "pro")

    def test_bare_budget_correction_requires_immediate_budget_rule(self):
        memory = {}
        reply("10000", memory)
        self.assertNotIn("budget", memory["facts"])
        for intervening in ["how much ram?", "thanks", "Nova Slim", "programming"]:
            memory = {}
            reply("gaming laptop, budget 1000", memory)
            reply(intervening, memory)
            reply("10000", memory)
            self.assertEqual(memory["facts"]["budget"], 1000)

    def test_bare_budget_correction_excludes_units_and_arithmetic(self):
        for text in ["16 GB", "144 hz", "3+4", "10000 grams"]:
            memory = {}
            reply("gaming laptop, budget 1000", memory)
            reply(text, memory)
            self.assertEqual(memory["facts"]["budget"], 1000)

if __name__ == "__main__":
    unittest.main()
