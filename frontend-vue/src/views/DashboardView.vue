<script setup>
import { onMounted, ref } from "vue";
import ChatInput from "../components/ChatInput.vue";
import MetadataCard from "../components/MetadataCard.vue";
import ResultChart from "../components/ResultChart.vue";
import ResultTable from "../components/ResultTable.vue";
import SampleQuestions from "../components/SampleQuestions.vue";
import { fetchMetadata, sendChatQuestion } from "../services/api";

const question = ref("");
const result = ref(null);
const metadata = ref(null);
const loading = ref(false);
const error = ref("");

async function askQuestion(inputQuestion) {
  const nextQuestion = inputQuestion?.trim();

  if (!nextQuestion) {
    error.value = "Please enter a question.";
    return;
  }

  question.value = nextQuestion;
  loading.value = true;
  error.value = "";
  result.value = null;

  try {
    result.value = await sendChatQuestion(nextQuestion);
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
    <header class="page-header">
      <div>
        <p class="eyebrow">AUT Chat LLM Demo</p>
        <h1>AUT Chat with University Data</h1>
      </div>
      <p>
        Ask natural-language questions about university enrolment data and get
        SQL-powered results with charts and tables.
      </p>
    </header>

    <MetadataCard v-if="metadata" :metadata="metadata" />

    <section class="query-panel">
      <ChatInput v-model="question" :loading="loading" @submit="askQuestion" />
      <SampleQuestions @select-question="askQuestion" />
      <p v-if="error" class="status error">{{ error }}</p>
      <p v-else-if="loading" class="status loading">Processing your question...</p>
    </section>

    <section v-if="result" class="result-layout">
      <article class="panel sql-panel">
        <div class="section-heading">
          <p class="eyebrow">Generated SQL</p>
          <h2>Query</h2>
        </div>
        <pre>{{ result.sql }}</pre>
      </article>

      <article class="panel">
        <div class="section-heading">
          <p class="eyebrow">Visualisation</p>
          <h2>Chart</h2>
        </div>
        <ResultChart
          v-if="result.rows && result.rows.length"
          :rows="result.rows"
          :chart="result.chart"
        />
        <p v-else class="empty-state">No chart data available.</p>
      </article>

      <article class="panel table-panel">
        <div class="section-heading">
          <p class="eyebrow">Rows</p>
          <h2>Result Table</h2>
        </div>
        <ResultTable :columns="result.columns" :rows="result.rows" />
      </article>

      <article v-if="result.note" class="panel note-panel">
        <div class="section-heading">
          <p class="eyebrow">Note</p>
          <h2>Context</h2>
        </div>
        <p>{{ result.note }}</p>
      </article>
    </section>
  </main>
</template>
