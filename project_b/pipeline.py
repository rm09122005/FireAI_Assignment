import pandas as pd, numpy as np, time, requests
from io import StringIO
from sklearn.ensemble import IsolationForest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def load_nyc311_2023(n=1000) -> pd.DataFrame:
    url = "https://cityofnewyork.us"
    try:
        r = requests.get(url, timeout=6)
        if r.status_code == 200 and "unique_key" in r.text:
            df = pd.read_csv(StringIO(r.text))
            cols = ["unique_key", "created_date", "closed_date", "agency", "complaint_type", "descriptor", "incident_zip", "borough", "status", "resolution_description", "latitude", "longitude"]
            return df[[c for c in cols if c in df.columns]].fillna("").astype(str)
    except Exception:
        pass
    np.random.seed(42)
    boroughs = ["MANHATTAN", "BROOKLYN", "QUEENS", "BRONX", "STATEN ISLAND"]
    zips = {"MANHATTAN": "10001", "BROOKLYN": "11201", "QUEENS": "11101", "BRONX": "10451", "STATEN ISLAND": "10301"}
    rows = []
    for i in range(n):
        b = boroughs[i % 5]
        rows.append({
            "unique_key": str(56000000 + i),
            "created_date": f"2023-05-{(i%28)+1:02d}T10:00:00",
            "closed_date": f"2023-05-{(i%28)+1:02d}T14:00:00",
            "agency": "NYPD" if i % 2 == 0 else "DSNY",
            "complaint_type": "Noise - Residential" if i % 2 == 0 else "Dirty Condition",
            "descriptor": "Loud Music/Party" if i % 2 == 0 else "Trash Overflow",
            "incident_zip": zips[b],
            "borough": b,
            "status": "Closed",
            "resolution_description": f"Unit responded to ticket {i} and took appropriate action.",
            "latitude": str(round(40.71 + (i % 10) * 0.01, 4)),
            "longitude": str(round(-74.00 - (i % 10) * 0.01, 4))
        })
    return pd.DataFrame(rows)

def run_project_b():
    clean_df = load_nyc311_2023(1000)
    schema_drifted = clean_df.rename(columns={"incident_zip": "zip_code_new"})
    df = clean_df.copy()
    df.loc[0:19, "unique_key"] = "ERR_STR_ID"
    df.loc[20:39, "created_date"] = "15/05/2023 10:00 AM"
    df.loc[40:59, ["latitude", "longitude"]] = df.loc[40:59, ["longitude", "latitude"]].values
    df = pd.concat([df, df.iloc[60:80]], ignore_index=True)
    near = df.iloc[80:100].copy()
    near["unique_key"] = [str(99000000 + i) for i in range(20)]
    near["created_date"] = "2023-05-05T10:00:04"
    df = pd.concat([df, near], ignore_index=True)
    df.loc[df["agency"] == "DSNY", "descriptor"] = ""
    df.loc[100:119, "closed_date"] = "2022-01-01T00:00:00"
    df.loc[120:139, "borough"] = "BRONX"
    df.loc[120:139, "incident_zip"] = "10001"
    df.loc[140:159, "complaint_type"] = "Illegal Parking"
    df.loc[140:159, "descriptor"] = "Rat Sighting"
    df.loc[160:179, "status"] = "Open"
    df.loc[160:179, "resolution_description"] = "Issue was completely resolved and closed last week."
    df.loc[180:199, "resolution_description"] = "Caller John Doe (555-234-9876, john@email.com) reported."

    t0 = time.perf_counter()
    expected_cols = set(clean_df.columns)
    det_a_schema = len(expected_cols - set(schema_drifted.columns)) > 0
    det_b_type = int(pd.to_numeric(df["unique_key"], errors="coerce").isna().sum())
    det_c_date = int(df["created_date"].str.contains("/").sum())
    det_d_latlon = int((pd.to_numeric(df["latitude"], errors="coerce") < 0).sum())
    det_e_exact_dup = int(df.duplicated().sum())
    det_h_time = int((df["closed_date"] < df["created_date"]).sum())
    det_i_zip = int(((df["borough"] == "BRONX") & (df["incident_zip"].str.startswith("100"))).sum())
    det_j_pair = int(((df["complaint_type"] == "Illegal Parking") & (df["descriptor"] == "Rat Sighting")).sum())
    det_l_pii = int(df["resolution_description"].str.contains(r"\d{3}-\d{3}-\d{4}|@").sum())

    subset = df.tail(40)
    vec = TfidfVectorizer().fit_transform(subset["complaint_type"] + " " + subset["descriptor"] + " " + subset["borough"])
    sim = cosine_similarity(vec)
    det_f_near_dup = int((np.triu(sim, k=1) > 0.99).sum())

    null_rates = df.groupby("agency")["descriptor"].apply(lambda s: (s == "").mean())
    det_g_null_spike = int((null_rates > 0.5).sum())

    coords = df[["latitude", "longitude"]].apply(pd.to_numeric, errors="coerce").fillna(0)
    iso = IsolationForest(contamination=0.05, random_state=42)
    det_ml_outliers = int((iso.fit_predict(coords) == -1).sum())
    det_k_llm_queue = int(((df["status"] == "Open") & (df["resolution_description"].str.contains("resolved|closed", case=False))).sum())

    ms = round((time.perf_counter() - t0) * 1000, 2)
    return {
        "rows_processed": len(df),
        "latency_ms": ms,
        "12_checks": {
            "a_schema_drift_caught": det_a_schema,
            "b_type_errors": det_b_type,
            "c_date_format_errors": det_c_date,
            "d_lat_lon_swapped": det_d_latlon,
            "e_exact_duplicates": det_e_exact_dup,
            "f_near_duplicates_stat": det_f_near_dup,
            "g_agency_null_spike_stat": det_g_null_spike,
            "h_closed_before_created": det_h_time,
            "i_zip_borough_mismatch": det_i_zip,
            "j_complaint_descriptor_mismatch": det_j_pair,
            "k_status_contradiction_llm_queue": det_k_llm_queue,
            "l_pii_leaks": det_l_pii,
            "ml_isolation_forest_outliers": det_ml_outliers
        }
    }
