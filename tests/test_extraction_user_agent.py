"""R5: WorkersAIExtractor names its own User-Agent on the gateway call.

The real gateway edge rejects urllib's default "Python-urllib/x.y" agent with
403 "error code: 1010" (seen in the wo-gh-1 S5 preflight), so the extractor
must send an explicit agent. Runs against the local stub; no external network.
"""

from ob_helpers import TempDirCase, env, need
from stub_gateway import StubGateway

TOKEN = "test-token-ua-do-not-store"
TEXT = "Lena Ortiz is a member of the Data Platform team."


class R5UserAgentTest(TempDirCase):
    def test_R5_gateway_call_sends_explicit_non_urllib_user_agent(self):
        with StubGateway() as stub, env(ONTOBRAIN_GATEWAY_BASE=stub.base, ANTHROPIC_BASE_URL=None,
                                        CF_AIG_TOKEN=TOKEN, ONTOBRAIN_EXTRACTOR_MODEL=None):
            result = need("extraction").WorkersAIExtractor(self.ontology())(TEXT)
        self.assertIsNone(result.extraction_error)
        self.assertEqual(len(stub.requests), 1)
        agent = stub.requests[0]["lower_headers"].get("user-agent", "")
        self.assertTrue(agent, "a User-Agent header is sent")
        self.assertNotIn("python-urllib", agent.lower())
        self.assertNotIn(TOKEN, agent)


if __name__ == "__main__":
    import unittest
    unittest.main()
