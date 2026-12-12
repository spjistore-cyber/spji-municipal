#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${BT:?Android Build Tools 35}" "${JAR:?android.jar API 35}" "${ECJ:?ecj.jar}"
D=$(mktemp -d)
mkdir "$D/assets" "$D/classes"
(cd ../municipal-server && python goussainville.py "$D/assets")
printf 'const city=' > "$D/assets/data.js"
cat "$D/assets/95280.json" >> "$D/assets/data.js"
mv "$D/assets/95280.json" "$D/"
cp index.html "$D/assets/"
java -jar "$ECJ" -1.8 -proc:none -warn:none -classpath "$JAR" -d "$D/classes" Main.java
"$BT/d8" --min-api 26 --lib "$JAR" --output "$D" "$D"/classes/fr/spji/collectes/*.class
"$BT/aapt" package -f -M AndroidManifest.xml -I "$JAR" -A "$D/assets" -F "$D/raw.apk"
(cd "$D" && zip -q raw.apk classes.dex)
"$BT/zipalign" -f 4 "$D/raw.apk" "$D/aligned.apk"
KEY=${KEY:-$D/test.p12}
if [ ! -f "$KEY" ]; then
 keytool -genkeypair -keystore "$KEY" -storepass android -alias test -keyalg RSA -validity 3650 -dname CN=SPJI-Test
fi
"$BT/apksigner" sign --ks "$KEY" --ks-pass pass:android --out SPJI.apk "$D/aligned.apk"
"$BT/apksigner" verify --verbose SPJI.apk
