Camden Lions Football — Black & Gold
====================================
This folder is a ready-to-host static site. Open `index.html`.

Load your spreadsheets into the site:
1) From Google Sheets: File → Download → Microsoft Excel (.xlsx)
2) Put both Excel files next to this folder:
   - Camden Football Historical Schedules Aug 2025.xlsx
   - Updated Mega Offensive Stats Thru 2023.xlsx
3) Run:
   cd camden_lions_site_bg/tools
   python3 convert_excel_to_json.py
4) JSON will be written to `data/`. Refresh the site.

Hosting:
- GitHub Pages, Netlify Drop, or your school server.
