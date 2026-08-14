# File Merger (Basic / Terminal) — How to Use

Merge multiple PDF files into one PDF, or multiple Word (.docx) documents
into one Word document, from the command line.

## Requirements

- Python 3.8+

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Libraries: `pypdf`, `python-docx`

> **Note (this machine):** the system `lxml` / `cryptography` / `cffi` are
> broken. Reinstall into your user site:
> ```bash
> pip install --user --force-reinstall lxml cffi cryptography
> ```

## 2. How to Run

### Merge PDFs (explicit list)

```bash
python main.py doc1.pdf doc2.pdf doc3.pdf -o merged.pdf
```

### Merge Word documents

```bash
python main.py report1.docx report2.docx -o combined.docx
```

### Merge everything in a folder

```bash
python main.py ./pdfs/ -o merged.pdf
```

### Use a wildcard

```bash
python main.py chapter*.pdf -o book.pdf
```

## 3. Options

| Flag            | Meaning                                        |
| --------------- | ---------------------------------------------- |
| `-o, --output`  | Output path (default: `merged_<timestamp>.<ext>`) |
| `--force`       | Overwrite the output file if it already exists |

## 4. Notes

- All files must be the **same type** (all PDF, or all DOCX)
- Order is preserved: files are merged in the order you list them
- Folder / wildcard input only keeps files matching the first file's type

## 5. Troubleshooting

| Problem                 | Fix                                          |
| ----------------------- | -------------------------------------------- |
| `Wrong type ...`        | Mixing PDF and DOCX — use one type per run   |
| `You need at least two` | Add two or more files                        |
| `already exists`        | Add `--force` to overwrite                   |
| `No module named 'docx'` | `pip install python-docx`                   |
| `No module named 'pypdf'` | `pip install pypdf`                         |