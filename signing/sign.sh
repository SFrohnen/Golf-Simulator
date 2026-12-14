#!/usr/bin/env bash
# Read a single base64 DER PKCS#8 private key on stdin. Never print it.
set -euo pipefail
umask 077
test "$#" = 3 || { echo "Usage: sign.sh unsigned.apk output.apk public-key.sha256" >&2; exit 2; }
src=$(realpath "$1")
dest=$(realpath -m "$2")
test -s "$src" && test ! -e "$dest" || exit 2
pin=$(cat "$3")
[[ $pin =~ ^[0-9a-f]{64}$ ]] || { echo 'Missing or invalid public key pin' >&2; exit 1; }
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
cd "$scratch"
base64 --decode > key.der
openssl rsa -inform DER -in key.der -check -out key.pem >/dev/null 2>&1
openssl pkey -in key.pem -pubout -outform DER -out public.der
actual=$(sha256sum public.der | cut -d' ' -f1)
test "$actual" = "$pin" || { echo "Signing identity mismatch. Restore the original key." >&2; exit 1; }
# Fixed certificate profile. RSA PKCS#1 v1.5 signatures are deterministic.
# Retain the exact certificate across builds including validity and serial.
openssl req -new -sha256 -key key.pem -subj '/CN=Private Range Android' -out request
touch index
echo 01 > serial
cat >ca.cnf <<'CA'
[ca]
default_ca = signer
[signer]
database = index
new_certs_dir = .
serial = serial
default_md = sha256
policy = name
x509_extensions = profile
[profile]
subjectKeyIdentifier = hash
[name]
commonName = supplied
CA
openssl ca -batch -selfsign -keyfile key.pem -config ca.cnf -in request -out cert.pem \
  -notext -startdate 20250101000000Z -enddate 20750101000000Z >/dev/null
openssl x509 -in cert.pem -outform DER -out cert.der
cert=$(sha256sum cert.der | cut -d' ' -f1)
if [[ -n ${CERT_PIN:-} && $cert != "$CERT_PIN" ]]; then
  echo 'Signing certificate changed. Refusing to publish.' >&2
  exit 1
fi
apksigner sign --key key.der --cert cert.der --v4-signing-enabled false --out signed.apk "$src"
apksigner verify --verbose signed.apk
# Compare the actual certificate bytes. Build Tools releases use different
# human-readable labels and spacing in --print-certs output.
apksigner verify --print-certs-pem signed.apk > verify.txt
test "$(grep -c 'BEGIN CERTIFICATE' verify.txt)" = 1
sed -n '/BEGIN CERTIFICATE/,/END CERTIFICATE/p' verify.txt |
  openssl x509 -outform DER -out verified.der
cmp cert.der verified.der
echo "Verified certificate SHA-256 $cert"
mv signed.apk "$dest"
