# BizMind-AI
Project title : BizMind — Local Agentic AI Business Analyst   Local-first agentic AI business intelligence platform featuring autonomous tool selection, deterministic financial analytics, interactive dashboards and transparent execution traces powered by Qwen3 and Ollama.

# BizMind — Agentic AI Business Intelligence Platform


![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white)
![Qwen3](https://img.shields.io/badge/Qwen3-615CED?style=for-the-badge)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)


![Tests](https://img.shields.io/badge/Tests-16%20Passed-brightgreen?style=for-the-badge)

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Programming Language | Python 3.11 | Core application development |
| Large Language Model | Qwen3 4B | Natural-language understanding and tool selection |
| Inference Engine | Ollama | Local LLM deployment and inference |
| Agent Orchestration | Custom Python Framework | Function calling and multi-step tool execution |
| Data Processing | Pandas, NumPy | Data cleaning and feature engineering |
| Analytical Engine | Pandas | Deterministic financial calculations |
| User Interface | Streamlit | Interactive business intelligence dashboard |
| Data Visualization | Plotly | Interactive charts and performance analysis |
| Testing | Pytest | Automated software testing |
| Communication | Ollama Python SDK, JSON | Structured model and tool communication |
| Version Control | Git, GitHub | Source code management |

BizMind is a local-first, AI-powered business intelligence
platform that transforms raw sales data into actionable
business insights through natural-language interactions.

Unlike conventional dashboards, BizMind integrates a local
large language model with deterministic Python analytical
tools, enabling dynamic tool selection, multi-step business
analysis and evidence-based financial insights.

The platform allows users to upload CSV datasets, explore
financial KPIs, analyze product and regional performance,
identify profitability declines and interact with an AI
business analyst.

Powered by Qwen3 and Ollama, BizMind performs LLM inference
locally without requiring paid cloud AI APIs.

## Problem Statement

Traditional business intelligence tools often require
technical expertise to analyze datasets and interpret
complex financial metrics. General-purpose AI chatbots
may also generate inaccurate financial calculations.

BizMind addresses these challenges by combining agentic AI
with deterministic data analytics, allowing users to
investigate business performance using natural language
while maintaining transparent tool execution records.

<img width="1086" height="2192" alt="image" src="https://github.com/user-attachments/assets/9767f493-547a-4550-9eed-d7818c46d2f0" />


## Key Features

### Agentic AI
- Autonomous analytical tool selection using Qwen3.
- Dynamic function calling and multi-step tool orchestration.
- Natural-language business analysis.
- Argument normalization and execution guardrails.

### Business Intelligence
- Interactive financial KPI dashboard.
- Product, category and regional performance analysis.
- Monthly revenue and profitability trends.
- Automated profit decline and margin alerts.

### Data Processing
- Dynamic CSV dataset upload.
- Automated data validation and cleaning.
- Vectorized financial calculations using Pandas.
- Downloadable processed datasets.

### Local AI Deployment
- Local LLM inference using Ollama.
- Quantized Qwen3 model with CPU inference.
- No paid cloud LLM API dependency.
- Local processing for improved data privacy.

### Reliability and Transparency
- Deterministic financial calculations.
- Transparent AI tool execution logs.
- Runtime argument validation.
- Bounded agent execution loops.
- Automated testing using Pytest.



## Installation and Setup

### Prerequisites

- Python 3.11
- Git
- Ollama
- Recommended RAM: 16 GB
- GPU optional (CPU inference supported)

### 1. Clone the Repository

```bash
git clone https://github.com/guvalashruthi/BizMind-AI.git
cd BizMind-AI
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the Local LLM

Download and install Ollama from:
https://ollama.com/download

Download the Qwen3 model:

```bash
ollama pull qwen3:4b-instruct-2507-q4_K_M
```

Create the custom BizMind model:

```bash
ollama create bizmind-cpu -f Modelfile
```

Verify the model:

```bash
ollama run bizmind-cpu
```

### 5. Launch the Application

```bash
python -m streamlit run app.py
```

Open the application at:

http://localhost:8501

### 6. Run the CLI Agent (Optional)

```bash
python -m agent.core
```



### 7. Run Automated Tests

```bash
python -m pytest -v
```


## Application Screenshots

### 1. Executive Dashboard

Monitor key financial metrics, including total revenue,
gross profit, profit margin and total orders.

![Executive Dashboard](screenshots/overview.png)

### 2. Performance Analytics

Explore product and regional performance through
interactive visualizations and ranking metrics.

![Performance Analytics](screenshots/performance.png)

### 3. Automated Business Insights

Identify profitability declines and margin deterioration
through deterministic analytical rules.

![Business Insights](screenshots/insights.png)

### 4. Agentic AI Business Analyst

Interact with a local AI agent that dynamically selects
analytical tools and provides data-driven business insights
with transparent execution traces.

![AI Business Analyst](screenshots/ai-analyst.png)

### 5. Dataset Workspace

Upload, validate, clean, explore and export business datasets.

![Dataset Workspace](screenshots/dataset.png)



## Testing and Reliability

BizMind uses Pytest to validate the correctness and
reliability of its analytical engine.

### Verified Test Coverage

- Dataset schema validation.
- Data cleaning and invalid record handling.
- Financial metric calculations.
- Product and regional performance analysis.
- Monthly trend calculations.
- Profitability decline detection.

### Agent Reliability Mechanisms

- Tool argument normalization.
- Runtime parameter validation.
- Restricted analytical tool registry.
- Maximum agent iteration limits.
- Maximum tool execution limits.
- Transparent tool execution traces.
- Dataset-specific analytical tools.

### Run Tests

```bash
python -m pytest -v
```

## Current Limitations

- Local CPU inference may introduce response latency.
- Small language models may produce inaccurate interpretations.
- CSV datasets must follow the supported sales data schema.
- Profitability alerts use rule-based detection.
- Limited context window for complex analytical investigations.
- Chat history is displayed, but questions are processed independently.

## Future Enhancements

- Multi-agent collaboration for specialized business analysis.
- Predictive sales forecasting.
- Machine learning-based anomaly detection.
- Natural-language-to-SQL integration.
- Conversational memory and contextual reasoning.
- Automated PDF business intelligence reports.
- Retrieval-Augmented Generation (RAG).
- Excel and database integration.
- Model Context Protocol (MCP) integration.
- Authentication and role-based access control.
- Cloud deployment and scalable inference.

  
### Test Results

| Test Suite | Total | Passed | Failed |
|---|---:|---:|---:|
| Agent Reliability | 8 | 8 | 0 |
| Analytical Engine | 8 | 8 | 0 |
| **Total** | **16** | **16** | **0** |

- Test pass rate: 100%
- Execution time: 5.29 seconds
- Python version: 3.11.9
- Testing framework: Pytest 9.2.0
- Test environment: Windows

All 16 automated tests passed successfully
during local verification on January 1, 2027.


## Author

**Guvala Shruthi**

B.Tech - Computer Science and Engineering

CVR College of Engineering, Hyderabad, India

Interests: Agentic AI, Artificial Intelligence,
Machine Learning and Full-Stack Development.

---

If you find this project useful, consider giving
the repository a star.

