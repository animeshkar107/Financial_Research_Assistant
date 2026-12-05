
from data_retrieval_agent import DataRetrievalAgent
from metrics_analysis_agent import MetricsAnalysisAgent


data_agent = DataRetrievalAgent()
metrics_agent = MetricsAnalysisAgent()

# Retrieve company information
company_data = data_agent.get_company_data("AAPL")

if company_data["success"]:

    # Analyse historical stock data
    result = metrics_agent.analyze(company_data)

    if result["success"]:
        print("\n===== FINANCIAL METRICS ANALYSIS =====")

        for key, value in result.items():
            print(f"{key}: {value}")

    else:
        print("Analysis Error:", result["error"])

else:
    print("Data Retrieval Error:", company_data["error"])
