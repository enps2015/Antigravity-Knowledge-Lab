import { MapChart } from "echarts/charts";
import { GraphicComponent, VisualMapComponent } from "echarts/components";
import { LabelLayout } from "echarts/features";
import { echarts } from "./echartsCore";

echarts.use([MapChart, GraphicComponent, VisualMapComponent, LabelLayout]);

// Latitude media da RMB (-1,3594 graus): cos(lat0) preserva proporcao Leste-Oeste em km
export const RMB_LAT0 = -1.3594;
export const RMB_COS_LAT0 = Math.cos((RMB_LAT0 * Math.PI) / 180);
export const RMB_SCALE_KM = 20;

export function applyRmbMapOverlay(
  instance: ReturnType<typeof echarts.init>,
  el: HTMLDivElement,
  scaleColor: string,
  borderColor: string
): void {
  try {
    const lonSpan = RMB_SCALE_KM / (111.32 * RMB_COS_LAT0);
    const p0 = instance.convertToPixel({ seriesIndex: 0 }, [-48.3, RMB_LAT0]) as number[] | undefined;
    const p1 = instance.convertToPixel({ seriesIndex: 0 }, [-48.3 + lonSpan, RMB_LAT0]) as number[] | undefined;
    const width = el.clientWidth;
    const height = el.clientHeight;
    const barPx = p0 && p1 ? Math.abs(p1[0] - p0[0]) : 0;
    if (barPx > 8 && width > 0) {
      const x = width - barPx - 24;
      const y = height - 26;
      instance.setOption({
        graphic: [
          { type: "line", shape: { x1: x, y1: y, x2: x + barPx, y2: y }, style: { stroke: scaleColor, lineWidth: 2 } },
          { type: "line", shape: { x1: x, y1: y - 5, x2: x, y2: y + 5 }, style: { stroke: scaleColor, lineWidth: 2 } },
          { type: "line", shape: { x1: x + barPx, y1: y - 5, x2: x + barPx, y2: y + 5 }, style: { stroke: scaleColor, lineWidth: 2 } },
          { type: "text", x, y: y - 20, style: { text: `${RMB_SCALE_KM} km`, fill: scaleColor, fontSize: 11 } },
          {
            type: "polygon",
            shape: { points: [[width - 28, 14], [width - 21, 34], [width - 28, 29], [width - 35, 34]] },
            style: { fill: scaleColor, stroke: borderColor, lineWidth: 0.5 },
          },
          { type: "text", x: width - 32, y: 36, style: { text: "N", fill: scaleColor, fontSize: 11, fontWeight: 700 } },
        ],
      });
    }
  } catch {
    // ambiente sem medicao SVG completa: o mapa segue operacional sem overlay
  }
}

export { echarts };
