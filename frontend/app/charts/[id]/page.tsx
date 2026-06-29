"use client";

import { useParams, useRouter } from "next/navigation";

// Clerk stub — replace with: import { useAuth } from "@clerk/nextjs"; when Clerk is configured
function useAuth() {
  return { getToken: async () => null as string | null, isLoaded: true };
}
import { useEffect, useState } from "react";
import Link from "next/link";
import { chartsApi, type Chart } from "@/lib/api";

const PLANET_SIGNS = [
  "Aries","Taurus","Gemini","Cancer","Leo","Virgo",
  "Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces",
];

function lonToSign(lon: number): string {
  return PLANET_SIGNS[Math.floor(lon / 30) % 12];
}

function lonToDeg(lon: number): string {
  const deg = Math.floor(lon % 30);
  const min = Math.floor((lon % 1) * 60);
  return `${deg}°${min}'`;
}

type PlanetEntry = { lon: number; lat?: number; speed?: number };

export default function ChartDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { getToken, isLoaded } = useAuth();
  const router = useRouter();

  const [chart, setChart] = useState<Chart | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!isLoaded) return;
    (async () => {
      try {
        const token = await getToken();
        const data = await chartsApi.get(token!, id);
        setChart(data);
      } catch {
        setError("Chart not found or you don't have access.");
      } finally {
        setLoading(false);
      }
    })();
  }, [isLoaded, getToken, id]);

  async function handleDelete() {
    if (!confirm("Delete this chart permanently?")) return;
    try {
      const token = await getToken();
      await chartsApi.delete(token!, id);
      router.push("/dashboard");
    } catch {
      alert("Could not delete chart.");
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center text-gray-400">
        Loading…
      </div>
    );
  }

  if (error || !chart) {
    return (
      <div className="min-h-screen bg-gray-50 flex flex-col items-center justify-center gap-4">
        <p className="text-red-600">{error ?? "Chart not found"}</p>
        <Link href="/dashboard" className="btn-secondary">
          Back to dashboard
        </Link>
      </div>
    );
  }

  const planets = chart.planet_data as Record<string, PlanetEntry>;

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white border-b border-gray-200">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center gap-3">
          <Link href="/dashboard" className="text-gray-400 hover:text-gray-600 text-sm">
            ← Dashboard
          </Link>
          <span className="text-gray-300">/</span>
          <span className="text-sm font-medium text-gray-700 truncate">
            {chart.chart_title ?? "Untitled chart"}
          </span>
        </div>
      </nav>

      <main className="max-w-4xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex items-start justify-between mb-6 gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              {chart.chart_title ?? "Untitled chart"}
            </h1>
            <p className="text-sm text-gray-400 mt-1">
              {chart.chart_type.replace("_", " ")} ·{" "}
              Calculated {new Date(chart.calculated_at).toLocaleString()}
            </p>
          </div>
          <button
            onClick={handleDelete}
            className="text-sm text-red-500 hover:text-red-700 whitespace-nowrap"
          >
            Delete
          </button>
        </div>

        {/* Planetary positions */}
        <div className="card mb-6">
          <h2 className="text-base font-semibold text-gray-800 mb-4">Planetary Positions</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-gray-400 border-b border-gray-100">
                  <th className="pb-2 pr-6 font-medium">Planet</th>
                  <th className="pb-2 pr-6 font-medium">Sign</th>
                  <th className="pb-2 pr-6 font-medium">Position</th>
                  <th className="pb-2 font-medium">Speed</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(planets).map(([name, data]) => (
                  <tr key={name} className="border-b border-gray-50 last:border-0">
                    <td className="py-2 pr-6 font-medium capitalize text-gray-800">{name}</td>
                    <td className="py-2 pr-6 text-brand-700">{lonToSign(data.lon)}</td>
                    <td className="py-2 pr-6 text-gray-600">{lonToDeg(data.lon)}</td>
                    <td className="py-2 text-gray-400 text-xs">
                      {data.speed !== undefined
                        ? `${data.speed > 0 ? "+" : ""}${data.speed.toFixed(3)}°/d`
                        : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Aspects */}
        {chart.aspects && Object.keys(chart.aspects).length > 0 && (
          <div className="card">
            <h2 className="text-base font-semibold text-gray-800 mb-4">Aspects</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {Object.entries(chart.aspects as Record<string, { angle: number; orb: number; type: string }>).map(
                ([key, asp]) => (
                  <div
                    key={key}
                    className="flex items-center gap-3 p-3 rounded-lg bg-gray-50"
                  >
                    <span className="text-xs font-mono text-brand-600 bg-brand-50 px-2 py-0.5 rounded">
                      {asp.angle}°
                    </span>
                    <div>
                      <p className="text-sm font-medium capitalize text-gray-700">
                        {key.replace("_", " — ")}
                      </p>
                      <p className="text-xs text-gray-400 capitalize">
                        {asp.type} · orb {asp.orb}°
                      </p>
                    </div>
                  </div>
                )
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
