# bash build_v11.sh : V11 = V9 blanche + dos FR/NL/EN/DE/ES, PDF 1:1 Boxmaker et PNG a plat
D="C:/Users/FlowUP/OneDrive/Teatower"; H="$D/Teatower_Packaging/BP_2027_Coffret_vs_Etui/02_Sources"
VER=v11 BANDEAU=clair STYLE=inspi "/c/Program Files/LibreOffice/program/python.exe" -X utf8 "$H/mockup_v9.py" "$H/build" "$D/brand/Teatower_logo_compact.svg" "$D/Teatower_Packaging/Coffrets_10_sachets_Top8_GMS/sources" | tail -1 || exit 1
py -X utf8 "$H/planche_v11.py"
