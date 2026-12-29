import csv
import io
import os
import tempfile
import unittest
import wave
from unittest.mock import patch
from types import SimpleNamespace
from fastapi.testclient import TestClient
from backend.app import app
from backend.services.speech_service import decode, LIMIT
from backend.utils.transcript_normalizer import normalize_transcript
from fastapi import HTTPException


class VaniTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, VANI_DB=tmp.name + "/test.sqlite3")
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def chat(self, text, session="a"):
        response = self.client.post("/assistant", json={"text": text},
                                    headers={"X-Session-ID": session*32})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()["response"]

    def test_normalization(self):
        for example in ["O R D one two three four five", "ORD एक दो तीन चार पांच", "ORD१२३४५"]:
            self.assertEqual(normalize_transcript(example), "ORD12345")
        text = "Can you see why my order is late?"
        self.assertEqual(normalize_transcript(text), text)

    def test_confirmation_and_isolation(self):
        self.assertIn("yes or no", self.chat("cancel order ORD12345"))
        self.assertIn("nothing", self.chat("yes", "b"))
        self.assertIn("cancelled", self.chat("yes"))
        self.assertIn("processing", self.chat("track ORD12345", "b"))
        self.assertIn("cancelled", self.chat("track ORD12345"))
        self.assertEqual(self.client.delete("/session", headers={"X-Session-ID":"a"*32}).status_code, 204)
        self.assertIn("processing", self.chat("track ORD12345"))

    def test_negation(self):
        for text in ["do not cancel my order", "don't cancel", "cancel mat karo", "ऑर्डर रद्द मत करो"]:
            self.chat("cancel ORD12345")
            self.chat(text)
            self.assertIn("nothing", self.chat("yes"))
            self.assertIn("processing", self.chat("track ORD12345"))

    def test_switch(self):
        self.chat("track my order")
        self.chat("cancel my order")
        self.assertIn("yes or no", self.chat("ORD12345"))
        self.assertIn("processing", self.chat("track ORD12345"))
        self.assertIn("nothing", self.chat("yes"))

    def test_multilingual(self):
        self.assertIn("डेमो", self.chat("मेरा ऑर्डर कहाँ है"))
        self.assertIn("तैयार", self.chat("ORD12345"))
        self.assertIn("रिफंड", self.chat("मुझे रिफंड चाहिए"))
        self.assertIn("डेमो", self.chat("mera order kaha hai"))

    def test_validation(self):
        for text in ["bot", "   ", "x"*1001]:
            self.assertEqual(self.client.post("/assistant", json={"text":text}).status_code, 422)
        self.assertEqual(self.client.post("/assistant", json={"text":"hi"}, headers={"X-Session-ID":"bad"}).status_code,400)

    def test_metrics(self):
        self.assertEqual(self.client.get("/ready").status_code, 200)
        self.assertEqual(self.client.get("/metrics").json()["intents"], 7)

    def test_entities(self):
        with open("datasets/evaluation/entity_test_cases.csv", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                entities = self.client.post("/extract", json={"text":row["text"]}).json()["entities"]
                self.assertEqual(entities[row["expected_entity"]], row["expected_value"])

    def test_invalid_audio(self):
        for raw, code in [(b"",422), (b"bad",422), (bytes(LIMIT+1),413)]:
            with self.assertRaises(HTTPException) as err:
                decode(raw)
            self.assertEqual(err.exception.status_code,code)

    @patch("backend.services.speech_service.model")
    def test_voice(self, model):
        audio = io.BytesIO()
        with wave.open(audio, "wb") as f:
            f.setparams((1,2,16000,0,"NONE","NONE"))
            f.writeframes(bytes(32000))
        model.return_value.transcribe.return_value = ([SimpleNamespace(text="track O R D one two three four five")], None)
        r = self.client.post("/assistant/audio",files={"file":("test.wav", audio.getvalue())})
        self.assertEqual(r.status_code,200,r.text)
        self.assertIn("processing", r.json()["response"])
        model.return_value.transcribe.return_value = ([SimpleNamespace(text="मेरा ऑर्डर कहाँ है")], None)
        hi = self.client.post("/speech-to-text?language=hi",files={"file":("test.wav", audio.getvalue())})
        self.assertEqual(hi.status_code,200)
        self.assertEqual(model.return_value.transcribe.call_args.kwargs["language"],"hi")
        bad = self.client.post("/speech-to-text?language=bad",files={"file":("test.wav", audio.getvalue())})
        self.assertEqual(bad.status_code,422)

    def test_request_limits(self):
        from backend.middleware.limits import RequestLimits
        guard = RequestLimits(None)
        for _ in range(10):
            self.assertTrue(guard.allowed("alice", True, 0))
        self.assertFalse(guard.allowed("alice", True, 1))
        self.assertTrue(guard.allowed("bob", True, 1))
        self.assertTrue(guard.allowed("alice", True, 61))
        self.assertEqual(self.client.post("/assistant", content=bytes(17000)).status_code, 413)

    def test_expiry(self):
        with patch("backend.services.assistant_service.time.time", return_value=1000):
            self.chat("cancel ORD12345")
        self.assertIn("nothing", self.chat("yes"))

    def test_audio_formats(self):
        import subprocess
        for fmt in ["ogg", "webm", "wav", "mp3"]:
            sample = subprocess.check_output(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                                              "sine=frequency=440:duration=1", "-f", fmt, "pipe:1"])
            self.assertTrue(30000 <= len(decode(sample)) <= 35000)

    def test_knowledge(self):
        for text,source in [("purane order dikhao","order_history"),("पासवर्ड भूल गया","reset_password"),
                            ("download invoice","invoice_request"),("zzzzzzzzzzz","")]:
            result = self.client.post("/knowledge",json={"text":text}).json()
            self.assertEqual(result["source"],source)
            self.assertNotIn("text",result)

    def test_reject_unsupported_transcripts(self):
        from backend.services.speech_service import validate_transcript
        for value in ("迷导导导開開", "มีกาออกเจอร์เธอค่ะ","hello"):
            with self.assertRaises(HTTPException) as err:
                validate_transcript(value,"hi")
            self.assertEqual(err.exception.status_code,422)
        self.assertEqual(validate_transcript("मेरा order कहाँ है","hi"),"मेरा order कहाँ है")

    def test_multiple_order_ids(self):
        self.assertIn("ORD1345", self.chat("track my order ORD1345."))
        self.assertIn("yes or no",self.chat("cancel ORD1345"))
        self.assertIn("ORD1345 cancelled",self.chat("Yeah."))
        self.assertIn("processing",self.chat("track AB-678-01"))
        self.assertIn("cancelled",self.chat("ORD1345"))
        self.assertIn("processing",self.chat("ORD1345","b"))
        self.assertIn("single",self.chat("track ORD1345 and 4321"))
        self.assertIn("4321",self.chat("4321"))

    def test_cancel_it_and_correct_digits(self):
        self.chat("Track by order.")
        self.assertIn("20123", self.chat("20123."))
        self.assertIn("Cancel order 20123?", self.chat("cancel it."))
        self.assertIn("Cancel order 123?", self.chat("1, 2, 3."))
        self.assertIn("Cancel order 0123?", self.chat("0123."))
        self.assertIn("0123 cancelled",self.chat("Yes."))
        for code in ("20123","123"):
            self.assertIn("processing", self.chat("track "+code))

    def test_context_is_scoped(self):
        self.chat("track 20123")
        self.assertNotIn("20123", self.chat("cancel it","b"))
        self.assertIn("20123",self.chat("please cancel it"))
        self.chat("no")
        self.chat("track 09876")
        self.chat("refund policy")
        self.assertNotIn("09876", self.chat("cancel it"))
        self.assertIn("0123", self.chat("zero one two three"))
        self.chat("no")
        self.chat("track 20123")
        self.assertIn("single", self.chat("cancel 123 and 456"))
        self.assertIn("nothing", self.chat("yes"))
