import subprocess
from pathlib import Path
import re

REGEX_PATTERNS = [
    (re.compile(r'\.method\s(public|private|static)\s\b(?!\babstract|native\b)(.*?)loadAd\(.*?\)V'), r'\g<0>\n    return-void'),
    (re.compile(r'\.method\s(public|private|static)\s\b(?!\babstract|native\b)(.*?)loadAd\(.*?\)Z'), r'\g<0>\n    const/4 v0, 0x0\n    return v0'),
    (re.compile(r'invoke.*loadAd\(.*?\)[VZ]'), r'#\g<0>'),
    (re.compile(r'invoke.*gms.*>(loadUrl|loadDataWithBaseURL|requestInterstitialAd|showInterstitial|showVideo|showAd|loadData|onAdClicked|onAdLoaded|isLoading|loadAds|AdLoader|AdRequest|AdListener|AdView).*V'), r'#\g<0>'),
    (re.compile(r'"(http.*|\/\/.*)(61\.145\.124\.238|\-ads\.|\.ad\.|\.ads\.|\.analytics\.localytics\.com|\.mobfox\.com|\.mp\.mydas\.mobi|\.plus1\.wapstart\.ru|\.scorecardresearch\.com|\.startappservice\.com|\/ad\.|\/ads|ad\-mail|ad\.*\_logging|ad\.api\.kaffnet\.com|adc3\-launch|adcolony|adinformation|adkmob|admax|admob|admost|adsafeprotected|adservice|adtag|advert|adwhirl|adz\.wattpad\.com|alta\.eqmob\.com|amazon\-*ads|amazon\.*ads|amobee|analytics|applovin|applvn|appnext|appodeal|appsdt|appsflyer|burstly|cauly|cloudfront|com\.google\.android\.gms\.ads\.identifier\.service\.START|crashlytics|crispwireless|doubleclick|dsp\.batmobil\.net|duapps|dummy|flurry|gad|getads|google\.com\/dfp|googleAds|googleads|googleapis\.*\.ad\-*|googlesyndication|googletagmanager|greystripe|gstatic|inmobi|inneractive|jumptag|live\.chartboost\.com|madnet|millennialmedia|moatads|mopub|native\_ads|pagead|pubnative|smaato|supersonicads|tapas|tapjoy|unityads|vungle|zucks).*"'), r'"="'),
]

def run_cmd(cmd):
    print(f'実行: {cmd}')
    subprocess.run(cmd, shell=True, check=True)

def decompile_apk(apk_file: Path, output_dir: Path):
    if not output_dir.exists():
        output_dir.mkdir()
    run_cmd(f'apktool d {apk_file} -o {output_dir} -f')

def search_and_replace(output_dir: Path):
    for smali in output_dir.rglob('*.smali'):
        with smali.open(encoding='utf-8') as f:
            content = f.read()
        original = content
        for regex, repl in REGEX_PATTERNS:
            content = regex.sub(repl, content)
        if content != original:
            with smali.open('w', encoding='utf-8') as f:
                f.write(content)
            print(f'書き換え: {smali}')

def recompile_apk(output_dir: Path, modified_apk: Path):
    run_cmd(f'apktool b {output_dir} -o {modified_apk}')

def sign_apk(modified_apk: Path, signed_apk: Path, keystore: Path, keystore_alias: str, keystore_pass: str, key_pass: str):
    run_cmd(
        f'apksigner sign --ks {keystore} --ks-key-alias {keystore_alias} '
        f'--ks-pass pass:{keystore_pass} --key-pass pass:{key_pass} '
        f'--in {modified_apk} --out {signed_apk}'
    )
    modified_apk.unlink()

def remove_ads_from_apk(
    apk_file: Path,
    output_dir: Path,
    modified_apk: Path,
    signed_apk: Path,
    keystore: Path,
    keystore_alias: str,
    keystore_pass: str,
    key_pass: str
):
    decompile_apk(apk_file, output_dir)
    search_and_replace(output_dir)
    recompile_apk(output_dir, modified_apk)
    sign_apk(modified_apk, signed_apk, keystore, keystore_alias, keystore_pass, key_pass)
    print(f'完了: {signed_apk}')