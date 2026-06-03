# Enterprise AI Data Analyst

## Overview

Enterprise AI Data Analyst is an AI-powered conversational analytics platform that enables business users to interact with enterprise data using natural language instead of SQL.

The system combines Large Language Models (LLMs), custom multi-agent orchestration, Databricks analytics, and conversational business intelligence to transform complex analytical workflows into a simple chat-based experience.

Users can ask questions such as:

* What are the top-selling product categories?
* Which sellers generate the highest revenue?
* What trends can be observed in monthly sales?
* Why are specific product categories outperforming others?

The platform automatically:

* Understands user intent
* Selects relevant database tables
* Generates SQL queries
* Retrieves data from Databricks
* Generates business insights
* Produces visual analytics
* Maintains conversational context

This allows non-technical business users to perform advanced analytics without writing SQL or navigating complex BI tools.

---

## Key Features

### Conversational Analytics

Query enterprise data using natural language.

Example:

```text
What are the top 10 product categories by total sales revenue?
```

---

### Multi-Agent Architecture

The system uses specialized agents to perform different analytical tasks.

Agents include:

* Supervisor Agent
* Table Selection Agent
* SQL Generation Agent
* Summary Agent
* Assistant Agent

---

### Dynamic Schema-Aware SQL Generation

Instead of hardcoded schemas, the platform dynamically identifies relevant tables and generates optimized SQL queries based on user intent.

---

### Databricks Integration

The platform directly queries Databricks Delta Tables and returns business-ready results.

---

### Conversational Memory

Supports follow-up questions such as:

```text
User:
What product has the most orders?

AI:
Product X

User:
What category is that product?
```

The system resolves contextual references automatically.

---

### Business Insight Generation

Instead of returning raw data, the platform generates business-oriented explanations and recommendations.

Example:

```text
The Electronics category contributes 35% of total revenue, indicating strong customer demand and market penetration.
```

---

### Data Visualization

Automatically generates charts and visual summaries from analytical results.

Supported chart types:

* Bar Charts
* Line Charts
* Trend Visualizations

---

### SQL Explainability

Displays:

* Generated SQL
* Query Results
* Business Insights

This improves transparency and trust.

---

## System Architecture

The platform uses a custom graph-based multi-agent workflow engine.

### Agent Workflow

![Agent Workflow](docs/data_flow_diagram.drawio.png)

### Execution Flow

```text
Business User
      │
      ▼
Streamlit Frontend
      │
      ▼
FastAPI Backend
      │
      ▼
Supervisor Agent
      │
      ▼
Table Selection Agent
      │
      ▼
SQL Generation Agent
      │
      ▼
Databricks
      │
      ▼
Summary Agent
      │
      ▼
Assistant Agent
      │
      ▼
Business Response
```

---

## Multi-Agent Components

### Supervisor Agent

Responsibilities:

* Understand user intent
* Select workflow path
* Coordinate agent execution

---

### Table Selection Agent

Responsibilities:

* Discover relevant tables
* Reduce prompt complexity
* Improve SQL generation accuracy

---

### SQL Generation Agent

Responsibilities:

* Convert natural language into SQL
* Use schema-aware prompting
* Generate optimized analytical queries

---

### Summary Agent

Responsibilities:

* Analyze returned results
* Generate business insights
* Explain trends and patterns

---

### Assistant Agent

Responsibilities:

* Generate final conversational response
* Handle follow-up questions
* Maintain business context

---

## Technology Stack

### Frontend

* Streamlit
* Plotly

### Backend

* FastAPI

### AI Layer

* OpenAI GPT Models
* Prompt Engineering
* Agent Orchestration

### Data Platform

* Databricks
* Delta Tables

### Data Processing

* Pandas

### Version Control

* Git
* GitHub

---

## Security Features

### SQL Safety Validation

The platform blocks potentially harmful SQL commands.

Blocked commands include:

```text
DELETE
DROP
UPDATE
INSERT
ALTER
TRUNCATE
```

---

### Schema-Constrained Query Generation

SQL generation is restricted to known schemas and tables to reduce hallucinations.

---

### Environment Variable Management

Sensitive credentials are stored securely using environment variables.

Examples:

```env
OPENAI_API_KEY

DATABRICKS_HOST
DATABRICKS_HTTP_PATH
DATABRICKS_TOKEN
```

---

### Read-Only Analytics Access

The platform is designed for analytical workloads and prevents data modification operations.

---

## Example Business Questions

### Revenue Analysis

```text
What are the top 10 product categories by total sales revenue?
```

### Seller Analysis

```text
Who are the top 20 sellers by total revenue?
```

### Trend Analysis

```text
Show monthly sales trends over the last year.
```

### Business Insights

```text
Why are the top-selling product categories outperforming the others?
```

### Executive Summary

```text
Provide a summary of the top 20 sellers and their revenue contribution.
```

---

## Project Structure

```text
project/
│
├── frontend/
│   ├── streamlit_app.py
│   └── custom.css
│
├── backend/
│   ├── routers/
│   ├── services/
│   ├── graph/
│   └── state/
│
├── docs/
│   └── data_flow_diagram.drawio.png
│
├── requirements.txt
│
└── README.md
```

---

## Future Enhancements

Planned improvements include:

* MCP (Model Context Protocol) integration
* Role-based access control
* Executive report generation
* Automated KPI monitoring
* Forecasting and predictive analytics
* Power BI Embedded integration
* Enterprise audit logging
* Multi-database support

---

## Business Value

The platform enables organizations to:

* Reduce dependency on SQL expertise
* Accelerate analytical workflows
* Enable self-service analytics
* Improve decision-making
* Increase accessibility of enterprise data
* Deliver AI-powered business intelligence

---

## Author

**Tharuka Harshajith**

AI Engineer | Data Science Engineer | Generative AI Enthusiast

Focused on:

* Agentic AI Systems
* Conversational Analytics
* Enterprise AI Solutions
* Data Science
* Databricks Analytics
* Generative AI Applications
