# My Personal Website

This is a simple personal website that can be installed on your desktop from a modern browser.

## How to view it

Double-click `Open My Personal Website.bat` from File Explorer. It will open
the website in your browser after the local server is ready. The website's
**Open folder** button will open this folder in File Explorer.

To open only the website folder, double-click `Open Website Folder.bat`.

Or open a terminal in this folder and run:

```powershell
python local_server.py
```

Then open:

```text
http://127.0.0.1:4173
```

If a change does not show right away, open:

```text
http://127.0.0.1:4173/?v=11
```

Shared files are stored in the local SQLite database `data/shared_files_v2.db`.
The app also keeps a copy in the `uploads` folder for File Explorer access.

## How to install it on desktop

1. Open the site in Chrome or Edge.
2. Click the install icon in the address bar.
3. Choose **Install**.

## What to customize

- Change `Your Name` in `index.html`.
- Replace `you@example.com` with your email.
- Update the About, Work, and Contact sections.
- Replace the letter `V` in the logo and portrait with your initial.
