"""Private Range offline signing. Python 3.10+, cryptography, Android SDK Build Tools."""
import argparse
import base64
import datetime
import getpass
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.serialization import pkcs12


def unlock(backup, password):
    if backup.stat().st_size > 16000:
        raise ValueError('Unexpected backup size')
    record = json.loads(backup.read_text())
    if record.get('format') != 'PrivateRange-v1':
        raise ValueError('Expected Private Range backup')
    salt, iv, data = [base64.b64decode(record[k], validate=True) for k in ('salt', 'iv', 'data')]
    derived = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 600000, 32)
    private = ser.load_der_private_key(AESGCM(derived).decrypt(iv, data, None), None)
    if not isinstance(private, rsa.RSAPrivateKey) or private.key_size != 3072:
        raise ValueError('Unexpected key type or size')
    return private


def certificate(key):
    # Keep this profile identical to sign.sh, including dates and extension.
    cn = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, 'Private Range Android')])
    return (x509.CertificateBuilder().subject_name(cn).issuer_name(cn)
            .public_key(key.public_key()).serial_number(1)
            .not_valid_before(datetime.datetime(2025, 1, 1, tzinfo=datetime.timezone.utc))
            .not_valid_after(datetime.datetime(2075, 1, 1, tzinfo=datetime.timezone.utc))
            .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), False)
            .sign(key, hashes.SHA256()))


def find_tools():
    sdk = os.getenv('ANDROID_HOME') or os.getenv('ANDROID_SDK_ROOT')
    if not sdk and os.name == 'nt':
        sdk = Path(os.environ['LOCALAPPDATA']) / 'Android/Sdk'
    if sdk:
        versions = [v for v in (Path(sdk) / 'build-tools').glob('*') if v.name.replace('.', '').isdigit()]
        if versions:
            tools = max(versions, key=lambda v: tuple(map(int, v.name.split('.'))))
            os.environ['PATH'] = str(tools) + os.pathsep + os.environ['PATH']
    if os.name == 'nt' and not shutil.which('java'):
        java = Path(os.environ['ProgramFiles']) / 'Android/Android Studio/jbr/bin'
        os.environ['PATH'] = str(java) + os.pathsep + os.environ['PATH']
    signer = shutil.which('apksigner')
    if not signer:
        raise ValueError('Install Android SDK Build Tools or set ANDROID_HOME')
    if os.name == 'nt':
        return ['java', '-jar', str(Path(signer).parent / 'lib/apksigner.jar')]
    return [signer]


def sign(bundle, backup, pin, output, password):
    if output.exists():
        raise ValueError('Choose a new output file. Existing APKs are never overwritten.')
    signer = find_tools()
    key = unlock(backup, password)
    spki = key.public_key().public_bytes(ser.Encoding.DER, ser.PublicFormat.SubjectPublicKeyInfo)
    if hashlib.sha256(spki).hexdigest() != pin:
        raise ValueError('Public fingerprint mismatch. Use your original backup.')
    cert = certificate(key)
    digest = cert.fingerprint(hashes.SHA256()).hex()
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        folder = Path(tmp)
        name = 'app-release-unsigned.apk'
        source = folder / name
        with ZipFile(bundle) as z:
            if z.getinfo(name).file_size > 300_000_000 or z.getinfo('SHA256SUMS').file_size > 512:
                raise ValueError('Unexpected build artifact size')
            expected = z.read('SHA256SUMS').decode().strip()
            with z.open(name) as stream, source.open('wb') as dst:
                shutil.copyfileobj(stream, dst)
            if expected != hashlib.sha256(source.read_bytes()).hexdigest() + '  ' + name:
                raise ValueError('Build checksum mismatch')
        with ZipFile(source) as apk:
            if 'assets/three-runtime.js' not in apk.namelist() or b'Garmin R10' not in apk.read('assets/index.html'):
                raise ValueError('Unexpected app assets')
        identity = subprocess.check_output(['aapt2', 'dump', 'badging', str(source)], text=True)
        if not identity.startswith("package: name='com.privategolf.r10range' ") or 'application-debuggable' in identity:
            raise ValueError('Expected a non-debug Private Range release')
        print(identity.splitlines()[0])
        secret = secrets.token_hex(32)
        store = folder / 'temporary.p12'
        store.write_bytes(pkcs12.serialize_key_and_certificates(
            b'range', key, cert, None, ser.BestAvailableEncryption(secret.encode())))
        target = folder / 'signed.apk'
        subprocess.run(signer + ['sign', '--ks', str(store), '--ks-type', 'PKCS12',
                       '--ks-pass', 'stdin', '--v4-signing-enabled', 'false',
                       '--out', str(target), str(source)], input=(secret+'\n').encode(), check=True)
        report = subprocess.check_output(signer + ['verify', '--print-certs-pem', str(target)])
        if report.count(b'BEGIN CERTIFICATE') != 1:
            raise ValueError('Expected exactly one certificate')
        match = x509.load_pem_x509_certificate(report[report.index(b'-----BEGIN CERTIFICATE-----'):])
        if match.fingerprint(hashes.SHA256()).hex() != digest:
            raise ValueError('Signature verification failed')
        with target.open('rb') as signed, output.open('xb') as dst:
            shutil.copyfileobj(signed, dst)
    print('Verified signing certificate SHA-256', digest)
    print('Ready', output)


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('bundle', type=Path, help='Unsigned-build-input.zip from a trusted successful run')
    args.add_argument('backup', type=Path, help='Encrypted PrivateRange JSON backup')
    args.add_argument('fingerprint', help='Original 64-character public fingerprint')
    args.add_argument('--output', type=Path, default=Path('Private-Range.apk'))
    a = args.parse_args()
    sign(a.bundle, a.backup, a.fingerprint, a.output, getpass.getpass('Backup password: '))
