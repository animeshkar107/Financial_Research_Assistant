
from data_retrieval_agent import DataRetrievalAgent

agent = DataRetrievalAgent()

result = agent.get_company_data("AAPL")

if result["success"]:
    print("Company:", result["company_name"])
    print("Symbol:", result["symbol"])
    print("Sector:", result["sector"])
    print("Current Price:", result["current_price"])
    print("Market Cap:", result["market_cap"])
    print("Historical Records:", len(result["history"]))
else:
    print("Error:", result["error"])
