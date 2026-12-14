#!/usr/bin/env python3
"""فحص APK مبدئياً واستخراج معلوماته دون تجاوز حماية التطبيق."""
import argparse
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

def run(args):
    return subprocess.run(args, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, check=False)

def main():
    p = argparse.ArgumentParser(description="فحص APK")
    p.add_argument("apk", help="مسار ملف APK")
    p.add_argument("-o", "--output", default="analysis", help="مجلد النتائج")
    args = p.parse_args()
    apk = Path(args.apk)
    out = Path(args.output)
    if not apk.is_file():
        sys.exit(f"ملف APK غير موجود: {apk}")
    out.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(apk) as z:
        names = z.namelist()
        (out / "apk_entries.txt").write_text("\n".join(names), encoding="utf-8")
        libs = sorted({n.split("/")[1] for n in names
                       if n.startswith("lib/") and len(n.split("/")) > 2})
        (out / "native_abis.txt").write_text(
            "\n".join(libs) if libs else "لم يتم العثور على مكتبات native",
            encoding="utf-8")

    apktool = shutil.which("apktool")
    if apktool:
        r = run([apktool, "d", "-f", "-s", "-o", str(out / "decoded"), str(apk)])
        (out / "apktool_stdout.txt").write_text(r.stdout, encoding="utf-8")
        (out / "apktool_stderr.txt").write_text(r.stderr, encoding="utf-8")
        if r.returncode:
            print("تعذر فك APK بواسطة apktool؛ راجع apktool_stderr.txt")
        else:
            manifest = out / "decoded" / "AndroidManifest.xml"
            if manifest.exists():
                (out / "AndroidManifest.xml").write_text(
                    manifest.read_text(encoding="utf-8", errors="replace"),
                    encoding="utf-8")
    else:
        print("apktool غير مثبت؛ تم استخراج قائمة الملفات وABI فقط.")

    print(f"اكتمل الفحص. النتائج: {out.resolve()}")

if __name__ == "__main__":
    main()
