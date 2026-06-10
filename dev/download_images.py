#!/usr/bin/env python3
"""
Step 2: Download product images from URLs listed in image_manifest.json.

Usage:
    python download_images.py --manifest image_manifest.json --dest /path/to/images
    python download_images.py --manifest image_manifest.json --dest /path/to/images --retries 3

Checkpoint file (download_checkpoint.json) is written alongside the manifest.
Re-running the command skips already-downloaded images automatically.

Failures are saved to download_failures.json for post-run analysis.
"""
import argparse
import json
import time
from dataclasses import dataclass
from pathlib import Path

from curl_cffi import requests


@dataclass
class DownloadTask:
    """One image to fetch: maps to a ProductImage row via (product_id, color_id, sort_order)."""

    product_id: str
    color_id: str
    url: str
    sort_order: int

    @property
    def key(self) -> str:
        """Stable identifier used as checkpoint and filename base."""
        return f"{self.product_id}_{self.color_id}_{self.sort_order}"


@dataclass
class DownloadResult:
    """Outcome of a single download attempt (possibly after retries)."""

    task: DownloadTask
    success: bool
    local_path: str | None = None
    error: str | None = None
    attempts: int = 1


class Checkpoint:
    """Persists successful downloads so the run can resume after interruption.

    Backed by a JSON file mapping task.key → local_path. Flushed to disk
    after every successful download.
    """

    def __init__(self, path: Path) -> None:
        self._path = path
        self._done: dict[str, str] = {}
        if path.exists():
            self._done = json.loads(path.read_text())
            print(f"Checkpoint loaded: {len(self._done):,} already done")

    def is_done(self, task: DownloadTask) -> bool:
        """Return True if this task was successfully downloaded in a prior run."""
        return task.key in self._done

    def local_path(self, task: DownloadTask) -> str | None:
        """Return the saved local path for a completed task, or None."""
        return self._done.get(task.key)

    def record(self, result: DownloadResult) -> None:
        """Record a successful result and flush to disk immediately."""
        if result.success and result.local_path:
            self._done[result.task.key] = result.local_path
            self.flush()

    def flush(self) -> None:
        """Write checkpoint to disk."""
        self._path.write_text(json.dumps(self._done))


class FailureLog:
    """Accumulates download failures from the current run for post-run analysis.

    Written to download_failures.json at the end of the run. Each run
    starts fresh — failures from prior runs are not carried over.
    """

    def __init__(self, path: Path) -> None:
        self._path = path
        self._failures: list[dict] = []

    def record(self, result: DownloadResult) -> None:
        """Append a failed result."""
        if not result.success:
            self._failures.append(
                {
                    "product_id": result.task.product_id,
                    "color_id": result.task.color_id,
                    "sort_order": result.task.sort_order,
                    "url": result.task.url,
                    "error": result.error,
                    "attempts": result.attempts,
                }
            )

    def flush(self) -> None:
        """Write failure log to disk."""
        self._path.write_text(json.dumps(self._failures, indent=2))

    @property
    def count(self) -> int:
        return len(self._failures)

    @property
    def path(self) -> Path:
        return self._path


class ImageDownloader:
    """Downloads images sequentially with per-task retries and exponential backoff."""

    def __init__(
        self,
        dest: Path,
        retries: int = 3,
        retry_delay: float = 1.0,
    ) -> None:
        self._dest = dest
        self._dest.mkdir(parents=True, exist_ok=True)
        self._retries = retries
        self._retry_delay = retry_delay
        # impersonate='chrome' is required — Akamai CDN blocks requests by TLS fingerprint
        self._session = requests.Session(impersonate="chrome")

    # Amplience CDN requires a format preset; without it the request hangs.
    _CDN_SUFFIX = "?$n_640w$&wid=513&fit=constrain"

    def _ext(self, resp: requests.Response) -> str:
        ct = resp.headers.get("Content-Type", "")
        if "avif" in ct:
            return ".avif"
        if "webp" in ct:
            return ".webp"
        if "png" in ct:
            return ".png"
        return ".jpg"

    def _attempt(self, task: DownloadTask) -> tuple[bool, str | None, str | None]:
        """Single HTTP fetch + write. Returns (success, local_path, error)."""
        try:
            resp = self._session.get(task.url + self._CDN_SUFFIX, timeout=20)
            if resp.status_code != 200:
                return False, None, f"HTTP {resp.status_code}"
            filename = f"{task.key}{self._ext(resp)}"
            filepath = self._dest / filename
            filepath.write_bytes(resp.content)
            return True, str(filepath), None
        except Exception as exc:
            return False, None, str(exc)

    def download(self, task: DownloadTask) -> DownloadResult:
        """Download with retries. Exponential backoff between attempts."""
        for attempt in range(1, self._retries + 1):
            ok, path, err = self._attempt(task)
            if ok:
                return DownloadResult(task=task, success=True, local_path=path, attempts=attempt)
            if attempt < self._retries:
                time.sleep(self._retry_delay * (2 ** (attempt - 1)))
        return DownloadResult(task=task, success=False, error=err, attempts=self._retries)

    def run(
        self,
        tasks: list[DownloadTask],
        checkpoint: Checkpoint,
        failure_log: FailureLog,
    ) -> tuple[int, int]:
        """Download all tasks, skipping already-done ones. Returns (done, failed)."""
        pending = [t for t in tasks if not checkpoint.is_done(t)]
        skipped = len(tasks) - len(pending)
        if skipped:
            print(f"Skipping {skipped:,} already downloaded (checkpoint)")

        total = len(pending)
        print(f"Images to download: {total:,}")

        done = failed = 0
        start = time.monotonic()

        for task in pending:
            result = self.download(task)
            count = done + failed + 1
            elapsed = time.monotonic() - start
            rate = count / elapsed if elapsed else 1
            eta = (total - count) / rate

            if result.success:
                done += 1
                checkpoint.record(result)
                print(
                    f"  [{count:,}/{total:,}] OK   {result.local_path}"
                    f" — ETA {eta / 60:.1f} min"
                )
            else:
                failed += 1
                failure_log.record(result)
                print(
                    f"  [{count:,}/{total:,}] FAIL [{result.task.product_id[:8]}…]"
                    f"[{result.task.color_id[:8]}…][{result.task.sort_order}]"
                    f" (attempt {result.attempts}): {result.error}"
                    f" — ETA {eta / 60:.1f} min"
                )

        failure_log.flush()
        return done, failed


def _build_tasks(manifest: list[dict]) -> list[DownloadTask]:
    """Flatten the manifest into a list of individual download tasks."""
    return [
        DownloadTask(
            product_id=product["product_id"],
            color_id=variant["color_id"],
            url=img["url"],
            sort_order=img["sort_order"],
        )
        for product in manifest
        for variant in product["color_variants"]
        for img in variant["images"]
    ]


def _apply_to_manifest(
    manifest: list[dict],
    tasks: list[DownloadTask],
    checkpoint: Checkpoint,
) -> None:
    """Write local_path and has_at_least_one_image back into the manifest in-place."""
    paths: dict[tuple[str, str, int], str | None] = {
        (t.product_id, t.color_id, t.sort_order): checkpoint.local_path(t) for t in tasks
    }
    variant_ok: dict[tuple[str, str], bool] = {}
    for t in tasks:
        k = (t.product_id, t.color_id)
        if checkpoint.local_path(t):
            variant_ok[k] = True
        else:
            variant_ok.setdefault(k, False)

    for product in manifest:
        pid = product["product_id"]
        for variant in product["color_variants"]:
            cid = variant["color_id"]
            variant["has_at_least_one_image"] = variant_ok.get((pid, cid), False)
            for img in variant["images"]:
                img["local_path"] = paths.get((pid, cid, img["sort_order"]))


def main() -> None:
    parser = argparse.ArgumentParser(description="Download product images")
    parser.add_argument("--manifest", required=True, help="Path to image_manifest.json")
    parser.add_argument("--dest", required=True, help="Directory to save images into")
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument(
        "--retry-delay", type=float, default=1.0, help="Base retry delay in seconds (doubles each attempt)"
    )
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    manifest = json.loads(manifest_path.read_text())
    tasks = _build_tasks(manifest)
    print(f"Total images in manifest: {len(tasks):,}")

    checkpoint = Checkpoint(manifest_path.parent / "download_checkpoint.json")
    failure_log = FailureLog(manifest_path.parent / "download_failures.json")

    downloader = ImageDownloader(
        dest=Path(args.dest),
        retries=args.retries,
        retry_delay=args.retry_delay,
    )
    out = manifest_path.parent / "image_manifest_downloaded.json"
    done = failed = 0
    try:
        done, failed = downloader.run(tasks, checkpoint, failure_log)
    finally:
        # Always write the manifest so filter_broken_products.py can run
        # even if the script was interrupted (blocked, Ctrl-C, crash).
        _apply_to_manifest(manifest, tasks, checkpoint)
        out.write_text(json.dumps(manifest, indent=2))
        print(f"\nDone: {done:,} downloaded, {failed:,} failed")
        if failed:
            print(f"Failures saved → {failure_log.path}")
        print(f"Updated manifest → {out}")


if __name__ == "__main__":
    main()
