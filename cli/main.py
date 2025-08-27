from pathlib import Path
import sys
from core.lib import remove_ads_from_apk

if __name__ == "__main__":
    apk_path = Path(sys.argv[1])
    remove_ads_from_apk(
        apk_file=apk_path,
        output_dir=Path('directory'),
        modified_apk=Path('modified.apk'),
        signed_apk=Path('modified_signed.apk'),
        keystore=Path('misfitsdev.jks'),
        keystore_alias='misfitsdev',
        keystore_pass='misfitsdev',
        key_pass='misfits'
    )