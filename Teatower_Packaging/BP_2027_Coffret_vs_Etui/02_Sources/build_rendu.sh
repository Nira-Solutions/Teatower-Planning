# bash build_rendu.sh <blender.exe> : captures HD des faces puis rendus 3D
H="$(cygpath -m "$(cd "$(dirname "$0")" && pwd)")"; CH="/c/Program Files/Google/Chrome/Application/chrome.exe"; cap(){ "$CH" --headless=new --disable-gpu --hide-scrollbars --window-size=$2 --virtual-time-budget=4000 --screenshot="$(cygpath -w "$H/build/$1.png")" "file:///$H/build/$1.html" 2>/dev/null; }
STYLE=inspi bash "$H/build_v3.sh"
for r in 279 735 631 880; do cap tex_${r}_front 1900,3160; cap tex_${r}_side 1840,3160; cap tex_${r}_top 1900,1840; done
py -c "
import re,sys
t=open(sys.argv[1],encoding='utf-8').read(); i=re.search(r'<svg[^>]*>(.*)</svg>',t,re.S).group(1)
open(sys.argv[2],'w',encoding='utf-8').write('<body style=\"margin:0;background:#000\"><svg width=\"800\" height=\"800\"><svg x=\"90\" y=\"165\" width=\"620\" height=\"470\" viewBox=\"384 487 1573 1191\" fill=\"#fff\" style=\"color:#fff\">'+i+'</svg></svg></body>')" "$H/../../../brand/Teatower_logo_compact.svg" "$H/build/tex_etiquette.html"; cap tex_etiquette 800,800
py "$H/display_textures.py" | tr -d "\r" | while read k s; do cap tex_d_$k $s; done
for m in ${MODES:-scene rayon display}; do "$1" -b -P "$H/rendu_blender.py" -- "$H/build" $m "$H/build/rendu_$m.png" ${SPP:-64} ${WID:-1200} 2>&1 | grep -E "GPU|Error|Saved|line|Time" | tail -5; done
