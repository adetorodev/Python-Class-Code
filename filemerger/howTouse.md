# File Merger — Project Overview

Combine multiple **PDF** or **Word (.docx)** files into one document.

## Projects in this folder

| Version | Folder  | Type          | How to use                        |
| ------- | ------- | ------------- | --------------------------------- |
| Basic   | `basic/` | Terminal CLI  | → [`basic/howTouse.md`](basic/howTouse.md) |
| GUI     | `GUI/`  | PyQt6 desktop | → [`GUI/howTouse.md`](GUI/howTouse.md) |

## Shared notes

- Both merge **PDF** files (`pypdf`) and **Word .docx** files (`python-docx`)
- You need at least **two files** of the same type to merge
- Install deps per project with `pip install -r requirements.txt`

> On this machine the system `lxml`, `cryptography` and `cffi` packages are
> broken, so reinstall them into your user site first:
> `pip install --user --force-reinstall lxml cffi cryptography`