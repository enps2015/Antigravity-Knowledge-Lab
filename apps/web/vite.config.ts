import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  build: {
    outDir: "dist",
    sourcemap: false,
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes("topojson-client")) {
            return "topojson";
          }
          if (
            id.includes("node_modules/echarts/charts/MapChart") ||
            id.includes("node_modules/echarts/lib/chart/map") ||
            id.includes("node_modules/echarts/lib/component/visualMap")
          ) {
            return "echarts-map";
          }
          if (id.includes("node_modules/echarts") || id.includes("node_modules/zrender")) {
            return "echarts-core";
          }
          if (
            id.includes("node_modules/react/") ||
            id.includes("node_modules/react-dom/") ||
            id.includes("node_modules/react-router-dom/")
          ) {
            return "vendor-react";
          }
          return undefined;
        },
      },
    },
  },
});
