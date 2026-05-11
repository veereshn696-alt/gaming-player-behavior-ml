from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import datetime, timezone
import json
import mimetypes
import os
import sqlite3
import subprocess
import sys
import urllib.parse


PROJECT_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = PROJECT_DIR / "uploads"
DATABASE_DIR = PROJECT_DIR / "data"
DATABASE_PATH = DATABASE_DIR / "shared_files_v2.db"
MAX_UPLOAD_SIZE = 100 * 1024 * 1024


class PersonalSiteHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PROJECT_DIR), **kwargs)

    def do_GET(self):
        if self.path.startswith("/open-folder"):
            self.open_folder(PROJECT_DIR)
            return

        if self.path.startswith("/open-uploads"):
            self.open_folder(UPLOAD_DIR)
            return

        if self.path.startswith("/files"):
            self.list_files()
            return

        if self.path.startswith("/file/"):
            self.serve_database_file()
            return

        if self.path.startswith("/server-status"):
            self.server_status()
            return

        super().do_GET()

    def do_POST(self):
        if self.path.startswith("/upload"):
            self.upload_files()
            return

        self.send_error(404, "Not found")

    def open_folder(self, folder):
        if os.name != "nt":
            self.send_error(501, "Opening folders is only configured for Windows.")
            return

        folder.mkdir(exist_ok=True)
        subprocess.Popen(["explorer", str(folder)])
        self.send_json({"ok": True, "folder": str(folder)})

    def server_status(self):
        self.send_json({"ok": True, "type": "personal-site-file-share-server", "version": 3, "database": str(DATABASE_PATH)})

    def list_files(self):
        with connect_database() as database:
            rows = database.execute(
                """
                SELECT id, name, size, created_at
                FROM shared_files
                ORDER BY id DESC
                """
            ).fetchall()

        files = [
            {
                "id": row["id"],
                "name": row["name"],
                "size": row["size"],
                "createdAt": row["created_at"],
                "url": f"file/{row['id']}/{urllib.parse.quote(row['name'])}",
            }
            for row in rows
        ]

        self.send_json({"ok": True, "files": files})

    def serve_database_file(self):
        parts = urllib.parse.urlparse(self.path).path.split("/")

        if len(parts) < 3 or not parts[2].isdigit():
            self.send_error(404, "File not found")
            return

        file_id = int(parts[2])

        with connect_database() as database:
            row = database.execute(
                """
                SELECT name, mime_type, size, content
                FROM shared_files
                WHERE id = ?
                """,
                (file_id,),
            ).fetchone()

        if not row:
            self.send_error(404, "File not found")
            return

        self.send_response(200)
        self.send_header("Content-Type", row["mime_type"] or "application/octet-stream")
        self.send_header("Content-Length", str(row["size"]))
        self.send_header("Content-Disposition", f"inline; filename=\"{row['name']}\"")
        self.end_headers()
        self.wfile.write(row["content"])

    def upload_files(self):
        length = int(self.headers.get("Content-Length", "0"))

        if length <= 0:
            self.send_error(400, "No files were sent.")
            return

        if length > MAX_UPLOAD_SIZE:
            self.send_error(413, "Upload is too large.")
            return

        content_type = self.headers.get("Content-Type", "")
        boundary_marker = "boundary="

        if boundary_marker not in content_type:
            self.send_error(400, "Expected a file upload form.")
            return

        boundary = content_type.split(boundary_marker, 1)[1].strip().strip('"')
        body = self.rfile.read(length)
        saved_files = self.save_multipart_files(body, boundary.encode("utf-8"))
        self.send_json({"ok": True, "files": saved_files})

    def save_multipart_files(self, body, boundary):
        UPLOAD_DIR.mkdir(exist_ok=True)
        saved_files = []
        delimiter = b"--" + boundary

        for part in body.split(delimiter):
            part = part.strip()

            if not part or part == b"--" or b"\r\n\r\n" not in part:
                continue

            header_block, content = part.split(b"\r\n\r\n", 1)
            headers = header_block.decode("utf-8", errors="ignore")

            if "filename=" not in headers:
                continue

            filename = self.extract_filename(headers)

            if not filename:
                continue

            if content.endswith(b"\r\n"):
                content = content[:-2]

            target = self.unique_upload_path(filename)
            target.write_bytes(content)
            file_record = save_file_to_database(
                name=target.name,
                mime_type=self.extract_content_type(headers),
                content=content,
                disk_path=target,
            )
            saved_files.append(file_record)

        return saved_files

    def extract_filename(self, headers):
        _, filename_part = headers.split("filename=", 1)
        filename = filename_part.split(";", 1)[0].strip().strip('"')
        filename = Path(filename).name
        safe_name = "".join(char for char in filename if char not in '<>:"/\\|?*').strip()
        return safe_name or "shared-file"

    def extract_content_type(self, headers):
        for line in headers.splitlines():
            if line.lower().startswith("content-type:"):
                return line.split(":", 1)[1].strip()

        guessed_type, _ = mimetypes.guess_type("shared-file")
        return guessed_type or "application/octet-stream"

    def unique_upload_path(self, filename):
        target = UPLOAD_DIR / filename

        if not target.exists():
            return target

        stem = target.stem
        suffix = target.suffix
        counter = 1

        while True:
            candidate = UPLOAD_DIR / f"{stem}-{counter}{suffix}"

            if not candidate.exists():
                return candidate

            counter += 1

    def send_json(self, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run():
    init_database()
    port = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", "4173"))
    server = ThreadingHTTPServer(("127.0.0.1", port), PersonalSiteHandler)
    print(f"Personal website running at http://127.0.0.1:{port}/")
    server.serve_forever()


def connect_database():
    database = sqlite3.connect(DATABASE_PATH)
    database.execute("PRAGMA journal_mode=MEMORY")
    database.execute("PRAGMA synchronous=OFF")
    database.row_factory = sqlite3.Row
    return database


def init_database():
    UPLOAD_DIR.mkdir(exist_ok=True)
    DATABASE_DIR.mkdir(exist_ok=True)

    with connect_database() as database:
        database.execute(
            """
            CREATE TABLE IF NOT EXISTS shared_files (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              name TEXT NOT NULL,
              mime_type TEXT NOT NULL,
              size INTEGER NOT NULL,
              content BLOB NOT NULL,
              disk_path TEXT NOT NULL,
              created_at TEXT NOT NULL
            )
            """
        )

    import_existing_uploads()


def import_existing_uploads():
    if not UPLOAD_DIR.exists():
        return

    for path in UPLOAD_DIR.iterdir():
        if not path.is_file() or path.name.startswith("."):
            continue

        with connect_database() as database:
            existing = database.execute(
                """
                SELECT id
                FROM shared_files
                WHERE name = ? AND size = ?
                """,
                (path.name, path.stat().st_size),
            ).fetchone()

        if not existing:
            mime_type, _ = mimetypes.guess_type(path.name)
            save_file_to_database(path.name, mime_type or "application/octet-stream", path.read_bytes(), path)


def save_file_to_database(name, mime_type, content, disk_path):
    created_at = datetime.now(timezone.utc).isoformat()

    with connect_database() as database:
        cursor = database.execute(
            """
            INSERT INTO shared_files (name, mime_type, size, content, disk_path, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (name, mime_type or "application/octet-stream", len(content), sqlite3.Binary(content), str(disk_path), created_at),
        )
        file_id = cursor.lastrowid

    return {
        "id": file_id,
        "name": name,
        "size": len(content),
        "createdAt": created_at,
        "url": f"file/{file_id}/{urllib.parse.quote(name)}",
    }


if __name__ == "__main__":
    run()
