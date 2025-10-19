from fastapi import FastAPI, Query
import requests
from fastapi.middleware.cors import CORSMiddleware
import base64, os

app = FastAPI()

# לאפשר גישה חיצונית (לבדיקות מקומיות)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# הגדרות Jira
JIRA_DOMAIN = "https://leadertest.atlassian.net"
EMAIL = "danb@bileader.co.il"
API_TOKEN = os.getenv("JIRA_API_TOKEN")


auth_str = f"{EMAIL}:{API_TOKEN}"
auth_header = base64.b64encode(auth_str.encode()).decode()

@app.get("/jira/issues")
def get_issues(jql: str = Query("ORDER BY created DESC", description="JQL query string")):
    """
    Retrieve Jira issues using the new /search/jql API.
    Example:
      /jira/issues?jql=project=CPG+ORDER+BY+created+DESC
    """
    url = f"{JIRA_DOMAIN}/rest/api/3/search/jql"
    headers = {
        "Authorization": f"Basic {auth_header}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    payload = {"jql": jql, "maxResults": 10}
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        return response.json()
    else:
        return {
            "error": f"Failed to fetch issues: {response.status_code}",
            "details": response.text
        }

