"""Download and verify the pinned European Commission JRC UCDB archive."""

from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile


FILENAME = "GHS_UCDB_GLOBE_R2024A_V1_2.zip"
URL = (
    "https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/"
    f"GHS_UCDB_GLOBE_R2024A/GHS_UCDB_GLOBE_R2024A/V1-2/{FILENAME}"
)
DESTINATION = Path(__file__).resolve().parents[1] / "data" / "raw" / FILENAME


def verify_archive(path: Path) -> None:
    """Check the ZIP directory and each member's checksum."""
    with ZipFile(path) as archive:
        if not archive.namelist():
            raise BadZipFile("Empty archive")
        bad_member = archive.testzip()
        if bad_member is not None:
            raise BadZipFile(f"Checksum failed for {bad_member}")


def main() -> None:
    """Save the archive only after the download passes ZIP validation."""
    if DESTINATION.exists():
        verify_archive(DESTINATION)
        print(f"Verified existing archive: {DESTINATION}")
        return

    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {FILENAME} from JRC", flush=True)
    with TemporaryDirectory(dir=DESTINATION.parent) as temporary:
        path = Path(temporary) / FILENAME
        with urlopen(URL, timeout=60) as response, path.open("wb") as output:
            copyfileobj(response, output, length=1024 * 1024)
        verify_archive(path)
        path.replace(DESTINATION)
    print(f"Downloaded and verified: {DESTINATION}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, BadZipFile) as error:
        raise SystemExit(f"UCDB download failed: {error}") from error
