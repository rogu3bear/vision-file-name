"""
Unit tests for image_processor.py
Run with: python -m pytest test_image_processor.py -v
"""

import unittest
import os
import tempfile
import shutil
from pathlib import Path
from PIL import Image
import io

# Import functions to test
from image_processor import (
    sanitize_filename,
    has_processed_marker,
    encode_image_to_base64,
    __version__
)


class TestSanitizeFilename(unittest.TestCase):
    """Test the sanitize_filename function."""

    def test_basic_sanitization(self):
        """Test basic character sanitization."""
        self.assertEqual(sanitize_filename("hello world"), "hello_world")
        self.assertEqual(sanitize_filename("test,file;name"), "test_file_name")
        self.assertEqual(sanitize_filename("my-file:name"), "my_file_name")

    def test_invalid_characters_removal(self):
        """Test removal of filesystem-invalid characters."""
        self.assertEqual(sanitize_filename('test<>:"/\\|?*file'), "testfile")

    def test_underscore_consolidation(self):
        """Test consolidation of multiple underscores."""
        self.assertEqual(sanitize_filename("test___multiple___underscores"), "test_multiple_underscores")

    def test_strip_leading_trailing_underscores(self):
        """Test stripping of leading/trailing underscores."""
        self.assertEqual(sanitize_filename("_leading"), "leading")
        self.assertEqual(sanitize_filename("trailing_"), "trailing")
        self.assertEqual(sanitize_filename("_both_"), "both")

    def test_length_limit(self):
        """Test filename length limiting."""
        long_string = "a" * 150
        result = sanitize_filename(long_string)
        self.assertEqual(len(result), 100)

    def test_empty_string(self):
        """Test handling of empty strings."""
        self.assertEqual(sanitize_filename(""), "")

    def test_special_cases(self):
        """Test special filename cases."""
        self.assertEqual(sanitize_filename("red_mug_steam_handle"), "red_mug_steam_handle")
        self.assertEqual(sanitize_filename("test.file.name"), "test.file.name")


class TestHasProcessedMarker(unittest.TestCase):
    """Test the has_processed_marker function."""

    def test_original_prefix_desc_scheme(self):
        """Test detection with original_prefix_desc naming scheme."""
        self.assertTrue(has_processed_marker("image_IMGSCAN_description.jpg", "IMGSCAN", "original_prefix_desc"))
        self.assertFalse(has_processed_marker("image_description.jpg", "IMGSCAN", "original_prefix_desc"))
        self.assertFalse(has_processed_marker("image.jpg", "IMGSCAN", "original_prefix_desc"))

    def test_prefix_desc_scheme(self):
        """Test detection with prefix_desc naming scheme."""
        self.assertTrue(has_processed_marker("IMGSCAN_description.jpg", "IMGSCAN", "prefix_desc"))
        self.assertFalse(has_processed_marker("image_IMGSCAN_description.jpg", "IMGSCAN", "prefix_desc"))
        self.assertFalse(has_processed_marker("description.jpg", "IMGSCAN", "prefix_desc"))

    def test_desc_only_scheme(self):
        """Test detection with desc_only naming scheme (should always return False)."""
        self.assertFalse(has_processed_marker("anything.jpg", "IMGSCAN", "desc_only"))
        self.assertFalse(has_processed_marker("IMGSCAN_description.jpg", "IMGSCAN", "desc_only"))

    def test_no_prefix(self):
        """Test behavior when prefix is empty."""
        self.assertFalse(has_processed_marker("image.jpg", "", "original_prefix_desc"))
        self.assertFalse(has_processed_marker("image.jpg", None, "prefix_desc"))


class TestEncodeImageToBase64(unittest.TestCase):
    """Test the encode_image_to_base64 function."""

    def setUp(self):
        """Set up temporary directory and test image."""
        self.temp_dir = tempfile.mkdtemp()
        self.test_image_path = os.path.join(self.temp_dir, "test_image.png")

        # Create a simple test image
        img = Image.new('RGB', (100, 100), color='red')
        img.save(self.test_image_path)

    def tearDown(self):
        """Clean up temporary directory."""
        shutil.rmtree(self.temp_dir)

    def test_valid_image_encoding(self):
        """Test encoding a valid image."""
        result = encode_image_to_base64(self.test_image_path)
        self.assertIsNotNone(result)
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

    def test_rgba_image_conversion(self):
        """Test RGBA image is converted to RGB."""
        rgba_path = os.path.join(self.temp_dir, "rgba_image.png")
        img = Image.new('RGBA', (100, 100), color=(255, 0, 0, 128))
        img.save(rgba_path)

        result = encode_image_to_base64(rgba_path)
        self.assertIsNotNone(result)

    def test_nonexistent_image(self):
        """Test handling of nonexistent image file."""
        nonexistent_path = os.path.join(self.temp_dir, "nonexistent.png")
        result = encode_image_to_base64(nonexistent_path)
        self.assertIsNone(result)


class TestVersionInfo(unittest.TestCase):
    """Test version information."""

    def test_version_exists(self):
        """Test that version is defined."""
        self.assertIsNotNone(__version__)
        self.assertIsInstance(__version__, str)
        self.assertEqual(__version__, "0.2.0")

    def test_version_format(self):
        """Test version follows semantic versioning pattern."""
        parts = __version__.split('.')
        self.assertEqual(len(parts), 3)
        self.assertTrue(all(part.isdigit() for part in parts))


if __name__ == '__main__':
    # Run tests
    unittest.main(verbosity=2)
