import json
from pathlib import Path
import shutil
from unittest.mock import patch

import import_chat_series_77_144 as latest
import test_import_all_chat_series as original


class Series77To144Tests(original.AllSeriesTests):
    def setUp(self):
        super().setUp()
        for row in self.rows:
            row.update(created='2026-12-14', series=143)
        active = patch.object(original, 'importer', latest)
        active.start()
        self.addCleanup(active.stop)

    def test_inventory_has_all_pairs_and_latest_corrections(self):
        rows = latest.inventory()
        self.assertEqual(len(rows), 1340)
        self.assertEqual(len({r['speciesID'] for r in rows}), 670)
        self.assertEqual({r['series'] for r in rows}, set(range(77, 145)))
        self.assertEqual({r['speciesID'] for r in rows if r['series'] == 144}, {'birdnet-v3:BN09638'})
        self.assertEqual(sum(r['series'] == 144 for r in rows), 2)
        by_key = {(r['speciesID'], r['role']): r['sha256'] for r in rows}
        # Corrected framing from 143 and the completed 108 sources are frozen.
        for name in ['CHAT_ILLUSTRATIONS_20261214.json', 'CHAT_ILLUSTRATIONS_20261214_EXTRA35.json']:
            for row in json.loads((latest.ROOT / 'Docs' / name).read_text())['images']:
                self.assertEqual(by_key[row['speciesID'], row['role']], row['sha256'])

    def test_installed_images_no_longer_need_source_downloads(self):
        latest.install(self.project, self.source, self.rows)
        shutil.rmtree(self.source)
        before = (self.res / 'ArtworkManifest.json').read_bytes()
        result = latest.install(self.project, self.source, self.rows)
        self.assertEqual((result['restored'], result['kept']), (0, 2))
        self.assertEqual((self.res / 'ArtworkManifest.json').read_bytes(), before)

    def test_mixed_nested_zips_and_extracted_sources(self):
        (self.source / 'reeks.zip').unlink()
        nested = self.source / 'alle reeksen/reeks 143/uitgepakt'
        nested.mkdir(parents=True)
        (nested / self.rows[0]['file']).write_bytes(self.bytes[self.rows[0]['file']])
        (nested / 'willekeurige map').mkdir()
        import zipfile
        with zipfile.ZipFile(nested / 'willekeurige map/reeks.zip', 'w') as z:
            z.writestr('Reeks/' + self.rows[1]['file'], self.bytes[self.rows[1]['file']])
        result = latest.install(self.project, self.source, self.rows)
        self.assertEqual(result['restored'], 2)

    def test_pending_import_stops_even_when_no_assets_needed(self):
        latest.install(self.project, self.source, self.rows)
        pending = self.project / '.artwork-api/pending-repair-install.json'
        pending.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'optie 2'):
            latest.install(self.project, self.source, self.rows)

    def test_incomplete_existing_role_is_preserved(self):
        folder = self.res / 'Assets.xcassets' / (Path(self.rows[0]['file']).stem + '.imageset')
        folder.mkdir()
        result = latest.install(self.project, self.source, self.rows)
        self.assertEqual((result['restored'], result['kept']), (1, 1))
        self.assertEqual(list(folder.iterdir()), [])

    def test_existing_role_needs_no_source_while_other_role_installs(self):
        latest.install(self.project, self.source, self.rows[:1])
        del self.bytes[self.rows[0]['file']]
        self.write_zip()
        result = latest.install(self.project, self.source, self.rows)
        self.assertEqual((result['restored'], result['kept']), (1, 1))

    def test_acceptance_preserves_source_dates_and_pending_reviews(self):
        row = dict(self.rows[0], created='2026-12-07', series=77)
        record = latest.manifest_row(row)
        self.assertEqual(record['created'], '2026-12-07')
        self.assertEqual(record['ownerAcceptance']['date'], '2026-12-15')
        self.assertEqual(record['ownerAcceptance']['sha256'], row['sha256'])
        self.assertFalse(any(v for k, v in record['anatomyReview'].items() if k != 'sha256'))
        self.assertFalse(any(record['visualReview'].values()))
