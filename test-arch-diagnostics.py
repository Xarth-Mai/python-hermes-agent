"""Arch install-owner diagnostics must not require a source checkout or PM store."""
import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


class ArchDiagnostics(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.env = patch.dict(os.environ, {'HOME': self.tmp.name, 'HERMES_HOME': self.tmp.name})
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_install_owner_comes_from_code_stamp(self):
        from hermes_cli.config import detect_install_method, recommended_update_command_for_method
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'install-stamp.json').write_text(json.dumps({
                'distribution': 'pacman', 'updateMechanism': 'external'}))
            with patch('hermes_cli.config.get_managed_system', return_value=None):
                self.assertEqual(detect_install_method(root), 'pacman')
            self.assertIn('pacman', recommended_update_command_for_method('pacman'))

    def test_doctor_checks_packaged_command_not_nonexistent_venv(self):
        from hermes_cli.doctor_platform import _check_command_installation
        with patch('hermes_cli.config.detect_install_method', return_value='pacman'):
            result = _check_command_installation(False)
        self.assertEqual(result.manual_issues, [])
        self.assertEqual(result.issues, [])

    def test_startup_does_not_activate_pm_store_for_pacman(self):
        from hermes_cli.venv_sync import check_runtime
        with patch('hermes_cli.steward.read_install_stamp', return_value={
                    'distribution': 'pacman', 'updateMechanism': 'external'}), \
             patch('pm.activate', side_effect=AssertionError('must not activate PM-owned tools')):
            self.assertIsNone(check_runtime(Path('/usr/lib/python3.14/site-packages')))

    def test_node_diagnostic_accepts_pacman_binary(self):
        from hermes_cli.doctor_tools import _check_node_and_browser
        output=io.StringIO()
        with patch('hermes_cli.config.detect_install_method', return_value='pacman'), \
             patch('hermes_cli.doctor_tools._pm_tool_path', return_value=None), \
             patch('hermes_cli.doctor_tools._check_chromium'), \
             patch('hermes_cli.doctor_tools._check_lightpanda'), contextlib.redirect_stdout(output):
            _check_node_and_browser(False)
        self.assertIn('Node.js', output.getvalue())
        self.assertNotIn('Node.js not found', output.getvalue())


if __name__ == '__main__':
    unittest.main()
