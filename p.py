#!/usr/bin/env python3
"""
Which Canadian Departments Publish the Most Data?

Fetches dataset counts per department (CKAN organization) from the Government of Canada
Open Data CKAN API, then plots the Top N as a horizontal bar chart.

Default API base is set to open.canada.ca, but you can override with --base-url.

CKAN references:
- Action API: /api/3/action/<action_name>
- organization_list supports all_fields and include_dataset_count (package_count).  (CKAN docs)
"""

from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests
import pandas as pd
import matplotlib.pyplot as plt
import textwrap





DEFAULT_BASE_URL = "https://open.canada.ca/data/en/api/3/action"


@dataclass
class OrgRow:
    name: str
    title: str
    package_count: int


def ckan_action_get(base_url: str, action: str, params: Optional[Dict[str, Any]] = None, timeout: int = 30) -> Dict[str, Any]:
    """Call a CKAN Action API endpoint via GET."""
    url = f"{base_url.rstrip('/')}/{action}"
    try:
        resp = requests.get(url, params=params or {}, timeout=timeout)
        resp.raise_for_status()
    except requests.RequestException as e:
        raise RuntimeError(f"Request failed for {url}: {e}") from e

    try:
        data = resp.json()
    except ValueError as e:
        raise RuntimeError(f"Non-JSON response from {url}") from e

    if not data.get("success", False):
        # CKAN usually returns {"success": false, "error": {...}}
        raise RuntimeError(f"CKAN action failed for {url}: {data.get('error')}")
    return data


def fetch_all_organizations(base_url: str, page_size: int = 200) -> List[OrgRow]:
    """
    Fetch organizations with dataset counts.
    Uses pagination via limit/offset to be safe on instances that cap results.
    """
    out: List[OrgRow] = []
    offset = 0

    while True:
        params = {
            "all_fields": True,
            "include_dataset_count": True,
            "limit": page_size,
            "offset": offset,
        }
        data = ckan_action_get(base_url, "organization_list", params=params)
        result = data.get("result", [])

        # result should be list[dict] when all_fields=true; else list[str]
        if not isinstance(result, list) or len(result) == 0:
            break

        # If the API returned names only, that means all_fields might not be honored on that instance.
        # We fail with a clear error so the user can adjust base URL / params.
        if isinstance(result[0], str):
            raise RuntimeError(
                "organization_list returned only organization names (strings), not objects. "
                "This instance may not allow all_fields=true via GET, or parameters differ. "
                "Try another base URL or consult the portal's API docs."
            )

        for org in result:
            title = (org.get("title") or org.get("display_name") or org.get("name") or "").strip()
            name = (org.get("name") or "").strip()
            # CKAN uses package_count for dataset counts when include_dataset_count=true
            count = org.get("package_count", 0)
            try:
                count_int = int(count)
            except Exception:
                count_int = 0

            if title and name:
                out.append(OrgRow(name=name, title=title, package_count=count_int))

        # Pagination stop condition
        if len(result) < page_size:
            break
        offset += page_size

    return out


def build_top_n_df(orgs: List[OrgRow], top_n: int = 10) -> pd.DataFrame:
    df = pd.DataFrame([{"department": o.title, "dataset_count": o.package_count, "org_name": o.name} for o in orgs])
    if df.empty:
        return df

    # Some org titles can repeat; aggregate defensively
    df = (
        df.groupby(["department", "org_name"], as_index=False)["dataset_count"]
        .max()
        .sort_values("dataset_count", ascending=False)
        .head(top_n)
        .sort_values("dataset_count", ascending=True)  # for barh (largest at bottom)
        .reset_index(drop=True)
    )
    return df


import textwrap

def plot_barh(df: pd.DataFrame, out_png: str, title: str) -> None:
    fig, ax = plt.subplots(figsize=(12, 7))

    ax.barh(df["department"], df["dataset_count"])
    ax.set_xlabel("Number of published datasets")
    ax.set_ylabel("Department / Organization")

    wrapped_title = "\n".join(textwrap.wrap(title, width=55))
    ax.set_title(wrapped_title, pad=14)

    for i, v in enumerate(df["dataset_count"].tolist()):
        ax.text(v, i, f"  {v}", va="center")

    fig.tight_layout()
    fig.savefig(out_png, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description="Top Canadian federal departments by published dataset count (CKAN).")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help=f"CKAN Action API base URL (default: {DEFAULT_BASE_URL})")
    parser.add_argument("--top", type=int, default=10, help="How many departments to show (default: 10)")
    parser.add_argument("--outdir", default="out", help="Output directory (default: out)")
    parser.add_argument("--page-size", type=int, default=200, help="Pagination size for organization_list (default: 200)")
    args = parser.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    out_csv = os.path.join(args.outdir, "top_departments.csv")
    out_png = os.path.join(args.outdir, "top_departments.png")

    print(f"Fetching organizations from: {args.base_url}")
    orgs = fetch_all_organizations(args.base_url, page_size=args.page_size)

    if not orgs:
        raise RuntimeError("No organizations returned. The API base URL may be wrong, or the portal is unavailable.")

    df = build_top_n_df(orgs, top_n=args.top)
    if df.empty:
        raise RuntimeError("Built an empty result table. This usually indicates missing package_count fields.")

    df.to_csv(out_csv, index=False)
    plot_barh(
        df,
        out_png,
        title=f"Top {args.top} Canadian Federal Departments by Published Dataset Count",
    )

    print("\nDone.")
    print(f"- CSV: {out_csv}")
    print(f"- Chart: {out_png}")
    print("\nTop results:")
    print(df.sort_values("dataset_count", ascending=False).to_string(index=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
