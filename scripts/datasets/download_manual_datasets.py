"""Download and prepare external manual datasets for ManualAI.

Supported datasets:

- PM209 / MPMQA
  209 product manuals and associated metadata/QA resources.
- TechManualQA-700
  700 validated QA pairs based on 20 technical manuals.

The script deliberately keeps raw datasets separate from the PDFs that
ManualAI can ingest.

Usage:

    python scripts/datasets/download_manual_datasets.py --dataset pm209
    python scripts/datasets/download_manual_datasets.py --dataset techmanualqa
    python scripts/datasets/download_manual_datasets.py --dataset all

Optional:

    --force
        Re-download archives even when they already exist.

    --keep-archives
        Keep downloaded ZIP files after extraction.

    --limit <n>
        For PM209, optionally stop after extracting the first N PDF files.
        This is useful for development and testing.

Examples:

    python scripts/datasets/download_manual_datasets.py --dataset pm209 --limit 5

    python scripts/datasets/download_manual_datasets.py --dataset all
"""

from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path
from typing import Iterable

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_ROOT = PROJECT_ROOT / "data"
MANUALS_ROOT = DATA_ROOT / "manuals"
DATASETS_ROOT = DATA_ROOT / "datasets"

PM209_MANUALS_ROOT = MANUALS_ROOT / "pm209"
PM209_DATASET_ROOT = DATASETS_ROOT / "pm209"

TECHMANUALQA_DATASET_ROOT = DATASETS_ROOT / "techmanualqa"

# Official PM209 source documented by the MPMQA repository.
PM209_DOWNLOAD_URL = (
    "https://drive.google.com/uc"
    "?export=download"
    "&id=1K6BPBYdTwKgA1OkNt_BUqVJAn3RDy59B"
)

# Official Zenodo record for TechManualQA-700.
TECHMANUALQA_DOWNLOAD_URL = (
    "https://zenodo.org/records/17410809/files/TechManualQA_700.zip"
    "?download=1"
)

PM209_ARCHIVE = PM209_DATASET_ROOT / "PM209.zip"
TECHMANUALQA_ARCHIVE = TECHMANUALQA_DATASET_ROOT / "TechManualQA_700.zip"

DEFAULT_CHUNK_SIZE = 1024 * 1024


class DatasetDownloadError(RuntimeError):
    """Raised when downloading or preparing a dataset fails."""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download ManualAI evaluation/manual datasets."
    )

    parser.add_argument(
        "--dataset",
        choices=("pm209", "techmanualqa", "all"),
        required=True,
        help="Dataset to download and prepare.",
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download archives even if they already exist.",
    )

    parser.add_argument(
        "--keep-archives",
        action="store_true",
        help="Keep ZIP archives after successful extraction.",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help=(
            "For PM209 only, limit the number of extracted PDF manuals. "
            "Useful for development/testing."
        ),
    )

    return parser.parse_args()


def ensure_directories() -> None:
    """Create the expected dataset directories."""
    for path in (
        MANUALS_ROOT,
        DATASETS_ROOT,
        PM209_MANUALS_ROOT,
        PM209_DATASET_ROOT,
        TECHMANUALQA_DATASET_ROOT,
    ):
        path.mkdir(parents=True, exist_ok=True)


def download_file(
    url: str,
    destination: Path,
    *,
    force: bool,
) -> None:
    """Download a file with basic progress reporting."""
    if destination.exists() and not force:
        print(f"[skip] Archive already exists: {destination}")
        return

    destination.parent.mkdir(parents=True, exist_ok=True)

    temporary_destination = destination.with_suffix(
        destination.suffix + ".part"
    )

    if temporary_destination.exists():
        temporary_destination.unlink()

    print(f"[download] {url}")
    print(f"[target]   {destination}")

    try:
        with urllib.request.urlopen(url) as response, temporary_destination.open(
            "wb"
        ) as output:
            total_size_header = response.headers.get("Content-Length")
            total_size = (
                int(total_size_header)
                if total_size_header and total_size_header.isdigit()
                else None
            )

            downloaded = 0

            while True:
                chunk = response.read(DEFAULT_CHUNK_SIZE)

                if not chunk:
                    break

                output.write(chunk)
                downloaded += len(chunk)

                if total_size:
                    percentage = downloaded / total_size * 100
                    print(
                        f"\r[progress] {downloaded / 1024 / 1024:.1f} MB "
                        f"/ {total_size / 1024 / 1024:.1f} MB "
                        f"({percentage:.1f}%)",
                        end="",
                        flush=True,
                    )
                else:
                    print(
                        f"\r[progress] {downloaded / 1024 / 1024:.1f} MB",
                        end="",
                        flush=True,
                    )

        print()

        temporary_destination.replace(destination)

    except Exception as exc:
        if temporary_destination.exists():
            temporary_destination.unlink()

        raise DatasetDownloadError(
            f"Failed to download {url}: {exc}"
        ) from exc


def sha256_file(path: Path) -> str:
    """Calculate SHA-256 for a file."""
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(DEFAULT_CHUNK_SIZE), b""):
            digest.update(chunk)

    return digest.hexdigest()


def validate_zip(path: Path) -> bool:
    """Return True when the file is a readable ZIP archive."""

    if not path.exists():
        return False

    if not path.is_file():
        return False

    try:
        with zipfile.ZipFile(path, "r") as archive:
            return archive.testzip() is None
    except (zipfile.BadZipFile, OSError, EOFError):
        return False


def safe_extract_zip(
    archive_path: Path,
    destination: Path,
) -> list[Path]:
    """Extract a ZIP archive while protecting against path traversal."""
    destination = destination.resolve()
    extracted: list[Path] = []

    with zipfile.ZipFile(archive_path) as archive:
        for member in archive.infolist():
            target_path = (destination / member.filename).resolve()

            try:
                target_path.relative_to(destination)
            except ValueError as exc:
                raise DatasetDownloadError(
                    f"Unsafe archive path detected: {member.filename}"
                ) from exc

            archive.extract(member, destination)
            extracted.append(target_path)

    return extracted


def find_pdf_files(root: Path) -> list[Path]:
    """Return PDF files below a directory."""
    return sorted(
        (
            path
            for path in root.rglob("*")
            if path.is_file() and path.suffix.lower() == ".pdf"
        ),
        key=lambda path: path.as_posix().lower(),
    )


def normalize_filename(name: str) -> str:
    """Make an extracted filename safe and filesystem-friendly."""
    name = re.sub(r"[^\w\s().-]", "_", name, flags=re.UNICODE)
    name = re.sub(r"\s+", "_", name).strip("_")

    return name or "manual.pdf"


def copy_pm209_manuals(
    extracted_root: Path,
    *,
    limit: int | None,
) -> int:
    """Copy PM209 PDFs into ManualAI's manual library."""
    pdf_files = find_pdf_files(extracted_root)

    if not pdf_files:
        raise DatasetDownloadError(
            "PM209 archive was extracted successfully, but no PDF files "
            "were found."
        )

    if limit is not None:
        if limit <= 0:
            raise DatasetDownloadError(
                "--limit must be greater than zero."
            )

        pdf_files = pdf_files[:limit]

    copied = 0

    PM209_MANUALS_ROOT.mkdir(parents=True, exist_ok=True)

    for index, source in enumerate(pdf_files, start=1):
        safe_name = normalize_filename(source.name)

        destination = PM209_MANUALS_ROOT / safe_name

        if destination.exists():
            destination = (
                PM209_MANUALS_ROOT
                / f"{index:03d}_{safe_name}"
            )

        shutil.copy2(source, destination)
        copied += 1

        print(f"[manual] {copied}: {destination.name}")

    return copied

def format_size(size_bytes: int) -> str:
    """Format a byte count as a human-readable size."""

    size = float(size_bytes)
    units = ["B", "KB", "MB", "GB", "TB"]

    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f} {unit}"

        size /= 1024

    return f"{size_bytes} B"

def prepare_pm209(
    destination: Path,
    force: bool = False,
    limit: int | None = None,
) -> None:
    """Download, extract, and validate the PM209 / MPMQA dataset."""

    print()
    print("=" * 72)
    print("Preparing PM209 / MPMQA")
    print("=" * 72)

    archive_path = destination / "PM209.zip"
    raw_dir = destination / "raw"
    extracted_dir = raw_dir / "PM209"

    destination.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Download
    # ------------------------------------------------------------------

    download_pm209_from_google_drive(
        destination=archive_path,
        force=force,
    )

    # ------------------------------------------------------------------
    # Extract
    # ------------------------------------------------------------------

    if extracted_dir.exists() and force:
        print(f"[clean] Removing existing PM209 extraction: {raw_dir}")
        shutil.rmtree(raw_dir)

    if extracted_dir.exists() and not force:
        print(f"[skip] PM209 already extracted: {extracted_dir}")
    else:
        print(f"[check] Validating PM209 archive...")
        if not validate_zip(archive_path):
            raise RuntimeError(
                f"PM209 archive is not a valid ZIP file: {archive_path}"
            )

        print(f"[extract] {archive_path}")

        raw_dir.mkdir(parents=True, exist_ok=True)

        safe_extract_zip(
            archive_path,
            raw_dir,
        )

    # ------------------------------------------------------------------
    # Validate dataset structure
    # ------------------------------------------------------------------

    if not extracted_dir.exists():
        raise RuntimeError(
            "PM209 archive was extracted, but the expected dataset directory "
            f"was not found: {extracted_dir}"
        )

    data_dir = extracted_dir / "data"
    images_dir = extracted_dir / "images"

    train_file = data_dir / "train.jsonl"
    val_file = data_dir / "val.jsonl"
    test_file = data_dir / "test.jsonl"

    required_files = [
        train_file,
        val_file,
        test_file,
    ]

    missing_files = [
        str(path)
        for path in required_files
        if not path.exists()
    ]

    if missing_files:
        raise RuntimeError(
            "PM209 extraction completed, but required dataset files "
            "are missing:\n"
            + "\n".join(f"  - {path}" for path in missing_files)
        )

    if not images_dir.exists():
        raise RuntimeError(
            "PM209 extraction completed, but the images directory "
            f"was not found: {images_dir}"
        )

    # ------------------------------------------------------------------
    # Dataset statistics
    # ------------------------------------------------------------------

    print()
    print("[dataset] PM209 structure validated.")

    image_files = list(images_dir.rglob("*.jpg"))

    print(f"[dataset] JPG images:       {len(image_files):,}")
    print(f"[dataset] Train JSONL:       {format_size(train_file.stat().st_size)}")
    print(f"[dataset] Validation JSONL:  {format_size(val_file.stat().st_size)}")
    print(f"[dataset] Test JSONL:        {format_size(test_file.stat().st_size)}")

    manual_directories = [
        path
        for path in images_dir.iterdir()
        if path.is_dir()
    ]

    print(f"[dataset] Manual directories: {len(manual_directories):,}")

    # ------------------------------------------------------------------
    # Optional limit
    # ------------------------------------------------------------------

    if limit is not None:
        print()
        print(
            f"[limit] Requested manual limit: {limit}"
        )
        print(
            "[limit] PM209 raw data has been preserved unchanged. "
            "The limit does not delete or modify the dataset."
        )

        selected_manuals = manual_directories[:limit]

        print(
            f"[limit] Selected manuals available for future import: "
            f"{len(selected_manuals):,}"
        )

        for manual in selected_manuals:
            print(f"         - {manual.name}")

    # ------------------------------------------------------------------
    # Write manifest
    # ------------------------------------------------------------------

    manifest = {
        "dataset": "PM209",
        "name": "MPMQA",
        "source": "PM209 / MPMQA",
        "format": "image_based_multimodal_qa",
        "raw_directory": str(extracted_dir),
        "data_directory": str(data_dir),
        "images_directory": str(images_dir),
        "splits": {
            "train": str(train_file),
            "validation": str(val_file),
            "test": str(test_file),
        },
        "statistics": {
            "jpg_images": len(image_files),
            "manual_directories": len(manual_directories),
        },
    }

    if limit is not None:
        manifest["selection"] = {
            "limit": limit,
            "manuals": [
                manual.name
                for manual in manual_directories[:limit]
            ],
        }

    manifest_path = destination / "manifest.json"

    manifest_path.write_text(
        json.dumps(
            manifest,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print()
    print(f"[manifest] {manifest_path}")
    print()
    print("[success] PM209 is ready.")
    print(
        "[info] PM209 is an image-based multimodal QA dataset. "
        "No PDF files are expected."
    )


def prepare_techmanualqa(force: bool, keep_archives: bool) -> None:
    """Download and prepare TechManualQA-700."""
    print()
    print("=" * 72)
    print("Preparing TechManualQA-700")
    print("=" * 72)

    TECHMANUALQA_DATASET_ROOT.mkdir(parents=True, exist_ok=True)

    download_file(
        TECHMANUALQA_DOWNLOAD_URL,
        TECHMANUALQA_ARCHIVE,
        force=force,
    )

    print("[check] Validating TechManualQA archive...")
    validate_zip(TECHMANUALQA_ARCHIVE)

    extraction_root = TECHMANUALQA_DATASET_ROOT / "raw"

    if extraction_root.exists() and force:
        shutil.rmtree(extraction_root)

    extraction_root.mkdir(parents=True, exist_ok=True)

    print(f"[extract] {TECHMANUALQA_ARCHIVE}")
    safe_extract_zip(TECHMANUALQA_ARCHIVE, extraction_root)

    manifest = TECHMANUALQA_DATASET_ROOT / "DOWNLOAD_INFO.txt"

    manifest.write_text(
        "\n".join(
            [
                "Dataset: TechManualQA-700",
                "Source: https://zenodo.org/records/17410809",
                "DOI: 10.5281/zenodo.17410809",
                f"Archive: {TECHMANUALQA_ARCHIVE.name}",
                f"SHA256: {sha256_file(TECHMANUALQA_ARCHIVE)}",
                "",
            ]
        ),
        encoding="utf-8",
    )

    print(
        "[done] TechManualQA-700 available in: "
        f"{TECHMANUALQA_DATASET_ROOT}"
    )

    if not keep_archives:
        TECHMANUALQA_ARCHIVE.unlink()
        print("[cleanup] Removed downloaded ZIP archive.")

def download_pm209_from_google_drive(
    destination: Path,
    force: bool = False,
) -> None:
    """Download the PM209 archive from the official Google Drive file."""

    file_id = "1K6BPBYdTwKgA1OkNt_BUqVJAn3RDy59B"

    print("[download] PM209 from Google Drive...")
    print(f"[target]   {destination}")

    destination.parent.mkdir(parents=True, exist_ok=True)

    # Check whether an existing archive is usable.
    if destination.exists() and not force:
        if validate_zip(destination):
            print("[skip] Archive already exists and is valid.")
            return

        print("[warn] Existing archive is not a valid ZIP. Removing it...")
        destination.unlink()

    # --force means start from a clean download.
    if destination.exists():
        destination.unlink()

    try:
        import gdown
    except ImportError as exc:
        raise RuntimeError(
            "gdown is not installed. Install it with:\n"
            "python -m pip install gdown"
        ) from exc

    try:
        result = gdown.download(
            id=file_id,
            output=str(destination),
            quiet=False,
        )

        if result is None:
            raise RuntimeError(
                "gdown did not return a downloaded file."
            )

    except Exception as exc:
        raise RuntimeError(
            f"Failed to download PM209 through gdown: {exc}"
        ) from exc

    # Validate immediately after downloading.
    print("[check] Validating PM209 archive...")

    if not validate_zip(destination):
        invalid_destination = destination.with_suffix(".invalid")

        try:
            if invalid_destination.exists():
                invalid_destination.unlink()

            destination.rename(invalid_destination)
        except OSError:
            pass

        raise RuntimeError(
            "gdown completed, but the downloaded PM209 file "
            "is not a valid ZIP archive.\n"
            "This usually means Google Drive returned an HTML "
            "or access page instead of the dataset archive."
        )

    print("[success] PM209 archive downloaded and validated.")

def main() -> int:
    args = parse_args()

    ensure_directories()

    try:
        if args.dataset in {"pm209", "all"}:
            prepare_pm209(
                destination=PM209_DATASET_ROOT,
                limit=args.limit,
                force=args.force,
            )

        if args.dataset in {"techmanualqa", "all"}:
            prepare_techmanualqa(
                force=args.force,
                keep_archives=args.keep_archives,
            )

    except DatasetDownloadError as exc:
        print()
        print(f"[error] {exc}", file=sys.stderr)
        return 1

    print()
    print("=" * 72)
    print("Dataset preparation complete")
    print("=" * 72)
    print()
    print("Manual PDFs:")
    print(f"  {MANUALS_ROOT}")
    print()
    print("Evaluation datasets:")
    print(f"  {DATASETS_ROOT}")
    print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())