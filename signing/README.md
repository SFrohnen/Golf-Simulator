# Private Range signing

## Option 1 — keep the key on your computer

Use a trusted computer. All key generation and signing can run offline. The cloud workspace and GitHub only need the public source code and unsigned build.

1. Download [setup.html](https://raw.githubusercontent.com/SFrohnen/Golf-Simulator/codex/precision-golf/signing/setup.html) using Save As. Open the saved file in Chrome or Edge. Generate the key once. Save the 64-character public fingerprint, keep the encrypted JSON in two secure locations, and store the password separately. Confirm that restoring the JSON shows the same fingerprint. Skip the optional GitHub section.
2. Install Python 3.10 or newer, Android Studio with SDK Build Tools 35 or newer and Java 17 or newer. The default Windows Android Studio paths are detected. Otherwise set ANDROID_HOME and put Java on PATH. On Windows run `py -m pip install cryptography` once. On macOS or Linux use a Python virtual environment with `python -m pip install cryptography`.
3. Download [local.py](https://raw.githubusercontent.com/SFrohnen/Golf-Simulator/codex/precision-golf/signing/local.py) and the **Unsigned-build-input** ZIP from a successful run of **android-apk.yml**. Check the source commit first. Only sign a build you trust. Keep the ZIP intact. Its checksum detects corruption but cannot authenticate the publisher.
4. In a terminal in the downloads folder run the command below with your actual backup name, original fingerprint and a fresh output name. On macOS or Linux replace `py` with `python`. Enter the password when prompted. Avoid putting the password on the command line.

```text
py local.py Unsigned-build-input.zip PrivateRange-xxxxxxxxxxxx.json YOUR_PUBLIC_FINGERPRINT --output Private-Range-077.apk
```

Record the certificate SHA-256 printed on the first successful signing. This differs from the public key fingerprint. Check both every time. Transfer only the signed APK to the phone. For later versions repeat steps 3 and 4 with the same backup. Never uninstall an existing permanent release to resolve a mismatch.

## Option 2 — automatic signing on GitHub

The optional setup section copies the raw key to the clipboard. Use it only to add the repository Actions secret R10_SIGNING_KEY. Save the public fingerprint alone in signing/public-key.sha256 on the release branch. Protect workflow edits and restrict write access first. Anyone able to run untrusted workflow changes with access to Actions secrets could misuse the signing key. Never send the secret through chat, issues, logs or Git.

The signing job runs on a separate runner after tests. Missing enrollment skips automatic signing. An enrolled build fails if its key is missing or different. Only Private-Range.apk from R10-Private-Range-APK is installable.

## Switching from v0.76

The first permanent build uses a different signing identity from v0.76. Wait until the signed APK is ready, finish any active round, and export both CSV files before uninstalling v0.76. This clears local app data. CSVs are records only. Subsequent in-place updates require the same package, signing certificate and a nondecreasing version code.
