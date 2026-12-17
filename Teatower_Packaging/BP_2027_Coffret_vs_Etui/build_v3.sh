P="/c/Program Files/LibreOffice/program/python.exe"; CH="/c/Program Files/Google/Chrome/Application/chrome.exe"; D="C:/Users/FlowUP/OneDrive/Teatower"; H="$D/Teatower_Packaging/BP_2027_Coffret_vs_Etui"
"$P" -X utf8 "$H/mockup_v3_pastel.py" "$H/build" "$D/brand/Teatower_logo_compact.svg" "$D/Teatower_Packaging/Coffrets_10_sachets_Top8_GMS/sources" | tail -1 || exit 1
V=v3; [ "$STYLE" = doux ] && V=v4
for n in "${V}_A_boites 2300,1000" "${V}_B_boites 2300,1000" "${V}_A_zoom 1700,1120" "${V}_B_zoom 1700,1120" "${V}_C_boites 2300,1000" "${V}_C_zoom 1700,1120"; do set -- $n; "$CH" --headless=new --disable-gpu --hide-scrollbars --window-size=$2 --virtual-time-budget=5000 --screenshot="$(cygpath -w "$H/build/$1.png")" "file:///$H/build/$1.html" 2>/dev/null; done
