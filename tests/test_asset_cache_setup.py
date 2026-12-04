import contextlib
import io
import subprocess
import unittest
from unittest.mock import patch

from soso.assets import asset_cache_setup as setup


class CacheKeySetupTests(unittest.TestCase):
    def test_existing_key_is_preserved(self):
        with patch.object(setup.shutil, "which", return_value="/bin/gh"), \
             patch.object(setup, "existing_secret", return_value=True), \
             patch.object(setup.subprocess, "run") as run, contextlib.redirect_stdout(io.StringIO()) as out:
            setup.setup_cache_key("owner/repo", ask=lambda _: self.fail("Existing keys need no prompt"))
        run.assert_not_called()
        self.assertIn("already exists", out.getvalue())

    def test_key_goes_only_to_gh_stdin(self):
        key = "a1" * 32
        with patch.object(setup.shutil, "which", return_value="/bin/gh"), \
             patch.object(setup, "existing_secret", side_effect=[False, False, True]), \
             patch.object(setup.secrets, "token_hex", return_value=key), \
             patch.object(setup.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run, \
             contextlib.redirect_stdout(io.StringIO()) as out:
            setup.setup_cache_key("owner/repo", ask=lambda _: "y")
        self.assertNotIn(key, out.getvalue())
        self.assertNotIn(key, run.call_args.args[0])
        self.assertEqual(run.call_args.kwargs["input"], key)
        self.assertIn("github.com/owner/repo", run.call_args.args[0])

    def test_no_gh_can_generate_key_for_browser_only_in_private_terminal(self):
        key = "a1" * 32
        with patch.object(setup.shutil, "which", return_value=None), \
             patch.object(setup.secrets, "token_hex", return_value=key) as generate, \
             patch.object(setup.sys.stdin, "isatty", return_value=True), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            with self.assertRaisesRegex(ValueError, "private interactive terminal"):
                setup.setup_cache_key("owner/repo", ask=lambda _: "generate")
            generate.assert_not_called()
            with patch.object(out, "isatty", return_value=True):
                setup.setup_cache_key("owner/repo", ask=lambda _: "")
                generate.assert_not_called()
                setup.setup_cache_key("owner/repo", ask=lambda _: "generate")
        self.assertIn("https://github.com/owner/repo/settings/secrets/actions", out.getvalue())
        self.assertEqual(out.getvalue().splitlines().count(key), 1)
