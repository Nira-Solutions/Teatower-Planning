# bash build_rendu_v11.sh <blender.exe> : mockups 3D V11 (6 faces). Variables : MODES, SPP, WID
H="$(cygpath -m "$(cd "$(dirname "$0")" && pwd)")"
[ -n "$SANS_TEX" ] || py -X utf8 "$H/rendu_v11.py" || exit 1
for m in ${MODES:-scene dos faces_279 faces_735 faces_631 faces_880 display}; do TEX=tex11 "$1" -b -P "$H/rendu_blender.py" -- "$H/build" $m "$H/build/v11_rendu_$m.png" ${SPP:-64} ${WID:-1400} 2>&1 | grep -E "Error|Saved|line" | tail -5; done
