# Canadian Open Data: Department Publishing Rankings

A Python-based analysis tool that ranks Government of Canada departments by their dataset publication activity on the official Open Data portal. This project demonstrates programmatic interaction with the CKAN API to quantify departmental contributions to open government initiatives.

---

## Overview

This tool queries the Government of Canada's Open Data portal via the CKAN Action API, aggregates dataset counts by publishing organization, and generates both tabular and visual outputs ranking the top contributors. The analysis provides insight into which federal departments are most actively participating in Canada's open data ecosystem.

---

## Motivation

Open data initiatives depend on sustained engagement across government entities. This project:

- **Quantifies transparency efforts** across federal departments
- **Identifies publication leaders** in Canada's open government landscape  
- **Demonstrates API-driven analysis** suitable for civic tech and data governance research
- **Serves as a portfolio piece** showcasing data engineering and visualization skills

---

## Technical Approach

**Data Source:** [Government of Canada Open Data Portal](https://open.canada.ca/)  
**API:** CKAN Action API (`organization_list` endpoint with `all_fields=true`)  
**Key Metric:** `package_count` field per organization

The analysis pipeline:

1. Fetches all publishing organizations from the CKAN API
2. Extracts and validates dataset counts per department
3. Ranks organizations by publication volume
4. Outputs top N departments (default: 10) as CSV and visualization

---

## Repository Structure

```
CanadaDataTopTenOrgs/
├── p.py                    # Main analysis script
├── requirements.txt        # Python dependencies
├── out/                    # Generated outputs
│   ├── top_departments.csv # Ranked results table
│   └── top_departments.png # Bar chart visualization
└── README.md
```

---

## Setup

**Prerequisites:** Python 3.8+

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# OR
.venv\Scripts\activate     # Windows
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Usage

Execute from project root:

```bash
python p.py
```

**Outputs:**
- `out/top_departments.csv` — Ranked list with dataset counts
- `out/top_departments.png` — Horizontal bar chart

**Optional Arguments:**
- Customize result count or API endpoint via CLI flags (see `python p.py --help`)

---

## Visualization

The generated chart features:
- Horizontal bars for improved label readability
- Descending sort by dataset count
- Automatic text wrapping for long department names
- Publication-ready styling with clear axis labels

---

## Technical Skills Demonstrated

- **API Integration:** RESTful consumption of CKAN endpoints
- **Data Processing:** Aggregation, sorting, and validation of structured data
- **Visualization:** Matplotlib customization for clarity and aesthetics
- **Software Engineering:** Virtual environments, dependency management, project organization
- **Domain Knowledge:** Understanding of open data governance and CKAN architecture

---

## Limitations

- **Quantity ≠ Quality:** Dataset count doesn't reflect data quality, freshness, or usability
- **Snapshot Analysis:** Results represent a point-in-time view
- **Naming Variance:** Organizational naming may be inconsistent across CKAN instances
- **Scope:** Limited to federal departments; excludes provincial/municipal data

---

## Future Enhancements

- Time-series tracking of publication trends
- Metadata quality scoring per department
- Dataset category breakdown by organization
- Automated change detection and alerting

---

## License

This project is released for educational and portfolio purposes. Data accessed from the Government of Canada Open Data portal is subject to the [Open Government License - Canada](https://open.canada.ca/en/open-government-licence-canada).

---

## Author

**Mycole Brown**  
B.S. Computer Science  
[GitHub](https://github.com/yourusername) | [LinkedIn](https://linkedin.com/in/yourprofile)

---

*For questions or collaboration inquiries, please open an issue or reach out directly.*