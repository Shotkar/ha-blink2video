"""Exercise the read-only HTTP contract without Home Assistant or real cameras."""
import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, AsyncMock

root = Path(__file__).parents[1] / "custom_components/blink2video"
package = types.ModuleType("blink2video_test")
package.__path__ = [str(root)]
sys.modules[package.__name__] = package
spec = importlib.util.spec_from_file_location("blink2video_test.api", root / "api.py")
api = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = api
spec.loader.exec_module(api)


class ApiTests(unittest.IsolatedAsyncioTestCase):
    def session(self, status=200, payload=None):
        response = MagicMock(status=status)
        response.json = AsyncMock(return_value=payload)
        session = MagicMock()
        session.get.return_value.__aenter__ = AsyncMock(return_value=response)
        session.get.return_value.__aexit__ = AsyncMock(return_value=False)
        return session

    async def test_only_status_endpoint(self):
        session = self.session(payload={"systems":[]})
        self.assertEqual(await api.fetch_status(session,"http://example.test","secret"), {})
        args, kwargs = session.get.call_args
        self.assertEqual(args, ("http://example.test/webhook/status",))
        self.assertEqual(kwargs["params"], {"token":"secret"})
        self.assertFalse(kwargs["allow_redirects"])
        self.assertEqual(session.get.call_count, 1)

    async def test_auth_rejected(self):
        for status in (401,403):
            with self.assertRaises(api.AuthError):
                await api.fetch_status(self.session(status),"http://example.test","secret")

    async def test_redirect_and_server_error(self):
        for status in (302,404,500):
            with self.assertRaises(api.StatusError):
                await api.fetch_status(self.session(status),"http://example.test","secret")

    async def test_invalid_payload(self):
        with self.assertRaises(api.StatusError):
            await api.fetch_status(self.session(payload={"systems":None}),"http://example.test","secret")

    def test_url_validation(self):
        self.assertEqual(api.normalize_url(" http://example.test:8765/ "), "http://example.test:8765")
        for url in ("ftp://example.test", "http://user:password@example.test", "http://example.test/?token=x", "http://example.test/path"):
            with self.assertRaises(ValueError):
                api.normalize_url(url)
