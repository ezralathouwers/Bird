import json
from unittest.mock import patch

import import_chat_series_1_76 as latest
import test_import_all_chat_series as original


class LatestSeriesTests(original.AllSeriesTests):
    def setUp(self):
        super().setUp()
        for row in self.rows:
            row['created'] = '2026-12-01'
        active = patch.object(original, 'importer', latest)
        active.start()
        self.addCleanup(active.stop)

    def test_inventory_has_all_pairs_and_latest_corrections(self):
        rows = latest.inventory()
        self.assertEqual(len(rows), 1674)
        self.assertEqual(len({r['speciesID'] for r in rows}), 837)
        self.assertEqual({r['series'] for r in rows if isinstance(r['series'], int)}, set(range(1, 77)))
        expected = json.loads((latest.ROOT / 'Docs/CHAT_ILLUSTRATIONS_20261202_ALAGOAS_CORRECTED.json').read_text())['images']
        by_key = {(r['speciesID'], r['role']): r['sha256'] for r in rows}
        for row in expected:
            self.assertEqual(by_key[row['speciesID'], row['role']], row['sha256'])

    def test_installed_images_do_not_require_old_downloads(self):
        latest.install(self.project, self.source, self.rows)
        (self.source / 'reeks.zip').unlink()
        before = (self.res / 'ArtworkManifest.json').read_bytes()
        result = latest.install(self.project, self.source, self.rows)
        self.assertEqual((result['restored'], result['kept']), (0, 2))
        self.assertEqual((self.res / 'ArtworkManifest.json').read_bytes(), before)

    def test_acceptance_preserves_original_creation_date(self):
        row = dict(self.rows[0], created='2026-12-06', series=61)
        record = latest.manifest_row(row)
        self.assertEqual(record['created'], '2026-12-06')
        self.assertEqual(record['ownerAcceptance']['date'], '2026-12-07')
        self.assertFalse(record['anatomyReview']['twoWings'])
