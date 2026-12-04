import { useEffect, useState } from "react";
import type { EChartsCoreOption } from "../components/echartsCore";

export type ResolvedTheme = "light" | "dark";

export function readDomTheme(): ResolvedTheme {
  if (typeof document === "undefined") return "light";
  return document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
}

/** Observa alterações no atributo `data-theme` em `<html>` para re-estilizar gráficos sem alterar dados. */
export function useResolvedTheme(): ResolvedTheme {
  const [theme, setTheme] = useState<ResolvedTheme>(readDomTheme);

  useEffect(() => {
    if (typeof document === "undefined" || typeof MutationObserver === "undefined") return;
    const observer = new MutationObserver(() => setTheme(readDomTheme()));
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    return () => observer.disconnect();
  }, []);

  return theme;
}

export function cssVar(name: string, fallback: string): string {
  if (typeof window === "undefined") return fallback;
  const val = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return val || fallback;
}

function mapSeriesColor(color: string | undefined, theme: ResolvedTheme): string | undefined {
  if (!color || theme === "light") return color;
  const darkMap: Record<string, string> = {
    "#0F4C5C": cssVar("--data-series-3", "#4FE3D0"),
    "#0072B2": cssVar("--data-series-1", "#6CB6FF"),
    "#E69F00": cssVar("--data-series-2", "#FFC15E"),
    "#009E73": cssVar("--data-series-3", "#4FE3D0"),
    "#CC79A7": cssVar("--data-series-4", "#F2A0D0"),
    "#B91C1C": "#FF8F78",
    "#D97706": "#FFC15E",
    "#94A3B8": "#8FA2C9",
  };
  return darkMap[color.toUpperCase()] ?? color;
}

function patchAxis(axis: unknown, textSec: string, gridColor: string): unknown {
  if (!axis) return axis;
  if (Array.isArray(axis)) return axis.map((item) => patchAxis(item, textSec, gridColor));
  if (typeof axis !== "object") return axis;
  const obj = axis as Record<string, unknown>;
  return {
    ...obj,
    nameTextStyle: { ...(obj.nameTextStyle as object | undefined), color: textSec },
    axisLabel: { ...(obj.axisLabel as object | undefined), color: textSec },
    axisLine: {
      ...(obj.axisLine as object | undefined),
      lineStyle: { ...((obj.axisLine as { lineStyle?: object } | undefined)?.lineStyle ?? {}), color: gridColor },
    },
    splitLine: {
      ...(obj.splitLine as object | undefined),
      lineStyle: { ...((obj.splitLine as { lineStyle?: object } | undefined)?.lineStyle ?? {}), color: gridColor, type: "dashed" },
    },
  };
}

/** Aplica tokens visuais do tema atual em opções ECharts preservando dados e semântica. */
export function adaptChartOptionForTheme(option: EChartsCoreOption, theme: ResolvedTheme): EChartsCoreOption {
  const textPrimary = cssVar("--text-primary", theme === "dark" ? "#F4F1E8" : "#162033");
  const textSecondary = cssVar("--text-secondary", theme === "dark" ? "#C3CDE3" : "#3D4C63");
  const gridColor = cssVar("--chart-grid", theme === "dark" ? "rgba(113, 137, 194, 0.22)" : "rgba(122, 138, 158, 0.28)");
  const tooltipBg = cssVar("--tooltip-bg", theme === "dark" ? "rgba(15, 26, 51, 0.94)" : "rgba(236, 240, 244, 0.96)");
  const tooltipBorder = cssVar("--border-strong", theme === "dark" ? "#7189C2" : "#7A8A9E");

  const raw = option as Record<string, unknown>;
  const rawSeries = Array.isArray(raw.series) ? raw.series : undefined;

  const themedSeries = rawSeries?.map((entry) => {
    if (!entry || typeof entry !== "object") return entry;
    const s = { ...(entry as Record<string, unknown>) };
    if (s.itemStyle && typeof s.itemStyle === "object") {
      const itemStyle = { ...(s.itemStyle as Record<string, unknown>) };
      if (typeof itemStyle.color === "string") itemStyle.color = mapSeriesColor(itemStyle.color, theme);
      s.itemStyle = itemStyle;
    }
    if (s.lineStyle && typeof s.lineStyle === "object") {
      const lineStyle = { ...(s.lineStyle as Record<string, unknown>) };
      if (typeof lineStyle.color === "string") lineStyle.color = mapSeriesColor(lineStyle.color, theme);
      s.lineStyle = lineStyle;
    }
    if (Array.isArray(s.data)) {
      s.data = s.data.map((d) => {
        if (d && typeof d === "object" && !Array.isArray(d)) {
          const item = { ...(d as Record<string, unknown>) };
          if (item.itemStyle && typeof item.itemStyle === "object") {
            const is = { ...(item.itemStyle as Record<string, unknown>) };
            if (typeof is.color === "string") is.color = mapSeriesColor(is.color, theme);
            item.itemStyle = is;
          }
          return item;
        }
        return d;
      });
    }
    return s;
  });

  const baseTooltip =
    raw.tooltip && typeof raw.tooltip === "object" ? (raw.tooltip as Record<string, unknown>) : {};
  const baseLegend =
    raw.legend && typeof raw.legend === "object" ? (raw.legend as Record<string, unknown>) : undefined;

  return {
    ...raw,
    textStyle: { color: textSecondary, ...(raw.textStyle as object | undefined) },
    tooltip: {
      ...baseTooltip,
      backgroundColor: tooltipBg,
      borderColor: tooltipBorder,
      borderWidth: 1,
      textStyle: { color: textPrimary, ...(baseTooltip.textStyle as object | undefined) },
    },
    ...(baseLegend
      ? {
          legend: {
            ...baseLegend,
            textStyle: { color: textSecondary, ...(baseLegend.textStyle as object | undefined) },
          },
        }
      : {}),
    ...(raw.xAxis ? { xAxis: patchAxis(raw.xAxis, textSecondary, gridColor) } : {}),
    ...(raw.yAxis ? { yAxis: patchAxis(raw.yAxis, textSecondary, gridColor) } : {}),
    ...(themedSeries ? { series: themedSeries } : {}),
  } as EChartsCoreOption;
}
