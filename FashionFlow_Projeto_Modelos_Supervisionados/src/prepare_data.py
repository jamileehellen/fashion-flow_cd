"""Extract only the selected France sample from the user's source archive.

Usage: python src/prepare_data.py "C:/path/to/shein-dataset-main.zip"
The source dataset must not be republished or redistributed.
"""
from pathlib import Path
import argparse
import zipfile

MEMBER = 'shein-dataset-main/data/shein_fr_sample_10k_2026-11-10.csv'
ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'data' / 'raw' / Path(MEMBER).name

parser = argparse.ArgumentParser(description='Extract the French SHEIN sample for local coursework.')
parser.add_argument('archive', type=Path, help='Path to the original shein-dataset-main.zip')
args = parser.parse_args()
if not args.archive.is_file():
    raise FileNotFoundError(f'Archive not found: {args.archive}')
with zipfile.ZipFile(args.archive) as archive:
    if MEMBER not in archive.namelist():
        raise FileNotFoundError(f'{MEMBER} is not present in {args.archive}')
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    with archive.open(MEMBER) as source, TARGET.open('wb') as target:
        while chunk := source.read(1024 * 1024):
            target.write(chunk)
print(f'Extracted locally: {TARGET}')
print('Use only for evaluation/research with attribution; do not resell or redistribute the raw dataset.')
