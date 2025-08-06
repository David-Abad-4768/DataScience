import React, { useEffect, useState, useCallback, useRef } from "react";
import { Box, Typography, TextField, Button } from "@mui/material";
import {
  Chart as ChartJS,
  LinearScale,
  PointElement,
  Tooltip,
  Legend,
  ChartDataset,
} from "chart.js";
import zoomPlugin from "chartjs-plugin-zoom";
import { Scatter } from "react-chartjs-2";
import type { Chart as ChartJSInstance } from "chart.js";

ChartJS.register(LinearScale, PointElement, Tooltip, Legend, zoomPlugin);

interface Point {
  id: string;
  x: number;
  y: number;
  label: number;
}

interface Anomaly {
  id: string;
  distance: number;
  label: number;
}

interface GraphicData {
  pca: Point[];
  tsne: Point[];
  anomalies: Anomaly[];
  cluster_count: number;
}

type ScatterDataPoint = { x: number; y: number };
type ScatterDataset = ChartDataset<"scatter", ScatterDataPoint[]>;

const Dashboard: React.FC = () => {
  const [data, setData] = useState<GraphicData | null>(null);
  const [limit, setLimit] = useState<number>(100);
  const [loading, setLoading] = useState<boolean>(false);
  const [showClusters, setShowClusters] = useState<boolean>(false);
  const [showAnomalies, setShowAnomalies] = useState<boolean>(false);
  const API_BASE_URL = import.meta.env.VITE_API_URL;

  const chartRefPCA = useRef<ChartJSInstance>(null);
  const chartRefTSNE = useRef<ChartJSInstance>(null);

  const zoomIn = (ref: React.RefObject<ChartJSInstance>) => {
    if (ref.current) {
      ref.current.zoom(1.2);
    }
  };

  const zoomOut = (ref: React.RefObject<ChartJSInstance>) => {
    if (ref.current) {
      ref.current.zoom(0.8);
    }
  };

  const resetZoom = (ref: React.RefObject<ChartJSInstance>) => {
    if (ref.current) {
      ref.current.resetZoom();
    }
  };

  const fetchGraphicData = useCallback(async () => {
    setLoading(true);
    try {
      const response = await fetch(
        `${API_BASE_URL}/graphic/?collection_name=documents_collection&limit=${limit}`,
      );
      if (!response.ok) {
        throw new Error("Failed to fetch graphic data");
      }
      const json: GraphicData = await response.json();
      setData(json);
    } catch (error) {
      console.error("Error fetching graphic data:", error);
    } finally {
      setLoading(false);
    }
  }, [API_BASE_URL, limit]);

  useEffect(() => {
    fetchGraphicData();
  }, [fetchGraphicData]);

  const generateClusterColors = (k: number): string[] => {
    const baseHue = 360 / k;
    return Array.from({ length: k }, (_, i) => `hsl(${i * baseHue}, 70%, 50%)`);
  };

  const formatChartData = (
    points: Point[],
    title: "pca" | "tsne",
  ): { datasets: ScatterDataset[] } => {
    if (!showClusters) {
      const defaultDataset: ScatterDataset = {
        label: "Documents",
        data: points.map((p) => ({ x: p.x, y: p.y })),
        pointRadius: 5,
        pointBackgroundColor: "#1976d2",
      };
      return { datasets: [defaultDataset] };
    }

    const clusterColors = generateClusterColors(data?.cluster_count || 1);
    const datasets = points.reduce<ScatterDataset[]>((acc, point) => {
      const idx = point.label;
      if (!acc[idx]) {
        acc[idx] = {
          label: `Cluster ${idx}`,
          data: [],
          pointBackgroundColor: clusterColors[idx],
          pointRadius: 5,
        };
      }
      acc[idx].data.push({ x: point.x, y: point.y });
      return acc;
    }, []);

    if (showAnomalies && data?.anomalies?.length) {
      const anomalyPoints: ScatterDataPoint[] = data.anomalies
        .map((anom) => {
          const p = (data[title] || []).find((d) => d.id === anom.id);
          return p ? { x: p.x, y: p.y } : null;
        })
        .filter((p): p is ScatterDataPoint => p !== null);

      const anomalyDataset: ScatterDataset = {
        label: "Anomalies",
        data: anomalyPoints,
        pointBackgroundColor: "red",
        pointRadius: 7,
      };
      datasets.push(anomalyDataset);
    }

    return { datasets };
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      zoom: {
        zoom: {
          wheel: { enabled: false },
          pinch: { enabled: false },
          mode: "xy",
        },
        pan: {
          enabled: true,
          mode: "xy",
        },
      },
    },
  };

  return (
    <Box sx={{ p: 4 }}>
      <Typography variant="h4" gutterBottom>
        Dashboard General
      </Typography>

      <Box sx={{ display: "flex", gap: 2, alignItems: "center", mb: 4 }}>
        <TextField
          label="Limite"
          type="number"
          value={limit}
          onChange={(e) => setLimit(Number(e.target.value))}
          size="small"
        />
        <Button
          variant="contained"
          onClick={fetchGraphicData}
          disabled={loading}
        >
          {loading ? "Cargando..." : "Actualizar"}
        </Button>
        <Button
          variant={showClusters ? "outlined" : "contained"}
          onClick={() => setShowClusters((prev) => !prev)}
        >
          {showClusters ? "Ocultar Clusters" : "Mostrar Clusters"}
        </Button>
        <Button
          variant={showAnomalies ? "outlined" : "contained"}
          onClick={() => setShowAnomalies((prev) => !prev)}
        >
          {showAnomalies ? "Ocultar Anomalías" : "Mostrar Anomalías"}
        </Button>
      </Box>

      {!data ? (
        <Typography>Cargando datos...</Typography>
      ) : (
        <Box sx={{ display: "flex", gap: 4 }}>
          <Box sx={{ flex: 1 }}>
            <Typography variant="h6" mb={2}>
              Gráfico PCA (2D)
            </Typography>
            <Box sx={{ display: "flex", gap: 1, mb: 1 }}>
              <Button onClick={() => zoomIn(chartRefPCA)}>Zoom In</Button>
              <Button onClick={() => zoomOut(chartRefPCA)}>Zoom Out</Button>
              <Button onClick={() => resetZoom(chartRefPCA)}>Reset</Button>
            </Box>
            <Box sx={{ width: "100%", height: "400px" }}>
              <Scatter
                ref={chartRefPCA}
                data={formatChartData(data.pca, "pca")}
                options={chartOptions}
              />
            </Box>
          </Box>

          <Box sx={{ flex: 1 }}>
            <Typography variant="h6" mb={2}>
              Gráfico t-SNE (2D)
            </Typography>
            <Box sx={{ display: "flex", gap: 1, mb: 1 }}>
              <Button onClick={() => zoomIn(chartRefTSNE)}>Zoom In</Button>
              <Button onClick={() => zoomOut(chartRefTSNE)}>Zoom Out</Button>
              <Button onClick={() => resetZoom(chartRefTSNE)}>Reset</Button>
            </Box>
            <Box sx={{ width: "100%", height: "400px" }}>
              <Scatter
                ref={chartRefTSNE}
                data={formatChartData(data.tsne, "tsne")}
                options={chartOptions}
              />
            </Box>
          </Box>
        </Box>
      )}
    </Box>
  );
};

export default Dashboard;
