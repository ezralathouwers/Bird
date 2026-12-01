import json
from pathlib import Path
import shutil
import tempfile
import unittest
import zipfile
import import_chat_illustrations as chat


class ChatImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        with zipfile.ZipFile(chat.ROOT / 'Scripts/Birder-20-nieuwe-vogels-import.zip') as archive:
            archive.extractall(root)
        self.payload = root / 'Birder-20-nieuwe-vogels-import/Illustraties'
        self.project = root / 'current-project'
        self.res = self.project / 'BirdingCompanion/Resources'
        (self.res / 'Assets.xcassets').mkdir(parents=True)
        (self.project / 'BirdingCompanion.xcodeproj').mkdir()
        (self.project / 'BirdingCompanion.xcodeproj/project.pbxproj').write_text('test fixture')
        shutil.copy2(chat.ROOT / 'BirdingCompanion/Resources/WorldSpeciesCatalog.json', self.res / 'WorldSpeciesCatalog.json')
        (self.res / 'ArtworkManifest.json').write_text('[]\n')

    def test_exact_pack_preserves_local_record_and_is_idempotent(self):
        existing = json.loads((self.payload / 'ArtworkManifest.json').read_text())[0]
        existing['ownerLocalEdit'] = True
        folder = existing['asset'] + '.imageset'
        shutil.copytree(self.payload / 'Assets.xcassets' / folder, self.res / 'Assets.xcassets' / folder)
        (self.res / 'ArtworkManifest.json').write_text(json.dumps([existing]))
        result = chat.install(self.project, self.payload)
        self.assertEqual((result['restored'], result['kept']), (39, 1))
        before = (self.res / 'ArtworkManifest.json').read_bytes()
        rows = json.loads(before)
        self.assertEqual(len(rows), 40)
        self.assertTrue(rows[0]['ownerLocalEdit'])
        self.assertTrue(all(not r['anatomyReview']['twoWings'] for r in rows))
        result = chat.install(self.project, self.payload)
        self.assertEqual((result['restored'], result['kept']), (0, 40))
        self.assertEqual((self.res / 'ArtworkManifest.json').read_bytes(), before)

    def test_tampering_stops_before_destination_changes(self):
        path = next(self.payload.glob('Assets.xcassets/*.imageset/*.png'))
        path.write_bytes(path.read_bytes() + b'modified')
        with self.assertRaisesRegex(ValueError, 'gewijzigd'):
            chat.install(self.project, self.payload)
        self.assertEqual((self.res / 'ArtworkManifest.json').read_text(), '[]\n')
        self.assertEqual(list((self.res / 'Assets.xcassets').iterdir()), [])


if __name__ == '__main__': unittest.main()
