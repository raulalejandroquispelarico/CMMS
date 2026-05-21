<template>
  <div class="dashboard-container">
    <h1 class="dashboard-title">Dashboard - CMMS-BioAI</h1>

    <!-- Tarjetas de métricas -->
    <div class="metric-cards">
      <div class="metric-card">
        <h3>Total Equipos</h3>
        <p class="metric-value">{{ metrics.total_equipos }}</p>
      </div>
      <div class="metric-card">
        <h3>Equipos Operativos</h3>
        <p class="metric-value">{{ metrics.equipos_operativos }}</p>
      </div>
      <div class="metric-card">
        <h3>OTs Pendientes</h3>
        <p class="metric-value">{{ metrics.ot_pendientes }}</p>
      </div>
      <div class="metric-card">
        <h3>Repuestos Críticos</h3>
        <p class="metric-value">{{ metrics.repuestos_criticos }}</p>
      </div>
    </div>

    <!-- Gráficos -->
    <div class="charts-container">
      <div class="chart-wrapper">
        <h3>Estado de Equipos</h3>
        <EquipmentStatusChart :data="equipmentStatusData" />
      </div>
      <div class="chart-wrapper">
        <h3>Órdenes de Trabajo</h3>
        <WorkOrdersChart :data="workOrdersData" />
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue';
import api from '@/services/api';
import EquipmentStatusChart from '@/components/EquipmentStatusChart.vue';
import WorkOrdersChart from '@/components/WorkOrdersChart.vue';

export default {
  components: {
    EquipmentStatusChart,
    WorkOrdersChart
  },
  setup() {
    const metrics = ref({
      total_equipos: 0,
      equipos_operativos: 0,
      equipos_no_operativos: 0,
      ot_pendientes: 0,
      ot_en_progreso: 0,
      ot_completadas: 0,
      repuestos_criticos: 0
    });

    // Datos para los gráficos
    const equipmentStatusData = ref({
      labels: ['Operativos', 'No Operativos'],
      datasets: [{
        data: [0, 0],
        backgroundColor: ['#4CAF50', '#F44336']
      }]
    });

    const workOrdersData = ref({
      labels: ['Pendientes', 'En Progreso', 'Completadas'],
      datasets: [{
        data: [0, 0, 0],
        backgroundColor: ['#FF9800', '#2196F3', '#8BC34A']
      }]
    });

    // Obtener métricas del backend
    onMounted(async () => {
      try {
        const response = await api.get('/dashboard/metrics');
        metrics.value = response.data;

        // Actualizar datos de los gráficos
        equipmentStatusData.value.datasets[0].data = [
          metrics.value.equipos_operativos,
          metrics.value.equipos_no_operativos
        ];

        workOrdersData.value.datasets[0].data = [
          metrics.value.ot_pendientes,
          metrics.value.ot_en_progreso,
          metrics.value.ot_completadas
        ];
      } catch (error) {
        console.error("Error al cargar métricas del Dashboard:", error);
      }
    });

    return {
      metrics,
      equipmentStatusData,
      workOrdersData
    };
  }
};
</script>

<style scoped>
.dashboard-container {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.dashboard-title {
  text-align: center;
  color: #333;
  margin-bottom: 30px;
}

.metric-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.metric-card {
  background: #f5f5f5;
  padding: 20px;
  border-radius: 8px;
  text-align: center;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.metric-value {
  font-size: 2rem;
  font-weight: bold;
  margin: 10px 0;
  color: #2c3e50;
}

.charts-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 30px;
  margin-top: 20px;
}

.chart-wrapper {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.chart-wrapper h3 {
  text-align: center;
  margin-bottom: 15px;
  color: #333;
}
</style>