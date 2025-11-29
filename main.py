import json
from pathlib import Path

import pandas as pd


def load_data(csv_path: Path) -> pd.DataFrame:
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found at {csv_path}")
    df = pd.read_csv(csv_path)
    return df


def compute_overall_metrics(df: pd.DataFrame) -> dict:
    # Try to handle a few common column names, but keep it simple.
    # You MAY need to adjust column names to match your CSV.
    col_map = {
        "spend": None,
        "impressions": None,
        "clicks": None,
        "purchases": None,
        "revenue": None,
    }

    lower_cols = {c.lower(): c for c in df.columns}
    for key in col_map:
        if key in lower_cols:
            col_map[key] = lower_cols[key]

    spend_col = col_map["spend"]
    impr_col = col_map["impressions"]
    clicks_col = col_map["clicks"]
    purchases_col = col_map["purchases"]
    revenue_col = col_map["revenue"]

    metrics = {}
    if spend_col is not None:
        total_spend = float(df[spend_col].sum())
        metrics["total_spend"] = round(total_spend, 2)
    if impr_col is not None:
        total_impr = float(df[impr_col].sum())
        metrics["total_impressions"] = int(total_impr)
    if clicks_col is not None:
        total_clicks = float(df[clicks_col].sum())
        metrics["total_clicks"] = int(total_clicks)
    if purchases_col is not None:
        total_purch = float(df[purchases_col].sum())
        metrics["total_purchases"] = int(total_purch)
    if revenue_col is not None:
        total_rev = float(df[revenue_col].sum())
        metrics["total_revenue"] = round(total_rev, 2)

    # Derived metrics
    if "total_clicks" in metrics and "total_spend" in metrics and metrics["total_clicks"] > 0:
        metrics["cpc"] = round(metrics["total_spend"] / metrics["total_clicks"], 3)
    if "total_clicks" in metrics and "total_impressions" in metrics and metrics["total_impressions"] > 0:
        metrics["ctr"] = round((metrics["total_clicks"] / metrics["total_impressions"]) * 100, 3)
    if "total_purchases" in metrics and "total_clicks" in metrics and metrics["total_clicks"] > 0:
        metrics["cvr"] = round((metrics["total_purchases"] / metrics["total_clicks"]) * 100, 3)
    if "total_revenue" in metrics and "total_spend" in metrics and metrics["total_spend"] > 0:
        metrics["roas"] = round(metrics["total_revenue"] / metrics["total_spend"], 3)

    return metrics


def compute_platform_metrics(df: pd.DataFrame) -> dict:
    # Guess a "platform" column; adjust if needed.
    platform_col = None
    for candidate in ["platform", "channel", "site"]:
        for c in df.columns:
            if c.lower() == candidate:
                platform_col = c
                break
        if platform_col:
            break

    if platform_col is None:
        return {}

    results = {}
    for platform, sub in df.groupby(platform_col):
        metrics = compute_overall_metrics(sub)
        results[str(platform)] = metrics
    return results


def generate_insights_dict(df: pd.DataFrame) -> dict:
    insights = {}
    insights["overall_metrics"] = compute_overall_metrics(df)
    insights["by_platform"] = compute_platform_metrics(df)
    # You can extend this later with: best_campaigns, worst_campaigns, etc.
    insights["notes"] = [
        "These insights are auto-generated from the raw Facebook ads dataset.",
        "Column names were inferred; please adjust mapping in the code if needed."
    ]
    return insights


def generate_creatives_from_insights(insights: dict) -> list:
    overall = insights.get("overall_metrics", {})
    roas = overall.get("roas")

    base_reason = "Based on current performance metrics from the undergarments ads dataset."
    if roas is not None:
        base_reason += f" Overall ROAS is approximately {roas}x."

    creatives = [
        {
            "id": 1,
            "objective": "Drive purchases of comfort undergarments",
            "target_audience": "Women aged 18-35 in urban areas",
            "angle": "Everyday comfort + breathable fabric",
            "primary_text": "All-day comfort starts underneath. Try our ultra-soft, breathable undergarments designed for long workdays and late-night plans.",
            "headline": "Comfort That Moves With You",
            "platform_recommendation": "Facebook + Instagram Feed",
            "reason": base_reason + " Focused on broad audience awareness with a comfort-first message."
        },
        {
            "id": 2,
            "objective": "Retarget cart abandoners and website visitors",
            "target_audience": "Warm audience – recent website visitors and add-to-cart users",
            "angle": "Social proof + limited-time offer",
            "primary_text": "You were so close 👀 Thousands already switched to our best-selling undergarments. Complete your purchase now and unlock an exclusive discount.",
            "headline": "Still Thinking About Comfort?",
            "platform_recommendation": "Instagram Stories + Facebook Retargeting",
            "reason": base_reason + " Retargeting typically yields stronger ROAS; this creative leans on urgency and social proof."
        },
        {
            "id": 3,
            "objective": "Upsell higher AOV bundles",
            "target_audience": "Existing customers from last 90 days",
            "angle": "Bundle savings + premium feel",
            "primary_text": "Love our undergarments? Upgrade to our premium comfort bundle and save more on every piece – softness, stretch, and support in one pack.",
            "headline": "Upgrade Your Top Drawer",
            "platform_recommendation": "Facebook Custom Audiences",
            "reason": base_reason + " Designed for high-intent buyers to increase average order value."
        }
    ]
    return creatives


def save_json(data, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def build_markdown_report(insights: dict, creatives: list, output_path: Path):
    lines = []
    lines.append("# Kasparro Agentic FB Analyst – Undergarments Campaign Report")
    lines.append("")
    lines.append("## 1. High-level Performance Summary")
    overall = insights.get("overall_metrics", {})
    if overall:
        lines.append("- Total Spend: {}".format(overall.get("total_spend", "N/A")))
        lines.append("- Total Revenue: {}".format(overall.get("total_revenue", "N/A")))
        lines.append("- ROAS: {}".format(overall.get("roas", "N/A")))
        lines.append("- CTR (%): {}".format(overall.get("ctr", "N/A")))
        lines.append("- CVR (%): {}".format(overall.get("cvr", "N/A")))
    else:
        lines.append("Overall metrics could not be computed – please verify column names in the CSV.")

    lines.append("")
    lines.append("## 2. Platform-level Insights")
    by_platform = insights.get("by_platform", {})
    if by_platform:
        for platform, m in by_platform.items():
            lines.append(f"### {platform}")
            lines.append(f"- Spend: {m.get('total_spend', 'N/A')}")
            lines.append(f"- Revenue: {m.get('total_revenue', 'N/A')}")
            lines.append(f"- ROAS: {m.get('roas', 'N/A')}")
            lines.append(f"- CTR (%): {m.get('ctr', 'N/A')}")
            lines.append(f"- CVR (%): {m.get('cvr', 'N/A')}")
            lines.append("")
    else:
        lines.append("Platform breakdown not available – `platform` column not found.")

    lines.append("## 3. Recommended Creatives")
    if creatives:
        for c in creatives:
            lines.append(f"### Creative #{c.get('id')}: {c.get('headline')}")
            lines.append(f"- Objective: {c.get('objective')}")
            lines.append(f"- Target Audience: {c.get('target_audience')}")
            lines.append(f"- Angle: {c.get('angle')}")
            lines.append(f"- Platform Recommendation: {c.get('platform_recommendation')}")
            lines.append("")
            lines.append("**Primary Text**")
            lines.append("")
            lines.append(c.get("primary_text", ""))
            lines.append("")
            lines.append("**Why this creative**")
            lines.append("")
            lines.append(c.get("reason", ""))
            lines.append("")
    else:
        lines.append("No creatives were generated.")

    lines.append("## 4. Next Steps")
    lines.append("- Validate column mappings in the code against the raw CSV.")
    lines.append("- Refine segments (e.g., audience_type, creative_type, device) once columns are confirmed.")
    lines.append("- Optionally, plug this pipeline into a live LLM for dynamic creative generation and evaluation.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    base_dir = Path(__file__).resolve().parent
    data_path = base_dir / "data" / "synthetic_fb_ads_undergarments.csv"
    reports_dir = base_dir / "reports"

    df = load_data(data_path)
    insights = generate_insights_dict(df)
    creatives = generate_creatives_from_insights(insights)

    save_json(insights, reports_dir / "insights.json")
    save_json(creatives, reports_dir / "creatives.json")
    build_markdown_report(insights, creatives, reports_dir / "report.md")

    print("Generated:")
    print(f"- {reports_dir / 'insights.json'}")
    print(f"- {reports_dir / 'creatives.json'}")
    print(f"- {reports_dir / 'report.md'}")


if __name__ == "__main__":
    main()
