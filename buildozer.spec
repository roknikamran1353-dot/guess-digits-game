[app]
title = Guess Digits V3
package.name = guessdigits
package.domain = org.atash
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,json,wav
version = 3.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1

[android]
android.permissions =
android.api = 35
android.minapi = 21
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.build_tools_version = 35.0.0
