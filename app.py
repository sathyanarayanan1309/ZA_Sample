import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Zoho Analytics Agent", layout="wide")

# ── Config ────────────────────────────────────────────────────────────────────
CLIENT_ID     = os.getenv("ZOHO_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("ZOHO_CLIENT_SECRET", "")
REDIRECT_URI  = os.getenv("ZOHO_REDIRECT_URI", "http://localhost:8501")
SCOPE         = "ZohoAnalytics.fullaccess.all"
TOKEN_URL     = "https://accounts.zoho.com/oauth/v2/token"
API_BASE      = "https://analyticsapi.zoho.com/restapi/v2"

# ── OAuth helpers ─────────────────────────────────────────────────────────────

def get_auth_url():
    return (
        f"https://accounts.zoho.com/oauth/v2/auth"
        f"?client_id={CLIENT_ID}"
        f"&response_type=code"
        f"&scope={SCOPE}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&access_type=offline"
        f"&prompt=consent"
    )

def exchange_code_for_tokens(code: str) -> dict:
    resp = requests.post(TOKEN_URL, data={
        "code":          code,
        "client_id":     CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uri":  REDIRECT_URI,
        "grant_type":    "authorization_code",
    })
    return resp.json()

def refresh_access_token(refresh_token: str) -> str | None:
    resp = requests.post(TOKEN_URL, data={
        "refresh_token": refresh_token,
        "client_id":     CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type":    "refresh_token",
    })
    data = resp.json()
    return data.get("access_token")

def za_get(path: str, access_token: str) -> dict:
    resp = requests.get(
        f"{API_BASE}{path}",
        headers={"Authorization": f"Zoho-oauthtoken {access_token}"},
    )
    if resp.status_code == 401:
        # Token expired — refresh and retry once
        new_token = refresh_access_token(st.session_state.get("refresh_token", ""))
        if new_token:
            st.session_state["access_token"] = new_token
            resp = requests.get(
                f"{API_BASE}{path}",
                headers={"Authorization": f"Zoho-oauthtoken {new_token}"},
            )
    return resp.json()

# ── Session state defaults ────────────────────────────────────────────────────
for key in ("access_token", "refresh_token", "workspaces", "selected_workspace",
            "views", "selected_view", "view_data"):
    if key not in st.session_state:
        st.session_state[key] = None

# ── Handle OAuth callback (code arrives as query param) ───────────────────────
params = st.query_params
if "code" in params and not st.session_state["access_token"]:
    with st.spinner("Connecting to Zoho Analytics…"):
        tokens = exchange_code_for_tokens(params["code"])
    if "access_token" in tokens:
        st.session_state["access_token"]  = tokens["access_token"]
        st.session_state["refresh_token"] = tokens.get("refresh_token")
        st.query_params.clear()          # clean URL
        st.rerun()
    else:
        st.error(f"Token exchange failed: {tokens}")
        st.stop()

# ── UI ────────────────────────────────────────────────────────────────────────
st.title("📊 Zoho Analytics Agent")

if not CLIENT_ID or not CLIENT_SECRET:
    st.error(
        "**Missing credentials.** Add `ZOHO_CLIENT_ID` and `ZOHO_CLIENT_SECRET` "
        "to a `.env` file (or your hosting platform's secrets) and restart."
    )
    st.stop()

# ── Not logged in ─────────────────────────────────────────────────────────────
if not st.session_state["access_token"]:
    st.write("Connect your Zoho Analytics account to get started.")
    st.link_button("🔗 Connect to Zoho Analytics", get_auth_url())
    st.stop()

# ── Logged in ─────────────────────────────────────────────────────────────────
access_token = st.session_state["access_token"]

with st.sidebar:
    st.success("✅ Connected to Zoho Analytics")
    if st.button("Disconnect"):
        for key in ("access_token", "refresh_token", "workspaces",
                    "selected_workspace", "views", "selected_view", "view_data"):
            st.session_state[key] = None
        st.rerun()

# ── Load workspaces ───────────────────────────────────────────────────────────
if not st.session_state["workspaces"]:
    with st.spinner("Loading your workspaces…"):
        data = za_get("/workspaces", access_token)
    workspaces = data.get("data", {}).get("ownedWorkspaces", [])
    workspaces += data.get("data", {}).get("sharedWorkspaces", [])
    if not workspaces:
        st.warning("No workspaces found in your Zoho Analytics account.")
        st.json(data)
        st.stop()
    st.session_state["workspaces"] = workspaces

workspaces = st.session_state["workspaces"]
ws_names   = [ws["workspaceName"] for ws in workspaces]

with st.sidebar:
    st.subheader("Workspace")
    ws_choice = st.selectbox("Select workspace", ws_names)
    selected_ws = next(ws for ws in workspaces if ws["workspaceName"] == ws_choice)

    if st.session_state["selected_workspace"] != selected_ws["workspaceId"]:
        st.session_state["selected_workspace"] = selected_ws["workspaceId"]
        st.session_state["views"]               = None
        st.session_state["selected_view"]       = None
        st.session_state["view_data"]           = None

# ── Load views ────────────────────────────────────────────────────────────────
ws_id = st.session_state["selected_workspace"]

if not st.session_state["views"]:
    with st.spinner("Loading views…"):
        data = za_get(f"/workspaces/{ws_id}/views", access_token)
    views = data.get("data", {}).get("views", [])
    st.session_state["views"] = views

views = st.session_state["views"] or []

with st.sidebar:
    st.subheader("View / Table")
    if views:
        view_names  = [v["viewName"] for v in views]
        view_choice = st.selectbox("Select view", view_names)
        selected_v  = next(v for v in views if v["viewName"] == view_choice)

        if st.session_state["selected_view"] != selected_v["viewId"]:
            st.session_state["selected_view"] = selected_v["viewId"]
            st.session_state["view_data"]     = None

        if st.button("Load Data"):
            view_id = st.session_state["selected_view"]
            with st.spinner("Fetching data…"):
                data = za_get(f"/workspaces/{ws_id}/views/{view_id}/data", access_token)
            st.session_state["view_data"] = data
    else:
        st.info("No views found in this workspace.")

# ── Main area ─────────────────────────────────────────────────────────────────
view_data = st.session_state["view_data"]

if not view_data:
    st.info("👈 Select a workspace and view, then click **Load Data**.")
    st.stop()

# Parse the response into a DataFrame
raw = view_data.get("data", {})
columns = [c["columnName"] for c in raw.get("columns", [])]
rows    = raw.get("rows", [])

if not rows:
    st.warning("No rows returned for this view.")
    st.json(view_data)
    st.stop()

df = pd.DataFrame(rows, columns=columns)

# ── KPI Summary ───────────────────────────────────────────────────────────────
st.subheader("📊 KPI Summary")
kpi_cols = st.columns(4)
kpi_cols[0].metric("Total Rows", len(df))
numeric_cols = df.select_dtypes(include="number").columns.tolist()
for i, col in enumerate(numeric_cols[:3], start=1):
    kpi_cols[i].metric(f"Sum of {col}", f"{df[col].sum():,.2f}")

# ── Filters ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.subheader("Filters")
    for col in df.select_dtypes(include="object").columns:
        unique_vals = df[col].dropna().unique()
        selected    = st.multiselect(f"{col}", unique_vals, default=list(unique_vals))
        df = df[df[col].isin(selected)]
    for col in numeric_cols:
        mn, mx = df[col].min(), df[col].max()
        if pd.isna(mn) or mn == mx:
            continue
        rng = st.slider(f"{col}", float(mn), float(mx), (float(mn), float(mx)))
        df  = df[df[col].between(*rng)]

# ── Data Preview ──────────────────────────────────────────────────────────────
st.subheader("🔍 Data Preview")
st.dataframe(df, use_container_width=True)

# ── Chart Builder ─────────────────────────────────────────────────────────────
st.subheader("📈 Build Your Chart")
all_cols = df.columns.tolist()

chart_type = st.selectbox("Chart type", ["Bar", "Line", "Pie", "Scatter"])
x_axis     = st.selectbox("X-axis", all_cols)
y_axis     = st.selectbox("Y-axis", numeric_cols) if numeric_cols else None

if y_axis and st.button("Generate Chart"):
    if chart_type == "Bar":
        fig = px.bar(df,    x=x_axis, y=y_axis, title=f"{y_axis} by {x_axis}")
    elif chart_type == "Line":
        fig = px.line(df,   x=x_axis, y=y_axis, title=f"{y_axis} over {x_axis}")
    elif chart_type == "Pie":
        fig = px.pie(df,    names=x_axis, values=y_axis, title=f"{y_axis} by {x_axis}")
    elif chart_type == "Scatter":
        fig = px.scatter(df, x=x_axis, y=y_axis, title=f"{y_axis} vs {x_axis}")
    st.plotly_chart(fig, use_container_width=True)
