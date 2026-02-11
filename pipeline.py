"""
Video Processing Hub - Pipeline

Usage:
  1. Capture: python pipeline.py capture [--save-dir DIR] [--interval MS]
     Opens the ScreenLog GUI for screen area selection and timed capture.

  2. OCR:    python pipeline.py ocr [--input-dir DIR] [--output FILE]
     Runs OCR on captured screenshots and outputs extracted text.

  3. Process: python pipeline.py process [--save-dir DIR] [--interval MS] [--output FILE]
     Full flow: capture → auto-detect end → OCR. Capture is considered done
     when no new image appears for interval * 2.
"""

import argparse
import glob
import subprocess
import sys
import os
import time
import threading

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


def _resolve(path):
    """Resolve relative path against PROJECT_DIR."""
    if os.path.isabs(path):
        return path
    return os.path.join(PROJECT_DIR, path)


def run_capture(args):
    save_dir = _resolve(args.save_dir)
    cmd = [
        sys.executable,
        os.path.join(PROJECT_DIR, "screenlog", "main.py"),
        "--save-dir", save_dir,
        "--interval", str(args.interval),
    ]
    subprocess.run(cmd)


def run_ocr(input_dir, output_file):
    input_dir = _resolve(input_dir)
    output_file = _resolve(output_file)
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    sys.path.insert(0, PROJECT_DIR)
    from subtitle_grabber.extract_text import main as extract_main
    extract_main(input_dir=input_dir, output_file=output_file)


def _watch_capture_dir(save_dir, timeout_s, stop_event):
    """Watch capture directory. Set stop_event when no new file for timeout_s seconds."""
    last_count = 0
    last_change_time = None

    while not stop_event.is_set():
        files = glob.glob(os.path.join(save_dir, "*.png"))
        count = len(files)

        if count > last_count:
            last_count = count
            last_change_time = time.time()
        elif last_change_time and (time.time() - last_change_time) >= timeout_s:
            print(f"\nNo new screenshots for {timeout_s}s, capture considered done.")
            stop_event.set()
            return

        time.sleep(0.5)


def run_process(args):
    save_dir = _resolve(args.save_dir)
    output_file = _resolve(args.output)
    interval_ms = args.interval
    timeout_s = (interval_ms * 2) / 1000.0

    os.makedirs(save_dir, exist_ok=True)
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    # Launch capture GUI in subprocess
    cmd = [
        sys.executable,
        os.path.join(PROJECT_DIR, "screenlog", "main.py"),
        "--save-dir", save_dir,
        "--interval", str(interval_ms),
    ]
    capture_proc = subprocess.Popen(cmd)

    # Watch directory for inactivity
    stop_event = threading.Event()
    watcher = threading.Thread(target=_watch_capture_dir, args=(save_dir, timeout_s, stop_event))
    watcher.daemon = True
    watcher.start()

    # Wait for either: watcher detects idle OR user closes GUI
    while capture_proc.poll() is None and not stop_event.is_set():
        time.sleep(0.3)

    if capture_proc.poll() is None:
        # Watcher detected idle, terminate GUI
        print("Closing capture GUI...")
        capture_proc.terminate()
        capture_proc.wait()
        time.sleep(0.5)  # let any in-flight file writes finish

    # Remove corrupted (truncated) PNG files
    for f in glob.glob(os.path.join(save_dir, "*.png")):
        try:
            if os.path.getsize(f) < 100:
                os.remove(f)
        except OSError:
            pass

    # Run OCR
    print("\nStarting OCR...")
    run_ocr(input_dir=save_dir, output_file=output_file)
    print(f"\nDone. OCR result saved to {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Video Processing Hub")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # capture
    cap_parser = subparsers.add_parser("capture", help="Capture screenshots from screen region")
    cap_parser.add_argument("--save-dir", type=str, default="output/captures", help="Directory to save screenshots")
    cap_parser.add_argument("--interval", type=int, default=500, help="Capture interval in milliseconds")

    # ocr
    ocr_parser = subparsers.add_parser("ocr", help="Run OCR on captured screenshots")
    ocr_parser.add_argument("--input-dir", type=str, default="output/captures", help="Directory containing PNG screenshots")
    ocr_parser.add_argument("--output", type=str, default="output/extracted_text.txt", help="Output text file path")

    # process (full flow)
    proc_parser = subparsers.add_parser("process", help="Full flow: capture → auto-detect end → OCR")
    proc_parser.add_argument("--save-dir", type=str, default="output/captures", help="Directory to save screenshots")
    proc_parser.add_argument("--interval", type=int, default=500, help="Capture interval in milliseconds")
    proc_parser.add_argument("--output", type=str, default="output/extracted_text.txt", help="Output text file path")

    args = parser.parse_args()

    os.makedirs("output", exist_ok=True)

    if args.command == "capture":
        run_capture(args)
    elif args.command == "ocr":
        run_ocr(input_dir=args.input_dir, output_file=args.output)
    elif args.command == "process":
        run_process(args)


if __name__ == "__main__":
    main()
