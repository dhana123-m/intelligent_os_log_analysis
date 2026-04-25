import sys
import os
import time
import subprocess
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

WATCH_DIRECTORY = "data/raw_logs"
WATCH_FILE = "windows_logs.csv"


class LogFileHandler(FileSystemEventHandler):

    def on_modified(self, event):
        if event.src_path.endswith(WATCH_FILE):
            print("📁 Log file changed. Waiting for file write to complete...")
        time.sleep(2)  # wait for Windows to release file

        for attempt in range(3):  # retry up to 3 times
            try:
                print("🔄 Running parser...")
                subprocess.run(
                    ["python", "logs_parser/parse_windows_logs.py"],
                    shell=True,
                    check=True
                )
                print("✅ Parsing completed successfully.")
                break
            except Exception as e:
                print(f"⚠ File still locked. Retrying... ({attempt+1}/3)")
                time.sleep(2)


if __name__ == "__main__":

    event_handler = LogFileHandler()
    observer = Observer()

    observer.schedule(event_handler, path=WATCH_DIRECTORY, recursive=False)
    observer.start()

    print("👀 Watching windows_logs.csv for changes...")

    try:
        while True:
            time.sleep(2)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()
