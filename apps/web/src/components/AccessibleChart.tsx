import { useEffect, useId, useMemo, useRef, useState } from "react";
import { echarts, type EChartsCoreOption } from "./echartsCore";
import { adaptChartOptionForTheme, useResolvedTheme } from "../hooks/useResolvedTheme";

export interface TableColumn {
  key: string;
  label: string;
  numeric?: boolean;
}

interface AccessibleChartProps {
  title: string;
  unitSubtitle: string;
  summaryText: string;
  option: EChartsCoreOption;
  columns: TableColumn[];
  rows: Array<Record<string, string | number>>;
  height?: number;
}

export function AccessibleChart({
  title,
  unitSubtitle,
  summaryText,
  option,
  columns,
  rows,
  height = 320,
}: AccessibleChartProps) {
  const chartRef = useRef<HTMLDivElement | null>(null);
  const [showTable, setShowTable] = useState(false);
  const tableId = useId();
  const theme = useResolvedTheme();

  const themedOption = useMemo(() => adaptChartOptionForTheme(option, theme), [option, theme]);

  useEffect(() => {
    const el = chartRef.current;
    if (!el || typeof window === "undefined") return;

    let instance: ReturnType<typeof echarts.init> | null = null;
    try {
      instance = echarts.init(el, undefined, { renderer: "svg" });
      instance.setOption({
        aria: {
          enabled: true,
          decal: { show: true },
        },
        ...themedOption,
      });
    } catch {
      // Ambiente de teste headless sem medicao completa de layout SVG
    }

    const onResize = () => {
      try {
        instance?.resize();
      } catch {
        // ignore resize errors in headless DOM
      }
    };
    window.addEventListener("resize", onResize);
    return () => {
      window.removeEventListener("resize", onResize);
      try {
        instance?.dispose();
      } catch {
        // ignore dispose errors
      }
    };
  }, [themedOption]);

  return (
    <section className="card" aria-label={title}>
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "flex-start", gap: "8px" }}>
        <div>
          <h2 style={{ margin: 0, fontSize: "1.125rem" }}>{title}</h2>
          <p style={{ margin: "4px 0 8px", fontSize: "0.875rem", color: "var(--action-primary)", fontWeight: 600 }}>
            Unidade: {unitSubtitle}
          </p>
        </div>
        <button
          type="button"
          className="btn"
          aria-expanded={showTable}
          aria-controls={tableId}
          onClick={() => setShowTable((prev) => !prev)}
        >
          {showTable ? "Ocultar tabela acessivel" : "Ver tabela acessivel"}
        </button>
      </div>

      <p className="editorial-prose" style={{ marginTop: 0, fontSize: "0.9375rem" }}>
        {summaryText}
      </p>

      <div
        ref={chartRef}
        role="img"
        aria-label={`${title}. ${summaryText}`}
        style={{ width: "100%", maxWidth: "100%", overflow: "hidden", height: `${height}px` }}
      />

      {showTable && (
        <div id={tableId} className="table-scroll" style={{ marginTop: "12px" }}>
          <table className="sci-table">
            <thead>
              <tr>
                {columns.map((col) => (
                  <th key={col.key} scope="col" className={col.numeric ? "num" : undefined}>
                    {col.label}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((r, idx) => (
                <tr key={idx}>
                  {columns.map((col) => (
                    <td key={col.key} className={col.numeric ? "num" : undefined}>
                      {String(r[col.key] ?? "")}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
