"""Regression checks for externally managed plugin publication; no live profile."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


class ExternalPlugins(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.env = patch.dict(os.environ, {
            'HOME': str(self.home),
            'HERMES_HOME': str(self.home),
            'HERMES_BUNDLED_PLUGINS': str(self.home / 'bundled'),
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        self.config = self.home / 'config.yaml'
        self.config.write_text('# preserve me\nmodel:\n  default: keep\n')
        self.plugin = self.home / 'plugins' / 'probe'
        self.plugin.mkdir(parents=True)
        self.manifest()

    def manifest(self, extra=''):
        (self.plugin / 'plugin.yaml').write_text(
            'name: probe\nversion: 1.0.0\nmanifest_version: 2\n' + extra)

    def enable(self, expected=None):
        from pm.client import sync_venv
        from pm.plugin_inputs import Selection
        from pm import paths
        with patch('hermes_cli.steward.read_install_stamp', return_value={'updateMechanism': 'external'}), \
             patch('pm.client._request', side_effect=AssertionError('must not start PM worker')):
            sync_venv(explicit=True, plugins=Selection({
                'home': str(self.home), 'enabled': ['probe'], 'disabled': [],
                **({'expected_config': expected} if expected else {}),
            }))
        self.assertFalse((self.home / 'installs' / 'unused').exists())
        from pm.environments import runtime_facts_path
        self.assertFalse(runtime_facts_path(paths.repo_root()).exists())

    def test_publication_records_native_receipt(self):
        from pm import receipt
        with receipt.worker_context('arch-publication'):
            self.enable()
            result = receipt.last_for_update('arch-publication', consume=True)
        self.assertIsNotNone(result)

    def test_dependency_free_enable_preserves_other_settings(self):
        self.enable()
        text = self.config.read_text()
        self.assertIn('# preserve me', text)
        self.assertIn('default: keep', text)
        self.assertIn('probe', text)

    def test_missing_dependency_refuses_without_config_change(self):
        self.manifest('pip_dependencies: [hermes-nonexistent-package-zz>=1]\n')
        before = self.config.read_bytes()
        with self.assertRaisesRegex(Exception, 'pacman'):
            self.enable()
        self.assertEqual(self.config.read_bytes(), before)

    def test_satisfied_dependency_uses_system_metadata(self):
        self.manifest('pip_dependencies: [packaging>=1]\n')
        self.enable()

    def test_incompatible_dependency_refuses(self):
        self.manifest('pip_dependencies: [packaging<0]\n')
        with self.assertRaisesRegex(Exception, 'pacman'):
            self.enable()

    def test_package_build_refuses(self):
        (self.plugin / 'pyproject.toml').write_text(
            '[build-system]\nrequires=["setuptools"]\n'
            '[project]\nname="probe"\nversion="1"\n')
        with self.assertRaisesRegex(Exception, 'packag'):
            self.enable()

    def test_direct_url_refuses(self):
        self.manifest('pip_dependencies: ["probe @ https://example.invalid/probe.whl"]\n')
        with self.assertRaisesRegex(Exception, 'URL'):
            self.enable()

    def test_stale_config_refuses(self):
        with self.assertRaisesRegex(Exception, 'changed'):
            self.enable('0' * 64)


if __name__ == '__main__':
    unittest.main()
