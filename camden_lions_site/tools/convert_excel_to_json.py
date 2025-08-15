#!/usr/bin/env python3
import json, os
import pandas as pd
from datetime import datetime

HERE = os.path.dirname(__file__)
OUTDIR = os.path.abspath(os.path.join(HERE, "..", "data"))

def normalize_columns(df):
    df = df.copy()
    df.columns = [str(c).strip().replace("\n"," ").replace("\r"," ") for c in df.columns]
    return df

def load_schedules(path):
    seasons,games,assistants,team_ach,sup,opponents = [],[],[],[],[],[]
    xl = pd.ExcelFile(path)
    if "Yr by Yr Record" in xl.sheet_names:
        df = normalize_columns(xl.parse("Yr by Yr Record"))
        year = next((c for c in df.columns if c.lower().startswith("year")), "Year")
        record = next((c for c in df.columns if "record" in c.lower() and "district" not in c.lower()), "Record")
        district = next((c for c in df.columns if "district" in c.lower() and "record" in c.lower()), None)
        coach = next((c for c in df.columns if "coach" in c.lower()), None)
        playoff = next((c for c in df.columns if "playoff" in c.lower() or "post" in c.lower()), None)
        for _,r in df.iterrows():
            seasons.append({"Year":str(r.get(year,"")).strip(),"Record":str(r.get(record,"")).strip(),"DistrictRecord":str(r.get(district,"")).strip() if district else "","Coach":str(r.get(coach,"")).strip() if coach else "","Playoff":str(r.get(playoff,"")).strip() if playoff else ""})
    if "List of Games" in xl.sheet_names:
        df = normalize_columns(xl.parse("List of Games"))
        date = next((c for c in df.columns if "date" in c.lower()), None)
        year_col = next((c for c in df.columns if c.lower()=="year" or "season" in c.lower()), None)
        opp = next((c for c in df.columns if "opponent" in c.lower()), None)
        loc = next((c for c in df.columns if "location" in c.lower() or "site" in c.lower()), None)
        score = next((c for c in df.columns if "score" in c.lower() or "result" in c.lower()), None)
        for _,r in df.iterrows():
            raw_date = r.get(date, "")
            if isinstance(raw_date, (pd.Timestamp,datetime)): dt = pd.to_datetime(raw_date).date().isoformat()
            else:
                s = str(raw_date).strip()
                dt = s
                try:
                    dtp = pd.to_datetime(s, errors="coerce")
                    if pd.notna(dtp): dt = dtp.date().isoformat()
                except: pass
            year_val = r.get(year_col,"")
            if not year_val and dt:
                try: year_val = datetime.fromisoformat(dt).year
                except: year_val = ""
            games.append({"Year":str(year_val),"Date":dt,"Opponent":str(r.get(opp,"")).strip() if opp else "","Location":str(r.get(loc,"")).strip() if loc else "","Score":str(r.get(score,"")).strip() if score else "","Result":str(r.get(score,"")).strip() if score else ""})
    if "Assistant Coaches" in xl.sheet_names:
        df = normalize_columns(xl.parse("Assistant Coaches"))
        name = next((c for c in df.columns if "name" in c.lower()), None)
        years = next((c for c in df.columns if "year" in c.lower()), None)
        role = next((c for c in df.columns if "role" in c.lower() or "position" in c.lower()), None)
        for _,r in df.iterrows(): assistants.append({"Name":str(r.get(name,"")).strip(),"Years":str(r.get(years,"")).strip() if years else "","Role":str(r.get(role,"")).strip() if role else ""})
    if "Team Athletic Achievements" in xl.sheet_names:
        df = normalize_columns(xl.parse("Team Athletic Achievements"))
        y = next((c for c in df.columns if "year" in c.lower()), None)
        a = next((c for c in df.columns if "achievement" in c.lower() or "title" in c.lower()), None)
        n = next((c for c in df.columns if "note" in c.lower()), None)
        for _,r in df.iterrows(): team_ach.append({"Year":str(r.get(y,"")).strip(),"Achievement":str(r.get(a,"")).strip() if a else "","Notes":str(r.get(n,"")).strip() if n else ""})
    if "Superlatives" in xl.sheet_names:
        df = normalize_columns(xl.parse("Superlatives"))
        y = next((c for c in df.columns if "year" in c.lower()), None)
        p = next((c for c in df.columns if "player" in c.lower() or "name" in c.lower()), None)
        aw = next((c for c in df.columns if "award" in c.lower() or "honor" in c.lower()), None)
        n = next((c for c in df.columns if "note" in c.lower()), None)
        for _,r in df.iterrows(): sup.append({"Year":str(r.get(y,"")).strip(),"Player":str(r.get(p,"")).strip() if p else "","Award":str(r.get(aw,"")).strip() if aw else "","Notes":str(r.get(n,"")).strip() if n else ""})
    if "vs Opponents" in xl.sheet_names:
        df = normalize_columns(xl.parse("vs Opponents"))
        opp = next((c for c in df.columns if "opponent" in c.lower()), None)
        gp = next((c for c in df.columns if "gp" in c.lower() or "games" in c.lower()), None)
        w = next((c for c in df.columns if c.lower() in ("w","wins") or "wins" in c.lower()), None)
        l = next((c for c in df.columns if c.lower() in ("l","losses") or "loss" in c.lower()), None)
        first = next((c for c in df.columns if "first" in c.lower()), None)
        recent = next((c for c in df.columns if "recent" in c.lower()), None)
        lgw = next((c for c in df.columns if "largest" in c.lower() and "win" in c.lower()), None)
        lgl = next((c for c in df.columns if "largest" in c.lower() and "loss" in c.lower()), None)
        for _,r in df.iterrows(): opponents.append({"Opponent":str(r.get(opp,"")).strip() if opp else "","GP":str(r.get(gp,"")).strip() if gp else "","W":str(r.get(w,"")).strip() if w else "","L":str(r.get(l,"")).strip() if l else "","First":str(r.get(first,"")).strip() if first else "","Recent":str(r.get(recent,"")).strip() if recent else "","LargestWin":str(r.get(lgw,"")).strip() if lgw else "","LargestLoss":str(r.get(lgl,"")).strip() if lgl else ""})
    return seasons,games,assistants,team_ach,sup,opponents

def load_stats(path):
    players, rec_career, rec_season, rec_td = [],[],[],[]
    xl = pd.ExcelFile(path)
    if "UPDATED TABLE 2024" in xl.sheet_names:
        df = normalize_columns(xl.parse("UPDATED TABLE 2024"))
        name = next((c for c in df.columns if "name" in c.lower()), None)
        pos = next((c for c in df.columns if "pos" in c.lower()), None)
        pass_yds = next((c for c in df.columns if "pass" in c.lower() and "yd" in c.lower()), None)
        rush_yds = next((c for c in df.columns if "rush" in c.lower() and "yd" in c.lower()), None)
        rec_yds = next((c for c in df.columns if "receiv" in c.lower() and "yd" in c.lower()), None)
        td = next((c for c in df.columns if ("td" in c.lower() and "pct" not in c.lower()) or "touchdown" in c.lower()), None)
        years = next((c for c in df.columns if "years" in c.lower() or "yrs" in c.lower() or "year(s)" in c.lower()), None)
        for _,r in df.iterrows():
            players.append({"Player":str(r.get(name,"")).strip() if name else "","Position":str(r.get(pos,"")).strip() if pos else "","Years":str(r.get(years,"")).strip() if years else "","PassingYds":str(r.get(pass_yds,"")).strip() if pass_yds else "","RushingYds":str(r.get(rush_yds,"")).strip() if rush_yds else "","ReceivingYds":str(r.get(rec_yds,"")).strip() if rec_yds else "","TotalTD":str(r.get(td,"")).strip() if td else ""})
    def add_records(df, category_prefix, target):
        df = normalize_columns(df)
        name = next((c for c in df.columns if "player" in c.lower() or "name" in c.lower()), None)
        val = next((c for c in df.columns if "yd" in c.lower() or "td" in c.lower() or "value" in c.lower()), None)
        yrs = next((c for c in df.columns if "year" in c.lower() or "yrs" in c.lower()), None)
        for _,r in df.iterrows():
            target.append({"Category":category_prefix,"Player":str(r.get(name,"")).strip() if name else "","Value":str(r.get(val,"")).strip() if val else "","Years":str(r.get(yrs,"")).strip() if yrs else ""})
    if "CAREER PASSING RECORDS" in xl.sheet_names: add_records(xl.parse("CAREER PASSING RECORDS"), "Career Passing", rec_career)
    if "CAREER RUSH & REC RECORDS" in xl.sheet_names: add_records(xl.parse("CAREER RUSH & REC RECORDS"), "Career Rush/Rec", rec_career)
    def add_ss(df, category_prefix, target):
        df = normalize_columns(df)
        name = next((c for c in df.columns if "player" in c.lower() or "name" in c.lower()), None)
        val = next((c for c in df.columns if "yd" in c.lower() or "td" in c.lower() or "value" in c.lower()), None)
        yr = next((c for c in df.columns if c.lower().strip()=="year" or c.lower().startswith("year")), None)
        for _,r in df.iterrows():
            target.append({"Category":category_prefix,"Player":str(r.get(name,"")).strip() if name else "","Year":str(r.get(yr,"")).strip() if yr else "","Value":str(r.get(val,"")).strip() if val else ""})
    if "SINGLE SEASON PASS" in xl.sheet_names: add_ss(xl.parse("SINGLE SEASON PASS"), "Single-Season Passing", rec_season)
    if "SINGLE SEASON RUSH & REC" in xl.sheet_names: add_ss(xl.parse("SINGLE SEASON RUSH & REC"), "Single-Season Rush/Rec", rec_season)
    if "TOUCHDOWNS" in xl.sheet_names:
        df = normalize_columns(xl.parse("TOUCHDOWNS"))
        name = next((c for c in df.columns if "player" in c.lower() or "name" in c.lower()), None)
        typ = next((c for c in df.columns if "type" in c.lower() or "category" in c.lower()), None)
        val = next((c for c in df.columns if "td" in c.lower() or "value" in c.lower()), None)
        yrs = next((c for c in df.columns if "year" in c.lower() or "yrs" in c.lower()), None)
        rec_td = []
        for _,r in df.iterrows():
            rec_td.append({"Player":str(r.get(name,"")).strip() if name else "","Type":str(r.get(typ,"")).strip() if typ else "","Value":str(r.get(val,"")).strip() if val else "","Years":str(r.get(yrs,"")).strip() if yrs else ""})
        return players, rec_career, rec_season, rec_td
    return players, rec_career, rec_season, []

def main(schedules_xlsx, stats_xlsx):
    seasons,games,assistants,team_ach,sup,opponents = load_schedules(schedules_xlsx)
    players,rec_career,rec_season,rec_td = load_stats(stats_xlsx)
    os.makedirs(OUTDIR, exist_ok=True)
    def dump(name, data):
        with open(os.path.join(OUTDIR,name),"w") as f: json.dump(data, f, indent=2)
    dump("seasons.json", seasons); dump("games.json", games); dump("assistant_coaches.json", assistants)
    dump("team_achievements.json", team_ach); dump("superlatives.json", sup); dump("opponents.json", opponents)
    dump("players.json", players); dump("records_career.json", rec_career); dump("records_season.json", rec_season); dump("records_td.json", rec_td)
    print("Export complete →", OUTDIR)

if __name__=="__main__":
    schedules = os.path.abspath(os.path.join(HERE, "..", "..", "Camden Football Historical Schedules Aug 2025.xlsx"))
    stats = os.path.abspath(os.path.join(HERE, "..", "..", "Updated Mega Offensive Stats Thru 2023.xlsx"))
    main(schedules, stats)
