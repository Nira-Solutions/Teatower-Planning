# bash build_v9.sh <blender.exe> : V9 (retour marketing), sans toucher aux fichiers V8 du BP. Variables : BANDEAU=clair (retenu)|noir, SPP, WID, MODES
D="C:/Users/FlowUP/OneDrive/Teatower"; H="$D/Teatower_Packaging/BP_2027_Coffret_vs_Etui/02_Sources"; CH="/c/Program Files/Google/Chrome/Application/chrome.exe"; K=${BANDEAU:-clair}
cap(){ "$CH" --headless=new --disable-gpu --hide-scrollbars --window-size=$2 --virtual-time-budget=4000 --screenshot="$(cygpath -w "$H/build/$1.png")" "file:///$H/build/$1.html" 2>/dev/null; }
BANDEAU=$K STYLE=inspi "/c/Program Files/LibreOffice/program/python.exe" -X utf8 "$H/mockup_v9.py" "$H/build" "$D/brand/Teatower_logo_compact.svg" "$D/Teatower_Packaging/Coffrets_10_sachets_Top8_GMS/sources" | tail -1 || exit 1
cap v9_faces_$K 2340,1120
for r in 279 735 631 880; do cap tex9_${r}_front 1900,3160; cap tex9_${r}_side 1840,3160; cap tex9_${r}_top 1900,1840; done
py "$H/concurrents.py"
for m in ${MODES:-scene}; do TEX=tex9 "$1" -b -P "$H/rendu_blender.py" -- "$H/build" $m "$H/build/v9_rendu_${m}_$K.png" ${SPP:-64} ${WID:-1400} 2>&1 | grep -E "Error|Saved|line" | tail -5; done
