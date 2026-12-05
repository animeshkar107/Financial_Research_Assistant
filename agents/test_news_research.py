
from data_retrieval_agent import DataRetrievalAgent
from news_research_agent import NewsResearchAgent


data_agent = DataRetrievalAgent()
news_agent = NewsResearchAgent()

# Retrieve company details
company = data_agent.get_company_data("AAPL")

if not company["success"]:
    print("Company data error:", company["error"])
    raise SystemExit

# Retrieve company news
news_result = news_agent.get_company_news("AAPL", limit=5)

if not news_result["success"]:
    print("News retrieval error:", news_result["error"])
    raise SystemExit

print("\n===== RETRIEVED FINANCIAL NEWS =====")

for index, article in enumerate(news_result["news"], start=1):
    print(f"\nArticle {index}:")
    print("Headline:", article["headline"])
    print("Source:", article["source"])
    print("URL:", article["url"])

# Analyse the retrieved news
analysis = news_agent.analyze_news(
    company["company_name"],
    company["symbol"],
    news_result["news"]
)

if analysis["success"]:
    print("\n===== AI NEWS ANALYSIS =====")
    print(analysis["analysis"])
else:
    print("AI Analysis Error:", analysis["error"])
