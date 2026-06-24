# GenAI-Powered Business Intelligence Assistant

A portfolio-ready BI assistant that turns natural-language business questions into SQL, runs them against campaign data, and returns dashboard insights.

## What It Demonstrates

- Natural language analytics workflow for business users
- SQL generation from questions such as "Which campaign generated highest ROI?"
- Python-based data pipeline using SQLite and pandas
- Interactive dashboard experience inspired by Power BI
- Optional GPT/LangChain integration when API keys are available
- Safe local fallback so the project works without paid services

## Tech Stack

- Python
- SQL / SQLite
- Streamlit
- Plotly
- OpenAI GPT
- LangChain

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Then ask questions like:

- Which campaign generated highest ROI?
- Show revenue by channel.
- What is the cost per acquisition by campaign?
- Which region had the best conversion rate?

## OpenAI Setup

The app works without an API key by using a local rule-based SQL generator. To enable GPT-powered SQL generation:

```bash
set OPENAI_API_KEY=your_api_key_here
```

## Resume Bullets

- Built a GenAI-powered analytics assistant enabling natural-language querying of business datasets.
- Automated SQL generation and dashboard insights using GPT and LangChain.
- Reduced manual reporting effort through AI-driven analytics workflows.

