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

// Conversation history — most recent entry first (index 0)
const history = ref([]);
const MAX_HISTORY = 5;

// Copy SQL state
const sqlCopied = ref(false);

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
  sqlCopied.value = false;

  try {
    const data = await sendChatQuestion(nextQuestion);
    result.value = data;

    // Push to history, newest first, cap at MAX_HISTORY
    history.value.unshift({ ...data, question: nextQuestion });
    if (history.value.length > MAX_HISTORY) {
      history.value.pop();
    }
  } catch (err) {
    error.value =
      err.response?.data?.detail ||
      "Something went wrong while processing your question.";
  } finally {
    loading.value = false;
  }
}

async function copySQL() {
  if (!result.value?.sql) return;
  try {
    await navigator.clipboard.writeText(result.value.sql.trim());
    sqlCopied.value = true;
    setTimeout(() => (sqlCopied.value = false), 2000);
  } catch {
    // Clipboard not available — silently ignore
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
      <SampleQuestions
        :questions="metadata?.sample_questions"
        @select-question="askQuestion"
      />
      <p v-if="error" class="status error">{{ error }}</p>
      <p v-else-if="loading" class="status loading">Processing your question…</p>
    </section>

    <!-- Current result -->
    <section v-if="result" class="result-layout">
      <article class="panel sql-panel">
        <div class="section-heading">
          <div class="section-heading-row">
            <div>
              <p class="eyebrow">Generated SQL</p>
              <h2>Query</h2>
            </div>
            <button class="copy-btn" type="button" @click="copySQL">
              {{ sqlCopied ? "Copied!" : "Copy SQL" }}
            </button>
          </div>
        </div>
        <pre>{{ result.sql.trim() }}</pre>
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
          :title="result.question"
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

    <!-- Conversation history -->
    <section v-if="history.length > 1" class="history-section">
      <div class="section-heading">
        <p class="eyebrow">Conversation</p>
        <h2>Previous Queries</h2>
      </div>

      <details
        v-for="(entry, index) in history.slice(1)"
        :key="index"
        class="history-entry"
      >
        <summary class="history-summary">
          <span class="history-q">{{ entry.question }}</span>
          <span class="history-meta">{{ entry.rows.length }} row{{ entry.rows.length === 1 ? "" : "s" }}</span>
        </summary>

        <div class="history-body">
          <div class="history-grid">
            <div>
              <p class="eyebrow">SQL</p>
              <pre class="history-pre">{{ entry.sql.trim() }}</pre>
            </div>
            <div>
              <p class="eyebrow">Chart</p>
              <ResultChart
                v-if="entry.rows && entry.rows.length"
                :rows="entry.rows"
                :chart="entry.chart"
              />
              <p v-else class="empty-state">No chart data.</p>
            </div>
          </div>
          <p class="eyebrow" style="margin-top: 16px;">Table</p>
          <ResultTable :columns="entry.columns" :rows="entry.rows" />
          <p v-if="entry.note" class="history-note">{{ entry.note }}</p>
        </div>
      </details>
    </section>
  </main>
</template>
