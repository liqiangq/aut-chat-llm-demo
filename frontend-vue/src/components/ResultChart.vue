<script setup>
import { computed } from "vue";
import { Bar, Line } from "vue-chartjs";
import {
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Title,
  Tooltip,
} from "chart.js";

ChartJS.register(
  BarElement,
  CategoryScale,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Title,
  Tooltip,
);

const props = defineProps({
  rows: {
    type: Array,
    default: () => [],
  },
  chart: {
    type: Object,
    default: () => ({ type: "bar", x: "", y: "" }),
  },
});

const palette = ["#2563eb", "#16a34a", "#dc2626", "#9333ea", "#ea580c", "#0891b2"];

const chartComponent = computed(() => (props.chart.type === "line" ? Line : Bar));

const chartData = computed(() => {
  const xKey = props.chart.x;
  const yKey = props.chart.y;
  const seriesKey = props.chart.series;

  if (!xKey || !yKey || !props.rows.length) {
    return { labels: [], datasets: [] };
  }

  const labels = [...new Set(props.rows.map((row) => String(row[xKey])))];

  if (seriesKey) {
    const seriesValues = [...new Set(props.rows.map((row) => String(row[seriesKey])))];
    return {
      labels,
      datasets: seriesValues.map((series, index) => ({
        label: series,
        data: labels.map((label) => {
          const row = props.rows.find(
            (item) => String(item[xKey]) === label && String(item[seriesKey]) === series,
          );
          return row ? row[yKey] : 0;
        }),
        borderColor: palette[index % palette.length],
        backgroundColor: palette[index % palette.length],
        tension: 0.25,
      })),
    };
  }

  return {
    labels,
    datasets: [
      {
        label: yKey.replaceAll("_", " "),
        data: props.rows.map((row) => row[yKey]),
        borderColor: palette[0],
        backgroundColor: palette[0],
        tension: 0.25,
      },
    ],
  };
});

const chartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: Boolean(props.chart.series),
      position: "bottom",
    },
    title: {
      display: false,
    },
  },
  scales: {
    y: {
      beginAtZero: true,
      ticks: {
        precision: 0,
      },
    },
  },
}));
</script>

<template>
  <div class="chart-frame">
    <component :is="chartComponent" :data="chartData" :options="chartOptions" />
  </div>
</template>
