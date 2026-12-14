# Private Range 0.77.0-alpha · Android 102

This signing update keeps the existing application ID, gameplay and High graphics default. It moves the Android build workflow to release APKs. Use android-apk.yml on codex/precision-golf. The old prototype workflow is unrelated.

## Before the first install

Keep v0.76 installed until a permanently signed APK is ready. That version used a temporary debug certificate. Finish active rounds and export history and scorecards before removing it. Uninstalling clears data. CSV exports cannot restore an active round.

## Keeping the key

Download signing/setup.html from the repository and open the downloaded file locally on your laptop. Generate one signing key. Keep two copies of the encrypted JSON backup and store its password separately. Restore the backup to confirm the public fingerprint before installing. Never commit the backup, password or private key. Losing the key prevents future in-place updates.

The unsigned build input is for local signing only. It cannot be installed directly. Optional automated signing requires a repository Actions secret named R10_SIGNING_KEY and the matching 64-character public fingerprint in signing/public-key.sha256. The secret is the tool's base64 PKCS#8 key. Only the public fingerprint goes in Git. Protect release branches and review workflow changes before enabling secrets. Do not replace an existing secret or fingerprint during an update.

## Verification

A disposable RSA key signs two builds of the current source, one with an earlier version code. The Android emulator installs the first, creates an app-private marker, grants camera permission, installs the newer build in place and checks both. No test key or test APK is published. This verifies Android update behavior, not migration of individual saved rounds from v0.76.

Install only the signed Private-Range.apk from a successful build or your local signing tool. Compare the certificate SHA-256 with the first permanent release on every update. If Android refuses an update, keep the installed app and investigate before uninstalling.
