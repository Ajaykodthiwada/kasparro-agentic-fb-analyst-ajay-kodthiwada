# kasparro-agentic-fb-analyst-ajay-kodthiwada

Applied AI Engineer assignment solution for Kasparro.AI – Agentic Facebook Ads Analyst (Undergarments dataset).

## ⚙️ Setup Instructions

Create and activate virtual environment:
```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Ensure the dataset exists at:
```
data/synthetic_fb_ads_undergarments.csv
```

## ▶️ Run the Pipeline
```bash
python main.py
```

This generates:
- reports/insights.json
- reports/creatives.json
- reports/report.md
