import shutil
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from app import organize_images


class OrganizeImagesTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.mkdtemp(prefix="imgmgr-tests-", dir=".")
        self.root = Path(self.tempdir)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_organizes_images_into_category_folders_and_skips_non_images(self):
        landscape = self.root / "landscape.jpg"
        portrait = self.root / "nested" / "portrait.png"
        square = self.root / "nested" / "square.jpeg"
        non_image = self.root / "notes.txt"
        portrait.parent.mkdir(parents=True, exist_ok=True)

        Image.new("RGB", (200, 100), color="red").save(landscape)
        Image.new("RGB", (100, 200), color="blue").save(portrait)
        Image.new("RGB", (120, 120), color="green").save(square)
        non_image.write_text("ignore me", encoding="utf-8")

        summary = organize_images(self.root)

        self.assertEqual(summary["processed"], 3)
        self.assertEqual(summary["moved"], 3)
        self.assertEqual(summary["skipped"], 1)
        self.assertTrue((self.root / "Landscape" / landscape.name).exists())
        self.assertTrue((self.root / "Portrait" / portrait.name).exists())
        self.assertTrue((self.root / "Square" / square.name).exists())
        self.assertFalse(landscape.exists())
        self.assertFalse(portrait.exists())
        self.assertFalse(square.exists())
        self.assertTrue(non_image.exists())


if __name__ == "__main__":
    unittest.main()
