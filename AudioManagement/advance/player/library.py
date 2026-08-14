"""Audio library scanner."""

import os

from player.metadata import MetadataReader


class LibraryScanner:
    """Finds supported audio files in folders."""

    def __init__(self, metadata_reader=None):
        self.metadata_reader = metadata_reader or MetadataReader()

    def scan_folder(self, folder):
        """Return a list of audio file paths found in a folder (recursive)."""
        results = []
        if not os.path.isdir(folder):
            return results
        for root, _dirs, files in os.walk(folder):
            for name in files:
                path = os.path.join(root, name)
                if self.metadata_reader.is_supported(path):
                    results.append(path)
        return sorted(results)

    def scan_folders(self, folders):
        files = []
        for folder in folders:
            files.extend(self.scan_folder(folder))
        return sorted(set(files))