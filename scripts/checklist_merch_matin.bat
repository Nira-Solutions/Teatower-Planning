@echo off
REM Rappel du matin : points merchandiser encore ouverts, poste dans #b2b-teatower.
REM Tache Windows "Teatower - Checklist merch (matin)", lun-ven 08:15.
cd /d "C:\Users\FlowUP\OneDrive\Teatower"
set PYTHONIOENCODING=utf8
echo ===== %DATE% %TIME% (matin) ===== >> scripts\reports\checklist_merch.log
"C:\Program Files\LibreOffice\program\python.exe" scripts\checklist_merch_slack.py --matin --poster >> scripts\reports\checklist_merch.log 2>&1
