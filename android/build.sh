#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${BT:?Android Build Tools 35}" "${JAR:?android.jar API 35}" "${ECJ:?ecj.jar}"
D=$(mktemp -d)
mkdir "$D/assets" "$D/classes"
(cd ../municipal-server && python goussainville.py "$D/assets")
printf 'let city=' > "$D/assets/data.js"
cat "$D/assets/95280.json" >> "$D/assets/data.js"
mv "$D/assets/95280.json" "$D/"
cp index.html "$D/assets/"
"$BT/aapt" package -f -m -J "$D" -M AndroidManifest.xml -S res -I "$JAR"
java -jar "$ECJ" -1.8 -proc:none -warn:none -classpath "$JAR" -d "$D/classes" *.java "$D/com/spji/cityassistant/R.java"
"$BT/d8" --min-api 26 --lib "$JAR" --output "$D" "$D"/classes/com/spji/cityassistant/*.class
"$BT/aapt" package -f -M AndroidManifest.xml -I "$JAR" -S res -A "$D/assets" -F "$D/raw.apk"
(cd "$D" && zip -q raw.apk classes.dex)
"$BT/zipalign" -f 4 "$D/raw.apk" "$D/aligned.apk"
: "${KEY:?Chemin absolu de la clé de développement stable}"
if [ ! -e "$KEY" ]; then
  umask 077
  openssl rand -hex 32 > "$KEY.pass"
  keytool -genkeypair -keystore "$KEY" -storepass:file "$KEY.pass" -alias test -keyalg RSA -validity 3650 -dname CN=SPJI-Test
fi
"$BT/apksigner" sign --ks "$KEY" --ks-pass "file:$KEY.pass" --out SPJI.apk "$D/aligned.apk"
"$BT/apksigner" verify --verbose SPJI.apk
