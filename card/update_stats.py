"""Refresh card/stats.json from the GitHub GraphQL API.

Runs in GitHub Actions with the built-in GITHUB_TOKEN (public data only).
Exits without changing anything if the API call fails, so a bad run never
wipes the numbers already on the card.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

LOGIN = "deonaja"
STATS_PATH = Path(__file__).resolve().parent / "stats.json"

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    repositoriesContributedTo(contributionTypes: [COMMIT, PULL_REQUEST, PULL_REQUEST_REVIEW],
                              includeUserRepositories: false) { totalCount }
    contributionsCollection {
      totalPullRequestContributions
      totalPullRequestReviewContributions
      contributionCalendar { totalContributions }
    }
  }
}
"""


def fetch(token: str) -> dict:
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if "errors" in payload:
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("GITHUB_TOKEN is not set; keeping existing stats.json", file=sys.stderr)
        return 0
    try:
        user = fetch(token)
    except Exception as exc:  # network or API error: keep the last good numbers
        print(f"Stats refresh failed, keeping existing stats.json: {exc}", file=sys.stderr)
        return 0
    cc = user["contributionsCollection"]
    stats = {
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "prs": cc["totalPullRequestContributions"],
        "reviews": cc["totalPullRequestReviewContributions"],
        "repos": user["repositories"]["totalCount"],
        "contributed": user["repositoriesContributedTo"]["totalCount"],
        "followers": user["followers"]["totalCount"],
    }
    STATS_PATH.write_text(json.dumps(stats) + "\n", encoding="utf-8")
    print("stats:", stats)
    return 0


if __name__ == "__main__":
    sys.exit(main())
