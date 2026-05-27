<script setup>
const model = defineModel({ type: String, default: "" });

defineProps({
  loading: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["submit"]);

function submitQuestion() {
  emit("submit", model.value);
}
</script>

<template>
  <form class="chat-input" @submit.prevent="submitQuestion">
    <label for="question">Ask about enrolment data</label>
    <div class="input-row">
      <input
        id="question"
        v-model="model"
        type="text"
        placeholder="Show enrolments by faculty"
        :disabled="loading"
      />
      <button type="submit" :disabled="loading || !model.trim()">
        {{ loading ? "Running" : "Ask" }}
      </button>
    </div>
  </form>
</template>
