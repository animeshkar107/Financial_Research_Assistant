
from workflow.research_workflow import ResearchWorkflow
from agents.report_generation_agent import ReportGenerationAgent


workflow = ResearchWorkflow()

print("Running financial research...")

company_query = input("Enter company name or stock symbol: ")

result = workflow.run_research(company_query)

if result["status"] not in ["completed", "partially_completed"]:
    print("Research failed.")
    raise SystemExit

report_agent = ReportGenerationAgent()

report = report_agent.generate_report(result)

if report["success"]:

    print("\nPDF REPORT GENERATED SUCCESSFULLY")
    print("Filename:", report["filename"])
    print("Location:", report["file_path"])

else:

    print("\nREPORT GENERATION FAILED")
    print(report["error"])
