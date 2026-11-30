[app]

title = JobRadar
package.name = jobradar
package.domain = com.oportunidades

source.dir = .
source.include_exts = py,kv,json
version = 1.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 36
android.minapi = 24
android.ndk = 29
android.archs = arm64-v8a, armeabi-v7a

p4a.branch = develop

android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 1
