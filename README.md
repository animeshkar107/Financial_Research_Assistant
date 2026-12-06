# Financial Research Assistant

An AI-powered, multi-agent financial research application built with Django. It retrieves financial data, analyzes market metrics, researches relevant news, and generates structured research reports in PDF format.

## Overview

The Financial Research Assistant simplifies financial research by combining multiple specialized AI agents into a single workflow. Users can search for publicly traded companies and perform different types of financial research through a web-based dashboard.

The application uses financial data from Yahoo Finance and AI-powered analysis through OpenRouter.

## Key Features

- **Company Research:** Retrieve company information and analyze relevant company details.
- **Market Analysis:** Examine market-related information and available industry news.
- **Financial Analysis:** Retrieve and analyze financial metrics and historical market data.
- **News Research:** Collect and summarize relevant company or market news.
- **Comprehensive Research:** Combine multiple research categories into one workflow.
- **PDF Report Generation:** Generate downloadable PDF research reports.
- **Research History:** Access previously saved research records.
- **Agent Workflow Logs:** Track the execution status of individual agents.
- **Web Dashboard:** Perform research and view results through a Django interface.

## Multi-Agent Architecture

The project uses specialized agents coordinated through a central research workflow.

| Agent | Responsibility |
|---|---|
| Data Retrieval Agent | Retrieves company and financial market data |
| Metrics Analysis Agent | Calculates and analyzes financial metrics |
| News Research Agent | Retrieves and analyzes relevant news |
| Report Generation Agent | Generates structured PDF reports |
| Research Workflow | Coordinates the agents and manages execution |

### Workflow

1. User enters a company name or stock symbol.
2. User selects a research category and time period.
3. The research workflow coordinates the required agents.
4. Agents retrieve and process the relevant information.
5. Results are prepared and displayed on the dashboard.
6. A PDF report is generated when report generation is successful.
7. Research records are saved for future reference.

## Supported Research Categories

- **Company:** Company information and related research.
- **Market:** Market-related analysis and relevant news.
- **Financial:** Financial metrics and historical data analysis.
- **News:** Relevant company or market news.
- **All:** Comprehensive research combining the supported categories.

## Technologies Used

- **Programming Language:** Python
- **Backend Framework:** Django
- **AI Integration:** OpenRouter API
- **Financial Data:** Yahoo Finance (`yfinance`)
- **PDF Generation:** ReportLab
- **Frontend:** HTML, CSS, JavaScript
- **Database:** SQLite
- **Environment Management:** Python Virtual Environment
- **Version Control:** Git and GitHub

## Project Structure

```text
Financial-Research-Assistant/
│
├── agents/
│   ├── data_retrieval_agent.py
│   ├── metrics_analysis_agent.py
│   ├── news_research_agent.py
│   ├── report_generation_agent.py
│   └── test_*.py
│
├── financial_assistant/
│   ├── financial_assistant/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   │
│   ├── research/
│   │   ├── migrations/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── page_views.py
│   │   └── urls.py
│   │
│   ├── templates/
│   │   └── research/
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   └── manage.py
│
├── workflow/
│   └── research_workflow.py
│
├── reports/
├── requirements.txt
├── test_report_generation.py
├── test_research_workflow.py
├── workflow_output.txt
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/Financial-Research-Assistant.git
cd Financial-Research-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv myvenv
```

Activate it on Windows:

```powershell
myvenv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file inside the `financial_assistant` directory.

Add your OpenRouter API key:

```env
OPENROUTER_API_KEY=your_api_key_here
```

Replace the placeholder with your own API key. Never upload your actual `.env` file to GitHub.

### 5. Apply database migrations

```bash
python financial_assistant/manage.py migrate
```

### 6. Start the development server

```bash
python financial_assistant/manage.py runserver
```

Open the application in your browser:

```text
http://127.0.0.1:8000/
```

## Testing

The project includes test scripts for individual agents, report generation, and the overall research workflow.

Run the workflow tests:

```bash
python test_research_workflow.py
```

Run the report generation tests:

```bash
python test_report_generation.py
```

## Important Notes

- The application is intended for financial research and informational purposes.
- It does not execute trades or automatically make investment decisions.
- Financial information depends on the availability and accuracy of external data sources.
- AI-generated summaries may require independent verification.
- Company searches require supported publicly traded stock symbols.
- An OpenRouter API key is required for AI-powered features.

## Future Improvements

- Human approval checkpoints for consequential actions.
- Additional financial data sources.
- Expanded error handling and validation.
- More comprehensive automated testing.
- Improved financial visualizations and analysis.

## Disclaimer

This project is developed for educational and research purposes. It does not provide personalized financial advice, investment recommendations, or guaranteed predictions of market performance.

## Author

**Animesh Kar**

B.Tech Computer Science and Engineering

GitHub: [YOUR_GITHUB_USERNAME](https://github.com/YOUR_GITHUB_USERNAME)
