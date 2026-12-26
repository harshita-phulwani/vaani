import json
import string
import threading
import unittest
import urllib.error
import urllib.request

from vaani import Agent, Store
from vaani.lexicon import NAMES, REPLIES
from vaani.server import make_server
from vaani.text import LANGUAGES, contains, detect, numbers, words


class Text(unittest.TestCase):
    def test_language_of_mixed_sentences(self):
        for said, code in [("water problem in ward 4", "en"), ("mera paani nahi aa raha hai", "hi-Latn"), ("मेरे area में water नहीं है", "hi"),
                           ("தண்ணீர் வரவில்லை", "ta"), ("জল আসছে না", "bn")]:
            self.assertEqual(detect(said), code, said)

    def test_short_answers_keep_the_language(self):
        self.assertEqual(detect("12", "ta"), "ta")
        self.assertEqual(detect("ok", "hi"), "hi")

    def test_numbers(self):
        for said, value in [("2 lakh", 200000), ("do lakh rupaye", 200000), ("२ लाख", 200000), ("1,50,000", 150000), ("ward १२", 12), ("ওয়ার্ড ৪৫", 45), ("௧௨", 12)]:
            self.assertEqual(numbers(said), [value], said)
        self.assertEqual(numbers("do it now"), [])

    def test_vowel_signs_stay_in_words(self):
        self.assertEqual(words("पानी नहीं।"), ["पानी", "नहीं"])

    def test_fuzzy_is_strict_on_short_words(self):
        self.assertTrue(contains(["electrcity"], "electricity"))
        self.assertFalse(contains(["now"], "no"))


class Dialogue(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        self.addCleanup(self.store.close)
        self.agent = Agent(self.store)

    def say(self, *turns, **kw):
        for t in turns:
            reply = self.agent.turn(t, **kw)
        return reply

    def test_everything_in_one_sentence(self):
        reply = self.say("ward 12 mein paani nahi aa raha")
        self.assertEqual((reply.key, reply.language), ("confirm", "hi-Latn"))
        self.assertEqual(self.say("haan").key, "registered")
        self.assertEqual(self.store.get(4001), ("water", 12, "open"))

    def test_switching_language_keeps_the_task(self):
        self.say("I want to complain about electricity")
        reply = self.say("वार्ड नंबर १५ है")
        self.assertEqual((reply.key, reply.language, self.agent.slots), ("confirm", "hi", {"category": "power", "area": 15}))

    def test_yes_to_a_question_that_was_cut_off_is_not_consent(self):
        self.say("water problem in ward 9")
        self.assertEqual(self.say("yes", heard=0.3).key, "confirm")
        self.assertIsNone(self.store.get(4001))
        self.assertEqual(self.say("yes").key, "registered")

    def test_correction_while_confirming(self):
        self.say("water problem in ward 9")
        self.assertEqual(self.say("no, ward 14").key, "confirm")
        self.say("yes")
        self.assertEqual(self.store.get(4001)[1], 14)

    def test_emergency_beats_everything(self):
        reply = self.say("water problem in ward 9", "there is a fire")
        self.assertIn("112", reply.text)
        self.assertEqual(reply.handoff["known"], {"category": "water", "area": 9})

    def test_three_misunderstandings_reach_a_person(self):
        self.assertIsNone(self.say("blah", "blah").handoff)
        self.assertIsNotNone(self.say("blah").handoff)

    def test_status_and_scheme(self):
        ticket = self.store.add("road", 3)
        self.assertEqual(self.say(f"status of ticket {ticket}").key, "status")
        self.assertEqual(self.say("status", "9999").key, "no_ticket")
        self.assertEqual(self.say("cancel", "pension scheme", "65", "2 lakh").key, "eligible")
        self.assertEqual(self.say("pension scheme", "45", "50000").key, "not_eligible")

    def test_every_reply_exists_in_every_language_with_the_same_blanks(self):
        blanks = lambda s: {f for _, f, _, _ in string.Formatter().parse(s) if f}
        for key, texts in {**REPLIES, **NAMES}.items():
            self.assertEqual(set(texts), set(LANGUAGES), key)
            self.assertEqual(len({frozenset(blanks(t)) for t in texts.values()}), 1, key)


class Http(unittest.TestCase):
    def test_call_over_http(self):
        store = Store()
        server = make_server(store, 0)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(store.close)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base = f"http://127.0.0.1:{server.server_port}"

        def post(path, body):
            request = urllib.request.Request(base + path, body if isinstance(body, bytes) else json.dumps(body).encode(), {"Content-Type": "application/json"})
            with urllib.request.urlopen(request, timeout=5) as r:
                return json.load(r)
        call = post("/api/start", {})["call"]
        self.assertIn("4001", post("/api/turn", {"call": call, "text": "water, ward 5"})["text"] + post("/api/turn", {"call": call, "text": "yes"})["text"])
        for path, body, code in (("/api/turn", {"call": "nope", "text": "x"}, 404), ("/api/turn", b"[1]", 400), ("/api/turn", b"{", 400), ("/api/start", b"x" * 9000, 413)):
            with self.assertRaises(urllib.error.HTTPError) as caught:
                post(path, body)
            self.assertEqual(caught.exception.code, code)
            caught.exception.close()
        with urllib.request.urlopen(base, timeout=5) as r:
            self.assertIn("Vaani", r.read().decode())


if __name__ == "__main__":
    unittest.main()
