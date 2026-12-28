# bash build_rendu_v12.sh <blender.exe> <a|b> : rendus 3D V12 (apres capture_v12.py). « concurrence » = usage interne, ne pas committer. Variables : MODES, SPP, WID
H="$(cygpath -m "$(cd "$(dirname "$0")" && pwd)")"
for m in ${MODES:-scene concurrence faces_735 faces_279}; do TEX=tex12$2 "$1" -b -P "$H/rendu_blender.py" -- "$H/build" $m "$H/build/v12$2_rendu_$m.png" ${SPP:-80} ${WID:-2200} 2>&1 | grep -E "Error|Saved|line" | tail -5; done
