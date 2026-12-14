#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "الاستخدام: $0 <مجلد-apktool> <مسار-apk-الناتج>"
  exit 2
fi

PROJECT_DIR="$1"
OUTPUT_APK="$2"
APKTOOL_BIN="${APKTOOL:-apktool}"
APKSIGNER_BIN="${APKSIGNER:-apksigner}"
KEYSTORE="${KEYSTORE:-debug.keystore}"
ALIAS="${KEY_ALIAS:-nexorahmad}"

command -v "$APKTOOL_BIN" >/dev/null || { echo "apktool غير موجود"; exit 1; }
command -v "$APKSIGNER_BIN" >/dev/null || { echo "apksigner غير موجود"; exit 1; }
command -v keytool >/dev/null || { echo "keytool غير موجود"; exit 1; }
[[ -d "$PROJECT_DIR" ]] || { echo "مجلد المشروع غير موجود"; exit 1; }

mkdir -p "$(dirname "$OUTPUT_APK")"
"$APKTOOL_BIN" b "$PROJECT_DIR" -o "$OUTPUT_APK"

if [[ ! -f "$KEYSTORE" ]]; then
  keytool -genkeypair -v -keystore "$KEYSTORE" -alias "$ALIAS" \
    -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=Local Test,O=NEXORAHMAD,C=YE" \
    -storepass android -keypass android
fi

"$APKSIGNER_BIN" sign --ks "$KEYSTORE" --ks-key-alias "$ALIAS" \
  --ks-pass pass:android --key-pass pass:android "$OUTPUT_APK"
"$APKSIGNER_BIN" verify --verbose "$OUTPUT_APK"
echo "تم البناء والتوقيع: $OUTPUT_APK"
echo "مفتاح الاختبار محلي فقط؛ لا تستخدمه كتوقيع إصدار إنتاج."
