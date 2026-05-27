# aut-chat-llm-demo

This is a Vue.js version of the **AUT Chat with University Data MVP**.

The original project used a **React + Vite frontend**, **FastAPI backend**, **SQLite database**, and an LLM-powered natural-language-to-SQL workflow. This version keeps the same FastAPI backend and replaces the React frontend with **Vue 3 + Vite**.

The purpose of this version is to demonstrate practical full-stack development using **Vue.js, FastAPI, REST APIs, chart rendering, and AI-assisted data analytics**.

---

## Project Overview

This application allows users to ask natural-language questions about university enrolment data and receive:

- Generated SQL
- A result table
- A chart visualisation
- Dataset metadata
- Sample question shortcuts

Example questions:

```text
Show enrolments by faculty.
Show domestic and international enrolments by year.
Which programmes had the most students?
Show Computer Science enrolments by year.
How many international students were in the Economics programme by year for the last 5 years?
```

The backend converts the user's question into SQL, validates that the SQL is safe, runs it against the `enrolment_summary` table, and returns structured JSON to the Vue frontend.

---

## Why Vue.js Version

The original frontend was built with React. This Vue version was created to strengthen and demonstrate practical Vue.js skills for full-stack roles that require:

- Vue.js frontend development
- Python backend development
- FastAPI experience
- API integration
- Chart and table rendering
- Cloud-ready application structure
- Agile full-stack delivery

This version is especially useful for interview preparation because it shows how an existing React/FastAPI project can be converted into a Vue/FastAPI application.

---

## Tech Stack

### Frontend

- Vue 3
- Vite
- JavaScript
- Axios
- Chart.js
- vue-chartjs
- CSS

### Backend

- FastAPI
- Python
- SQLite
- OpenRouter / OpenAI-compatible SDK
- Uvicorn

### Database

- SQLite local database
- Main analytics table: `enrolment_summary`

### Deployment Options

- Render
- Cloud Run
- Railway
- Fly.io
- Any Docker-compatible platform

---

## Architecture

```text
Vue.js Frontend
   |
   | HTTP API calls
   v
FastAPI Backend
   |
   | Generate and validate SQL
   v
SQLite Database
   |
   | Query enrolment_summary
   v
FastAPI JSON Response
   |
   v
Vue Result Table + Chart
```

---

## Key Features

- Natural-language chat input
- Sample question buttons
- Vue 3 component-based frontend
- FastAPI REST API integration
- LLM-generated SQL
- SQL safety validation on backend
- Result table display
- Bar and line chart rendering
- Metadata summary card
- Loading and error states
- Clean project structure for maintainability

---

## Frontend Project Structure

```text
frontend-vue/
│
├── src/
│   ├── components/
│   │   ├── ChatInput.vue
│   │   ├── SampleQuestions.vue
│   │   ├── ResultTable.vue
│   │   ├── ResultChart.vue
│   │   └── MetadataCard.vue
│   │
│   ├── services/
│   │   └── api.js
│   │
│   ├── views/
│   │   └── DashboardView.vue
│   │
│   ├── App.vue
│   ├── main.js
│   └── style.css
│
├── .env
├── package.json
└── vite.config.js
```

---

## Component Responsibilities

### `DashboardView.vue`

Main page component.

Responsibilities:

- Holds page-level state
- Loads metadata from the backend
- Sends user questions to the backend
- Handles loading and error states
- Displays generated SQL, chart, table, and notes

### `ChatInput.vue`

Chat input component.

Responsibilities:

- Allows the user to type a natural-language question
- Uses `v-model`
- Emits the submitted question to the parent component

### `SampleQuestions.vue`

Sample question button component.

Responsibilities:

- Displays predefined question buttons
- Emits the selected question to the parent component

### `ResultTable.vue`

Result table component.

Responsibilities:

- Receives columns and rows as props
- Dynamically renders table headers and rows
- Handles empty result state

### `ResultChart.vue`

Chart component.

Responsibilities:

- Receives rows and chart configuration as props
- Uses `vue-chartjs` and `Chart.js`
- Supports bar and line charts

### `MetadataCard.vue`

Dataset summary component.

Responsibilities:

- Receives metadata from backend
- Displays dataset-level information in summary cards

---

## Backend API

The Vue frontend uses the same FastAPI backend endpoints.

### Health Check

```text
GET /api/health
```

Example response:

```json
{
  "status": "ok"
}
```

### Metadata

```text
GET /api/metadata
```

Example response:

```json
{
  "total_rows": 19094,
  "year_range": "2018-2023",
  "faculties": 4,
  "programmes": 20
}
```

### Chat Query

```text
POST /api/chat
```

Request:

```json
{
  "question": "Show enrolments by faculty."
}
```

Response:

```json
{
  "question": "Show enrolments by faculty.",
  "sql": "SELECT faculty, SUM(enrolled) AS total_students FROM enrolment_summary GROUP BY faculty ORDER BY total_students DESC",
  "columns": ["faculty", "total_students"],
  "rows": [
    {
      "faculty": "Science",
      "total_students": 4500
    },
    {
      "faculty": "Business",
      "total_students": 3900
    }
  ],
  "chart": {
    "type": "bar",
    "x": "faculty",
    "y": "total_students"
  },
  "note": null
}
```

---

## Vue Concepts Demonstrated

This project demonstrates the following Vue.js concepts:

### 1. Component-Based Design

The UI is broken into small reusable components such as:

```text
ChatInput
SampleQuestions
ResultTable
ResultChart
MetadataCard
```

This makes the frontend easier to maintain, test, and extend.

### 2. Composition API

The project uses Vue 3 Composition API features:

```text
ref
computed
onMounted
defineProps
defineEmits
defineModel
```

### 3. Props and Emits

Parent-to-child communication uses props.

Child-to-parent communication uses emits.

Example:

```text
DashboardView.vue passes loading state to ChatInput.vue
ChatInput.vue emits the submitted question back to DashboardView.vue
```

### 4. API Integration

The frontend calls the FastAPI backend using Axios.

All API calls are kept in:

```text
src/services/api.js
```

This keeps API logic separate from UI components.

### 5. Conditional Rendering

The UI handles:

```text
Loading state
Error state
Empty result state
Successful result state
```

### 6. Dynamic Table Rendering

The table does not hard-code columns. It renders based on the backend response:


### 7. Chart Rendering

The chart component uses backend-provided chart configuration:

```json
{
  "type": "bar",
  "x": "year",
  "y": "total_students"
}
```

This allows the frontend to render different chart types without hard-coded logic for every question.

---

## Local Setup

### 1. Start Backend

From the backend folder:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload --port 8000
```

Check backend:

```text
http://localhost:8000/api/health
```

---

### 2. Create Vue Frontend

```bash
npm create vite@latest frontend-vue
```

Choose:

```text
Vue
JavaScript
```

Then:

```bash
cd frontend-vue
npm install
npm install axios chart.js vue-chartjs
```

---

### 3. Configure Environment Variable

Create:

```text
frontend-vue/.env
```

Add:

```bash
VITE_API_BASE=http://localhost:8000
```

---

### 4. Start Vue Frontend

```bash
npm run dev
```

Open:

```text
http://localhost:5173
```

---

## Important Frontend Files

### `src/services/api.js`

```javascript
import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

export async function sendChatQuestion(question) {
  const response = await axios.post(`${API_BASE}/api/chat`, {
    question,
  });

  return response.data;
}

export async function fetchMetadata() {
  const response = await axios.get(`${API_BASE}/api/metadata`);
  return response.data;
}

export async function healthCheck() {
  const response = await axios.get(`${API_BASE}/api/health`);
  return response.data;
}
```

### `src/views/DashboardView.vue`

```vue
<script setup>
import { ref, onMounted } from "vue";
import ChatInput from "../components/ChatInput.vue";
import SampleQuestions from "../components/SampleQuestions.vue";
import ResultTable from "../components/ResultTable.vue";
import ResultChart from "../components/ResultChart.vue";
import MetadataCard from "../components/MetadataCard.vue";
import { sendChatQuestion, fetchMetadata } from "../services/api";

const question = ref("");
const result = ref(null);
const metadata = ref(null);
const loading = ref(false);
const error = ref("");

async function askQuestion(inputQuestion) {
  if (!inputQuestion || !inputQuestion.trim()) {
    error.value = "Please enter a question.";
    return;
  }

  loading.value = true;
  error.value = "";
  result.value = null;

  try {
    result.value = await sendChatQuestion(inputQuestion);
  } catch (err) {
    error.value =
      err.response?.data?.detail ||
      "Something went wrong while processing your question.";
  } finally {
    loading.value = false;
  }
}

async function loadMetadata() {
  try {
    metadata.value = await fetchMetadata();
  } catch {
    metadata.value = null;
  }
}

onMounted(() => {
  loadMetadata();
});
</script>

<template>
  <main class="page">
    <section class="hero">
      <h1>AUT Chat with University Data</h1>
      <p>
        Ask natural-language questions about university enrolment data and get
        SQL-powered results with tables and charts.
      </p>
    </section>

    <MetadataCard v-if="metadata" :metadata="metadata" />

    <section class="card">
      <ChatInput
        v-model="question"
        :loading="loading"
        @submit="askQuestion"
      />

      <SampleQuestions @select-question="askQuestion" />

      <p v-if="error" class="error">{{ error }}</p>
      <p v-if="loading" class="loading">Processing your question...</p>
    </section>

    <section v-if="result" class="result-layout">
      <div class="card">
        <h2>Generated SQL</h2>
        <pre>{{ result.sql }}</pre>
      </div>

      <div class="card">
        <h2>Chart</h2>
        <ResultChart
          v-if="result.rows && result.rows.length"
          :rows="result.rows"
          :chart="result.chart"
        />
        <p v-else>No chart data available.</p>
      </div>

      <div class="card">
        <h2>Result Table</h2>
        <ResultTable
          :columns="result.columns"
          :rows="result.rows"
        />
      </div>

      <div v-if="result.note" class="card">
        <h2>Note</h2>
        <p>{{ result.note }}</p>
      </div>
    </section>
  </main>
</template>

<style scoped>
.page {
  max-width: 1100px;
  margin: 0 auto;
  padding: 32px;
  font-family: Arial, sans-serif;
}

.hero {
  margin-bottom: 24px;
}

.hero h1 {
  font-size: 32px;
  margin-bottom: 8px;
}

.hero p {
  color: #555;
}

.card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.result-layout {
  margin-top: 24px;
}

pre {
  background: #f6f8fa;
  padding: 16px;
  border-radius: 12px;
  overflow-x: auto;
}

.error {
  color: #b91c1c;
  margin-top: 12px;
}

.loading {
  color: #2563eb;
  margin-top: 12px;
}
</style>
```

---

## How to Explain This Project in an Interview

You can say:

> I originally built the AUT Chat with University Data project using React and FastAPI. To prepare for Vue.js-based full-stack roles, I converted the frontend into Vue 3 while keeping the FastAPI backend unchanged.
>
> The Vue frontend is component-based. It includes a chat input, sample question buttons, a result table, a chart component, and a metadata summary card. The frontend calls the FastAPI `/api/chat` endpoint, receives generated SQL results as JSON, and displays both a chart and a table.
>
> This project helped me practise Vue 3 concepts such as the Composition API, props, emits, `ref`, `computed`, `onMounted`, conditional rendering, and API integration. It also demonstrates full-stack integration between Vue.js and FastAPI.

---

## How This Relates to AMLHUB

This same architecture can be applied to a compliance SaaS platform such as AMLHUB.

For example:

| AUT Chat Project | AMLHUB Equivalent |
|---|---|
| Chat question input | Compliance task search or assistant |
| Result table | Customer due diligence records |
| Chart visualisation | AML risk dashboard |
| Metadata card | Compliance summary dashboard |
| FastAPI backend | Compliance workflow APIs |
| SQLite local database | PostgreSQL / Cloud SQL production database |
| SQL validation | Secure backend validation and access control |

In AMLHUB, Vue.js could be used to build:

- Compliance dashboard
- Customer due diligence forms
- Risk assessment workflow
- Suspicious activity records
- Staff training management pages
- Document upload and record-keeping pages
- Annual report screens
- Reminder and task tracking interface

FastAPI could handle:

- Business rules
- Validation
- API endpoints
- Database operations
- Audit logging
- Authentication and authorisation
- Integration with third-party identity or compliance services

---

## Production Improvements

For a production-ready version, I would add:

- User authentication
- Role-based access control
- API request validation
- Stronger SQL parser-based validation
- Read-only database credentials
- Audit logging
- Rate limiting
- Error tracking
- Unit and integration tests
- CI/CD pipeline
- Docker deployment
- Cloud deployment to Cloud Run or Render
- Secure secret management
- Separate dev, test, and production environments

---

## Deployment Notes

### Render Deployment

The existing backend can still be deployed to Render.

For frontend deployment, options include:

```text
Render Static Site
Vercel
Netlify
Firebase Hosting
Cloud Storage static hosting
```

### GCP Deployment Option

A GCP deployment could use:

```text
Vue frontend: Firebase Hosting or Cloud Storage static hosting
FastAPI backend: Cloud Run
Database: Cloud SQL PostgreSQL
Secrets: Secret Manager
Logs: Cloud Logging
```

---

## Interview Summary

Use this short version:

> This is a Vue 3 version of my AUT Chat with University Data project. The backend remains FastAPI, and the frontend is rebuilt using Vue 3, Vite, Axios and Chart.js. The app allows users to ask natural-language questions, calls a FastAPI API, receives SQL query results, and displays the response as a table and chart.
>
> This project demonstrates practical Vue.js skills, including component design, Composition API, props and emits, API integration, conditional rendering, dynamic tables and chart visualisation. It also shows that I can convert an existing React project into Vue and work effectively across the full stack.

