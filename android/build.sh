#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${BT:?Android Build Tools 35}" "${JAR:?android.jar API 36}" "${ECJ:?ecj.jar}"
D=$(mktemp -d)
: "${BUNDLETOOL:?bundletool-all.jar}"
: "${KEY:?Chemin absolu de la clé de développement stable}"
test -r "$KEY" && test -r "$KEY.pass" || { echo "Clé de test manquante" >&2; exit 1; }
mkdir "$D/assets" "$D/classes"
(cd ../municipal-server && python goussainville.py "$D/assets")
printf 'let city=' > "$D/assets/data.js"
cat "$D/assets/95280.json" >> "$D/assets/data.js"
mv "$D/assets/95280.json" "$D/"
cp index.html streets.js "$D/assets/"
cp brand/*.png "$D/assets/"
mkdir -p "$D/base/manifest" "$D/base/dex"
"$BT/aapt2" compile --dir res -o "$D/res.zip"
link_resources(){
  "$BT/aapt2" link -I "$JAR" --manifest AndroidManifest.xml -A "$D/assets" "$D/res.zip" "$@"
}
link_resources --java "$D" -o "$D/raw.apk"
java -jar "$ECJ" -1.8 -proc:none -warn:none -classpath "$JAR" -d "$D/classes" *.java "$D/com/spji/cityassistant/R.java"
"$BT/d8" --min-api 26 --lib "$JAR" --output "$D" "$D"/classes/com/spji/cityassistant/*.class
link_resources --proto-format -o "$D/module.apk"
unzip -q "$D/module.apk" -d "$D/base"
mv "$D/base/AndroidManifest.xml" "$D/base/manifest/"
cp "$D/classes.dex" "$D/base/dex/"
(cd "$D/base" && zip -qr "$D/base.zip" .)
java -jar "$BUNDLETOOL" build-bundle --modules="$D/base.zip" --output="$D/SPJI-unsigned.aab"
java -jar "$BUNDLETOOL" validate --bundle="$D/SPJI-unsigned.aab"
cp "$D/SPJI-unsigned.aab" .
(cd "$D" && zip -q raw.apk classes.dex)
"$BT/zipalign" -f 4 "$D/raw.apk" "$D/aligned.apk"
"$BT/apksigner" sign --ks "$KEY" --ks-pass "file:$KEY.pass" --out SPJI.apk "$D/aligned.apk"
"$BT/apksigner" verify --verbose SPJI.apk
