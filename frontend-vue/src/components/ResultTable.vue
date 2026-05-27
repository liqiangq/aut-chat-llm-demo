<script setup>
defineProps({
  columns: {
    type: Array,
    default: () => [],
  },
  rows: {
    type: Array,
    default: () => [],
  },
});

function formatCell(value) {
  if (typeof value === "number") {
    return new Intl.NumberFormat().format(value);
  }
  return value;
}
</script>

<template>
  <div v-if="rows.length && columns.length">
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th v-for="column in columns" :key="column" scope="col">
              {{ column.replaceAll("_", " ") }}
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, rowIndex) in rows" :key="rowIndex">
            <td v-for="column in columns" :key="column">
              {{ formatCell(row[column]) }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p class="row-count">{{ rows.length }} row{{ rows.length === 1 ? "" : "s" }} returned</p>
  </div>
  <p v-else class="empty-state">No rows returned.</p>
</template>
