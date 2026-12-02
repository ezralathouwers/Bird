import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from PIL import Image
import import_all_chat_series as importer


class AllSeriesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / 'downloads'
        self.source.mkdir()
        self.project = self.root / 'app'
        self.res = self.project / 'BirdingCompanion/Resources'
        (self.res / 'Assets.xcassets').mkdir(parents=True)
        (self.project / 'BirdingCompanion.xcodeproj').mkdir()
        (self.project / 'BirdingCompanion.xcodeproj/project.pbxproj').write_text('fixture')
        (self.res / 'WorldSpeciesCatalog.json').write_text(json.dumps([dict(id='birdnet-v3:BN00001')]))
        (self.res / 'ArtworkManifest.json').write_text('[]\n')
        self.rows, self.bytes = [], {}
        for role, color in [('primary', 'red'), ('dynamic', 'blue')]:
            image = Image.new('RGBA', (1024, 1024))
            image.paste(color, (200, 200, 800, 800))
            handle = io.BytesIO()
            image.save(handle, format='PNG')
            data = handle.getvalue()
            name = 'birdnet-v3-BN00001-' + role + '.png'
            self.bytes[name] = data
            self.rows.append(dict(speciesID='birdnet-v3:BN00001', dutchName='Testvogel',
                                  role=role, file=name, sha256=hashlib.sha256(data).hexdigest(),
                                  width=1024, height=1024, series=1))
        self.write_zip()

    def write_zip(self):
        with zipfile.ZipFile(self.source / 'reeks.zip', 'w') as z:
            for name, data in self.bytes.items():
                z.writestr('Reeks/' + name, data)

    def test_inventory_has_all_pairs_and_latest_corrections(self):
        rows = importer.inventory()
        self.assertEqual(len(rows), 360)
        self.assertEqual(len({r['speciesID'] for r in rows}), 180)
        self.assertEqual({r['role'] for r in rows}, {'primary', 'dynamic'})
        for name in ['CHAT_ILLUSTRATIONS_20261201.json',
                     'CHAT_ILLUSTRATIONS_20261201_EXTRA.json',
                     'CHAT_ILLUSTRATIONS_20261201_EXTRA2.json']:
            original = json.loads((importer.ROOT / 'Docs' / name).read_text())['images']
            by_key = {(r['speciesID'], r['role']): r['sha256'] for r in rows}
            self.assertTrue(all(by_key[r['speciesID'], r['role']] == r['sha256'] for r in original))

    def test_keeps_existing_local_art_and_rerun_is_noop(self):
        local = importer.manifest_row(self.rows[0])
        local['ownerLocalEdit'] = True
        folder = self.res / 'Assets.xcassets' / (local['asset'] + '.imageset')
        folder.mkdir()
        # A newer local image deliberately differs from the delivered candidate.
        data = self.bytes[self.rows[1]['file']]
        local['sha256'] = hashlib.sha256(data).hexdigest()
        (folder / 'local.png').write_bytes(data)
        (folder / 'Contents.json').write_text(json.dumps(dict(images=[dict(filename='local.png')])))
        (self.res / 'ArtworkManifest.json').write_text(json.dumps([local]))
        result = importer.install(self.project, self.source, self.rows)
        self.assertEqual((result['restored'], result['kept']), (1, 1))
        before = (self.res / 'ArtworkManifest.json').read_bytes()
        rows = json.loads(before)
        self.assertTrue(rows[0]['ownerLocalEdit'])
        self.assertEqual((folder / 'local.png').read_bytes(), data)
        self.assertFalse(rows[1]['anatomyReview']['twoWings'])
        result = importer.install(self.project, self.source, self.rows)
        self.assertEqual((result['restored'], result['kept']), (0, 2))
        self.assertEqual((self.res / 'ArtworkManifest.json').read_bytes(), before)

    def test_missing_or_changed_sources_stop_before_install(self):
        self.bytes[self.rows[0]['file']] += b'changed'
        del self.bytes[self.rows[1]['file']]
        self.write_zip()
        with self.assertRaisesRegex(ValueError, 'niets geïnstalleerd'):
            importer.install(self.project, self.source, self.rows)
        self.assertEqual((self.res / 'ArtworkManifest.json').read_text(), '[]\n')
        self.assertEqual(list((self.res / 'Assets.xcassets').iterdir()), [])

    def test_older_duplicate_is_ignored_when_exact_version_exists(self):
        old = self.source / 'a-oude-reeks.zip'
        with zipfile.ZipFile(old, 'w') as z:
            for name in self.bytes:
                z.writestr(name, b'old version')
        self.assertEqual(len(importer.locate(self.source, self.rows)), 2)

    def test_failure_after_first_swap_rolls_back_all_assets(self):
        def fail():
            raise RuntimeError('interrupted')
        with self.assertRaisesRegex(RuntimeError, 'interrupted'):
            importer.install(self.project, self.source, self.rows, after_swap=fail)
        self.assertEqual((self.res / 'ArtworkManifest.json').read_text(), '[]\n')
        self.assertEqual(list((self.res / 'Assets.xcassets').iterdir()), [])
        self.assertFalse((self.project / '.artwork-api/pending-repair-install.json').exists())
        result = importer.install(self.project, self.source, self.rows)
        self.assertEqual(result['restored'], 2)


if __name__ == '__main__':
    unittest.main()
