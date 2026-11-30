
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
android.api = 35
android.minapi = 23

# Aceitar automaticamente as licenças Android
android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 1
