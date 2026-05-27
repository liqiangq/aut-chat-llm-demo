<script setup>
const emit = defineEmits(["select-question"]);

const questions = [
  "Show enrolments by faculty.",
  "Show domestic and international enrolments by year.",
  "Which programmes had the most students?",
  "Show Computer Science enrolments by year.",
  "How many international students were in the Economics programme by year for the last 5 years?",
];
</script>

<template>
  <div class="sample-questions" aria-label="Sample questions">
    <button
      v-for="question in questions"
      :key="question"
      type="button"
      @click="emit('select-question', question)"
    >
      {{ question }}
    </button>
  </div>
</template>
