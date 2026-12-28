# File Organizer

A small Python command-line utility that sorts files into category folders based on their extensions. It uses a preview-first workflow: files are never moved unless you explicitly pass `--apply`.

## Features

- Groups documents, images, audio, videos, archives, code, and other files.
- Shows a dry-run preview by default.
- Moves files only after explicit confirmation through the `--apply` option.
- Avoids overwriting existing files by selecting numbered destination names.
- Skips subdirectories and reports invalid folder paths clearly.
- Uses only the Python standard library.

## Requirements

- Python 3.10 or later
- No third-party packages

## Run

Preview the changes first:

```bash
python main.py /path/to/your/folder
```

Apply the displayed organization plan:

```bash
python main.py /path/to/your/folder --apply
```

Replace `/path/to/your/folder` with the folder you want to organize. Always review the preview before applying changes. Consider testing on a copy of important files first.

## Example

```text
PREVIEW ONLY: 3 file(s)
  holiday.jpg -> Images/holiday.jpg
  report.pdf -> Documents/report.pdf
  archive.zip -> Archives/archive.zip

Nothing has been moved. Run again with --apply to confirm.
```

## Project structure

```text
file-organizer/
├── organizer.py
├── main.py
├── tests/
│   └── test_organizer.py
├── README.md
└── .gitignore
```

## Tests

Run the unit tests from the project root:

```bash
python -m unittest discover -s tests -v
```

The tests cover extension categorization, preview safety, directory handling, collision-safe destination names, actual moves, and invalid paths. Tests use temporary folders and do not touch personal files.

## Limitations

- Only files directly inside the selected folder are organized; nested folders are left untouched.
- Files are classified by extension, not by inspecting their contents.
- The preview and apply commands are separate runs, so the folder may change between them. The program rechecks destination names immediately before moving.

## Possible improvements

- Add an option for recursive organization.
- Allow users to customize file categories.
- Add a graphical interface.

## License

This project is provided for educational use. Add a license if you want to define formal reuse permissions.
