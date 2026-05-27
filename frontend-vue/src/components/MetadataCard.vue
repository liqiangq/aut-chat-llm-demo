<script setup>
defineProps({
  metadata: {
    type: Object,
    required: true,
  },
});

function numberFormat(value) {
  return new Intl.NumberFormat().format(value || 0);
}
</script>

<template>
  <section class="metadata-grid" aria-label="Dataset summary">
    <article>
      <span>Total rows</span>
      <strong>{{ numberFormat(metadata.total_rows) }}</strong>
    </article>
    <article>
      <span>Year range</span>
      <strong>{{ metadata.year_range }}</strong>
    </article>
    <article>
      <span>Faculties</span>
      <strong>{{ metadata.faculties }}</strong>
    </article>
    <article>
      <span>Programmes</span>
      <strong>{{ metadata.programmes }}</strong>
    </article>
    <article>
      <span>Total students</span>
      <strong>{{ numberFormat(metadata.total_students) }}</strong>
    </article>
  </section>
</template>
