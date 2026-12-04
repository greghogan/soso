import io
import unittest
from unittest.mock import patch

from soso.progress import Progress


class Terminal(io.StringIO):
    def isatty(self):
        return True


class ProgressTests(unittest.TestCase):
    def test_terminal_bar_and_plain_logs_show_completed_counts(self):
        for stream in (Terminal(), io.StringIO()):
            with self.subTest(terminal=stream.isatty()):
                with Progress('Checking originals', 2, stream=stream) as progress:
                    self.assertEqual(list(progress.track(range(2))), [0, 1])
                output = stream.getvalue()
                self.assertIn('0/2', output)
                self.assertIn('2/2', output)
                self.assertEqual('\r' in output, stream.isatty())
                self.assertTrue(output.endswith('\n'))

    def test_heartbeat_reports_a_stall_with_no_completed_items(self):
        stream = io.StringIO()
        progress = Progress('Listing S3 backup objects', stream=stream)
        progress.started = progress.last = 0
        with (patch.object(progress.stop, 'wait', side_effect=[False, True]),
              patch('soso.progress.time.monotonic', return_value=11)):
            progress.heartbeat()
        self.assertEqual(stream.getvalue(), 'Listing S3 backup objects | 11.0s\n')
