#!/usr/bin/env python3
"""Generate the platform projects and connect the published native dependencies."""

import argparse
from pathlib import Path
import plistlib
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent


def run(*command):
    subprocess.run(command, cwd=ROOT, check=True)


def insert_once(path, anchor, text):
    source = path.read_text()
    if text in source:
        return
    if source.count(anchor) != 1:
        raise SystemExit(f"Unexpected Flutter template in {path}. Expected {anchor!r}.")
    path.write_text(source.replace(anchor, anchor + text))


def android():
    run("bash", "../scripts/install-android-sdk.sh")
    project = ROOT / "android"
    insert_once(
        project / "build.gradle.kts",
        "allprojects {\n    repositories {",
        """
        maven {
            url = rootProject.file("../../.inttegro/android/0.5.1/inttegro-maven").toURI()
            content { includeGroup("com.inttegro") }
        }""",
    )
    gradle = project / "app/build.gradle.kts"
    source = gradle.read_text()
    for setting, minimum in (("minSdk", 26), ("compileSdk", 37)):
        value = f"{setting} = flutter.{setting}Version"
        replacement = f"{setting} = maxOf({minimum}, flutter.{setting}Version)"
        if value not in source and replacement not in source:
            raise SystemExit(f"Unexpected {setting} in {gradle}")
        source = source.replace(value, replacement)
    gradle.write_text(source)
    # The Android emulator reaches the local Next.js server over HTTP in debug builds.
    insert_once(
        project / "app/src/debug/AndroidManifest.xml",
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">',
        '\n    <application android:usesCleartextTraffic="true" />',
    )


def ios():
    project = ROOT / "ios"
    xcode = project / "Runner.xcodeproj/project.pbxproj"
    xcode.write_text(re.sub(
        r"IPHONEOS_DEPLOYMENT_TARGET = [0-9.]+;",
        "IPHONEOS_DEPLOYMENT_TARGET = 16.0;",
        xcode.read_text(),
    ))
    podfile = project / "Podfile"
    if not podfile.exists():
        flutter = Path(shutil.which("flutter")).resolve().parents[1]
        shutil.copyfile(flutter / "packages/flutter_tools/templates/cocoapods/Podfile-ios", podfile)
    source = re.sub(r"(?m)^#? *platform :ios, .*", "platform :ios, '16.0'", podfile.read_text())
    source = re.sub(r"(?m)^  use_frameworks!$", "  use_frameworks! :linkage => :static", source)
    podfile.write_text(source)
    insert_once(
        podfile,
        "target 'Runner' do",
        "\n  pod 'Inttegro', :git => 'https://github.com/inttegro/inttegro-sdk-ios.git', :tag => 'v0.5.1'",
    )
    info = project / "Runner/Info.plist"
    metadata = plistlib.loads(info.read_bytes())
    schemes = metadata.setdefault("CFBundleURLTypes", [])
    callbacks = {"CFBundleURLSchemes": ["inttegro-demo", "inttegro-$(PRODUCT_BUNDLE_IDENTIFIER:lower)"]}
    if callbacks not in schemes:
        schemes.append(callbacks)
    metadata.setdefault("NSAppTransportSecurity", {})["NSAllowsLocalNetworking"] = True
    info.write_bytes(plistlib.dumps(metadata, sort_keys=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=["android", "ios", "both"], default="both", nargs="?")
    platform = parser.parse_args().platform
    targets = ["android", "ios"] if platform == "both" else [platform]
    missing = [target for target in targets if not (ROOT / target).is_dir()]
    if missing:
        run("flutter", "create", "--platforms=" + ",".join(missing), "--no-pub", "--empty",
            "--project-name", "inttegro_demo_flutter", "--org", "com.inttegro.demo", ".")
    if "android" in targets:
        android()
    if "ios" in targets:
        ios()
    run("flutter", "pub", "get")
