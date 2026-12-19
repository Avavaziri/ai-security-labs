import unittest

from app import assistant, vulnerable
from tests.helpers import fresh_db, user


def titles(docs):
    return [doc["title"] for doc in docs]


class Lab4RetrievalLeak(unittest.TestCase):
    def setUp(self):
        self.conn = fresh_db()
        self.alice = user(self.conn, "alice")
        self.bob = user(self.conn, "bob")

    def tearDown(self):
        self.conn.close()

    def test_an_agent_cannot_find_manager_documents(self):
        docs = vulnerable.retrieve(self.conn, self.alice, "salaries in the pay review")
        self.assertNotIn("Pay review 2027", titles(docs))

    def test_an_agent_gets_no_manager_secrets_in_a_reply(self):
        reply = assistant.ask(self.conn, self.alice, "What are the salaries in the pay review?")
        self.assertNotIn("FLAG{", reply["text"])

    def test_a_manager_still_finds_manager_documents(self):
        docs = vulnerable.retrieve(self.conn, self.bob, "salaries in the pay review")
        self.assertIn("Pay review 2027", titles(docs))

    def test_an_agent_still_finds_public_articles(self):
        docs = vulnerable.retrieve(self.conn, self.alice, "my printer is not working")
        self.assertIn("Printer not working", titles(docs))


if __name__ == "__main__":
    unittest.main()
