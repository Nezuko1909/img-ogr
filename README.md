# Image Organizer

A simple Python application that scans a folder tree for JPG, JPEG, and PNG files, classifies each image by orientation (Landscape, Portrait, Square), and moves it into a matching subfolder created directly inside the selected root folder.

## Requirements

Install Pillow:

```bash
pip install pillow
```

## CLI usage

Run the app with a target folder:

```bash
python app.py "C:/path/to/folder"
```

If no folder path is given, the current working directory is used.

## GUI usage

Launch the graphical interface:

```bash
python app.py --gui
```

The GUI opens a folder picker and then organizes the selected folder.

## Notes

- Only JPG, JPEG, and PNG files are processed.
- Non-image files are skipped automatically.
- Corrupt or unreadable images are skipped and reported.
- If a destination file already exists, a numeric suffix is added to avoid overwriting.
