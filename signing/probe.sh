#!/usr/bin/env bash
# Run only on a fresh CI emulator. Never deliver either test APK.
set -euo pipefail
umask 077
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
tools="$ANDROID_HOME/build-tools/$(ls "$ANDROID_HOME/build-tools" | sort -V | tail -1)"
export PATH="$tools:$PATH"
make_key(){
  openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 2>/dev/null |
    openssl pkcs8 -topk8 -nocrypt -outform DER > "$scratch/$1"
}
make_key original
make_key wrong
openssl pkey -inform DER -in "$scratch/original" -pubout -outform DER |
  sha256sum | cut -d' ' -f1 > "$scratch/pin"
sign(){
  base64 -w0 "$scratch/$1" | bash signing/sign.sh "$2" "$scratch/$3.apk" "$scratch/pin"
}
latest=r10-build/candidate/app-release-unsigned.apk
if sign wrong "$latest" rejected; then echo 'Incorrect key was accepted'; exit 1; fi
test ! -e "$scratch/rejected.apk"
sign original r10-build/probe.apk first
sign original "$latest" next
for file in first next; do
  apksigner verify --print-certs-pem "$scratch/$file.apk" | sed -n '/BEGIN CERTIFICATE/,/END CERTIFICATE/p' > "$scratch/$file.cert"
  aapt dump badging "$scratch/$file.apk" > "$scratch/$file.info"
  grep "^package: name='com.privategolf.r10range'" "$scratch/$file.info"
done
cmp "$scratch/first.cert" "$scratch/next.cert"
id=com.privategolf.r10range
adb install "$scratch/first.apk"
adb shell pm grant "$id" android.permission.CAMERA
adb shell dumpsys package "$id" > "$scratch/pre"
grep 'android.permission.CAMERA: granted=true' "$scratch/pre"
# The AOSP emulator supports root. A file in private storage tests data
# retention without giving the production manifest any debug permissions.
adb root
adb wait-for-device
marker="/data/user/0/$id/upgrade-probe"
adb shell "echo retained > $marker"
adb install -r "$scratch/next.apk"
adb shell dumpsys package "$id" > "$scratch/post"
grep 'android.permission.CAMERA: granted=true' "$scratch/post"
grep "versionCode=$(sed -n "s/^package: .*versionCode='\([0-9]*\)'.*/\1/p" "$scratch/next.info") " "$scratch/post"
adb shell "cat $marker" | grep retained
echo 'PASS Android replaced older release and kept app-private data and camera grant'
