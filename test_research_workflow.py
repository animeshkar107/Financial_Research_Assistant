
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from workflow.research_workflow import ResearchWorkflow


workflow = ResearchWorkflow()

result = workflow.run_research("AAPL")


print("\n========== RESEARCH RESULTS ==========")

print("Company:", result["symbol"])
print("Workflow Status:", result["status"])

if result["metrics"]:
    print("\n--- FINANCIAL METRICS ---")

    for key, value in result["metrics"].items():
        print(f"{key}: {value}")

if result["news"]:
    print("\n--- NEWS ARTICLES ---")

    for article in result["news"]["news"]:
        print("Headline:", article["headline"])
        print("Source:", article["source"])
        print("URL:", article["url"])
        print()

if result["news_analysis"]:
    print("\n--- AI NEWS ANALYSIS ---")
    print(result["news_analysis"]["analysis"])

print("\n--- EXECUTION LOGS ---")

for log in result["logs"]:
    print(log)
