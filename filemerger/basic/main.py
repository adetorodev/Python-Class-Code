#!/usr/bin/env python3
"""File Merger (Basic / Terminal).

Merge multiple PDF files into one PDF, or multiple Word (.docx) documents
into one Word document, from the command line.

Usage:
    python main.py file1.pdf file2.pdf -o merged.pdf
    python main.py a.docx b.docx -o combined.docx
    python main.py path/to/folder -o out.pdf    # merges all PDFs in folder
"""
import argparse
import glob
import os
import sys

from merger import MergeError, merge


from merger import SUPPORTED_PDF, SUPPORTED_WORD

def collect_files(paths):
    """Expand arguments to a flat list of files.

    A directory or wildcard expands to every supported file inside it
    (matching the type of the first explicitly listed file, if any).
    """
    files = []
    for item in paths:
        if os.path.isdir(item):
            files.extend(sorted(glob.glob(os.path.join(item, "*"))))
        elif glob.has_magic(item):
            files.extend(sorted(glob.glob(item)))
        else:
            files.append(item)

    # determine the target extension from the first real file
    target_ext = None
    for f in files:
        ext = os.path.splitext(f)[1].lower()
        if ext in SUPPORTED_PDF or ext in SUPPORTED_WORD:
            target_ext = ext
            break
    if target_ext:
        files = [f for f in files if os.path.splitext(f)[1].lower() == target_ext]
    return files


def main():
    parser = argparse.ArgumentParser(
        prog="filemerger",
        description="Merge PDF files or Word (.docx) documents.",
    )
    parser.add_argument(
        "files",
        nargs="+",
        help="PDF/.docx files, folders, or wildcards to merge.",
    )
    parser.add_argument(
        "-o", "--output",
        default=None,
        help="Output file path (default: merged_<timestamp>.<ext>).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite the output file if it already exists.",
    )
    args = parser.parse_args()

    try:
        files = collect_files(args.files)
        files = [f for f in files if not os.path.isdir(f)]
        if not files:
            raise MergeError("No files found to merge.")

        ext = os.path.splitext(files[0])[1].lower()
        default_out = f"merged_{int(__import__('time').time())}{ext}"
        output = args.output or default_out
        output = output if output.lower().endswith(ext) else output + ext

        if os.path.exists(output) and not args.force:
            raise MergeError(
                f"'{output}' already exists. Use --force to overwrite."
            )

        print(f"Merging {len(files)} file(s) -> {output}")
        merge(files, output)
        print(f"Success: {output}")
    except MergeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())