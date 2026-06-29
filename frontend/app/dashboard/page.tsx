"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { chartsApi, type Chart } from "@/lib/api";

// Clerk stub — replace with useAuth() when CLERK keys are configured
function useAuth() {
  return { getToken: async () => null as string | null, isLoaded: true };
}

const CHART_TYPE_LABELS: Record<string, string> = {
  natal: "Natal",
  transit: "Transit",
  solar_return: "Solar Return",
  lunar_return: "Lunar Return",
  progression: "Progression",
};

function ChartCard({ chart, onDelete }: { chart: Chart; onDelete: (id: string) => void }) {
  const [deleting, setDeleting] = useState(false);
  const { getToken } = useAuth();

  async function handleDelete() {
    if (!confirm("Delete this chart?")) return;
    setDeleting(true);
    try {
      const token = await getToken();
      await chartsApi.delete(token!, chart.id);
      onDelete(chart.id);
    } catch {
      alert("Could not delete chart.");
      setDeleting(false);
    }
  }

  return (
    <div className="card flex flex-col gap-3 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between gap-2">
        <div>
          <span className="inline-block px-2 py-0.5 rounded text-xs font-medium bg-brand-100 text-brand-700 mb-2">
            {CHART_TYPE_LABELS[chart.chart_type] ?? chart.chart_type}
          </span>
          <h3 className="font-semibold text-gray-900 text-base leading-snug">
            {chart.chart_title ?? "Untitled chart"}
          </h3>
        </div>
        {chart.is_public && (
          <span className="text-xs text-gray-400 whitespace-nowrap">Public</span>
        )}
      </div>
      <p className="text-xs text-gray-400">
        Created {new Date(chart.created_at).toLocaleDateString()}
      </p>
      <div className="flex gap-2 mt-auto pt-2 border-t border-gray-100">
        <Link href={`/charts/${chart.id}`} className="btn-secondary text-xs flex-1 text-center">
          View
        </Link>
        <button
          onClick={handleDelete}
          disabled={deleting}
          className="text-xs text-red-500 hover:text-red-700 px-2 disabled:opacity-50"
        >
          {deleting ? "…" : "Delete"}
        </button>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const { getToken, isLoaded } = useAuth();
  const [charts, setCharts] = useState<Chart[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!isLoaded) return;
    (async () => {
      try {
        const token = await getToken();
        const result = await chartsApi.list(token!);
        setCharts(result.data);
      } catch {
        setError("Could not load charts. Make sure the backend is running.");
      } finally {
        setLoading(false);
      }
    })();
  }, [isLoaded, getToken]);

  function handleDelete(id: string) {
    setCharts((prev) => prev.filter((c) => c.id !== id));
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">My Charts</h1>
        <Link href="/charts/new" className="btn-primary">
          + New chart
        </Link>
      </div>

      {loading && (
        <div className="flex justify-center py-20 text-gray-400">Loading…</div>
      )}

      {error && (
        <div className="card bg-red-50 border-red-200 text-red-700 text-sm">{error}</div>
      )}

      {!loading && !error && charts.length === 0 && (
        <div className="card text-center py-16">
          <div className="text-4xl mb-4">🌙</div>
          <h2 className="text-lg font-semibold text-gray-700 mb-2">No charts yet</h2>
          <p className="text-gray-400 text-sm mb-6">Create your first natal chart to get started.</p>
          <Link href="/charts/new" className="btn-primary">
            Create natal chart
          </Link>
        </div>
      )}

      {!loading && !error && charts.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {charts.map((chart) => (
            <ChartCard key={chart.id} chart={chart} onDelete={handleDelete} />
          ))}
        </div>
      )}
    </div>
  );
}
