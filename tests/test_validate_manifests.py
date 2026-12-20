import unittest
from unittest.mock import patch
from scripts import validate_manifests as manifests
from scripts.validate_manifests import validate_all


class ValidateManifestsTest(unittest.TestCase):
    def test_manifests_are_consistent_and_zero_auth(self) -> None:
        self.assertEqual(validate_all(), [])

    def test_rejects_extra_servers_or_credentials(self) -> None:
        original = manifests._load_json
        for manifest in ("mcp.codex.json", ".mcp.json", "mcp_config.json", "gemini-extension.json"):
            def tamper(path):
                data = original(path)
                if path == manifest:
                    data["mcpServers"]["roboad"]["headers"] = {"Authorization": "example"}
                return data

            with self.subTest(manifest=manifest), patch.object(manifests, "_load_json", tamper):
                self.assertTrue(any(manifest in error for error in validate_all()))

    def test_tag_matching(self) -> None:
        self.assertEqual(validate_all(expected_tag="v0.1.0"), [])
        self.assertTrue(validate_all(expected_tag="v9.9.9"))


if __name__ == "__main__":
    unittest.main()
