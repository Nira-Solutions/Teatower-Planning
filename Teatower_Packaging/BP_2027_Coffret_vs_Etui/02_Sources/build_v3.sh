P="/c/Program Files/LibreOffice/program/python.exe"; CH="/c/Program Files/Google/Chrome/Application/chrome.exe"; D="C:/Users/FlowUP/OneDrive/Teatower"; H="$D/Teatower_Packaging/BP_2027_Coffret_vs_Etui/02_Sources"
"$P" -X utf8 "$H/mockup_v3_pastel.py" "$H/build" "$D/brand/Teatower_logo_compact.svg" "$D/Teatower_Packaging/Coffrets_10_sachets_Top8_GMS/sources" | tail -1 || exit 1
V=v3; [ "$STYLE" = doux ] && V=v4
L="A_boites B_boites C_boites A_zoom B_zoom C_zoom"; [ "$STYLE" = inspi ] && V=v5 && L="D_boites D_zoom"
for n in $L; do z=1700,1120; case $n in *boites) z=2300,1000;; esac; "$CH" --headless=new --disable-gpu --hide-scrollbars --window-size=$z --virtual-time-budget=5000 --screenshot="$(cygpath -w "$H/build/${V}_$n.png")" "file:///$H/build/${V}_$n.html" 2>/dev/null; done
