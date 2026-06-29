"use client";

import { useRouter } from "next/navigation";

// Clerk stub — replace with: import { useAuth } from "@clerk/nextjs"; when Clerk is configured
function useAuth() {
  return { getToken: async () => null as string | null };
}
import { useState } from "react";
import Link from "next/link";
import { chartsApi, type ChartCreate } from "@/lib/api";

const CHART_TYPES = [
  { value: "natal", label: "Natal" },
  { value: "transit", label: "Transit" },
  { value: "solar_return", label: "Solar Return" },
  { value: "lunar_return", label: "Lunar Return" },
  { value: "progression", label: "Progression" },
] as const;

interface FormData {
  chart_title: string;
  chart_type: ChartCreate["chart_type"];
  birth_date: string;
  birth_time: string;
  birth_city: string;
  birth_lat: string;
  birth_lon: string;
}

export default function NewChartPage() {
  const { getToken } = useAuth();
  const router = useRouter();

  const [form, setForm] = useState<FormData>({
    chart_title: "",
    chart_type: "natal",
    birth_date: "",
    birth_time: "",
    birth_city: "",
    birth_lat: "",
    birth_lon: "",
  });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function handleChange(e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);

    const lat = parseFloat(form.birth_lat);
    const lon = parseFloat(form.birth_lon);

    if (isNaN(lat) || isNaN(lon)) {
      setError("Latitude and longitude must be valid numbers.");
      return;
    }

    setSubmitting(true);
    try {
      const token = await getToken();
      const payload: ChartCreate = {
        birth_date: form.birth_date,
        birth_time: form.birth_time,
        birth_city: form.birth_city,
        birth_lat: lat,
        birth_lon: lon,
        chart_type: form.chart_type,
        chart_title: form.chart_title || undefined,
      };
      const chart = await chartsApi.create(token!, payload);
      router.push(`/charts/${chart.id}`);
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        "Could not create chart. Check that the backend is running.";
      setError(msg);
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white border-b border-gray-200">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center gap-3">
          <Link href="/dashboard" className="text-gray-400 hover:text-gray-600 text-sm">
            ← Dashboard
          </Link>
          <span className="text-gray-300">/</span>
          <span className="text-sm font-medium text-gray-700">New chart</span>
        </div>
      </nav>

      <main className="max-w-xl mx-auto px-4 py-10">
        <h1 className="text-2xl font-bold text-gray-900 mb-1">New astrological chart</h1>
        <p className="text-gray-500 text-sm mb-8">
          Enter birth data to calculate planetary positions.
        </p>

        <form onSubmit={handleSubmit} className="card flex flex-col gap-5">
          {/* Title */}
          <div>
            <label className="label" htmlFor="chart_title">
              Chart title <span className="text-gray-400 font-normal">(optional)</span>
            </label>
            <input
              id="chart_title"
              name="chart_title"
              type="text"
              value={form.chart_title}
              onChange={handleChange}
              placeholder="e.g. Maria's natal chart"
              className="input"
            />
          </div>

          {/* Chart type */}
          <div>
            <label className="label" htmlFor="chart_type">
              Chart type
            </label>
            <select
              id="chart_type"
              name="chart_type"
              value={form.chart_type}
              onChange={handleChange}
              className="input"
              required
            >
              {CHART_TYPES.map((t) => (
                <option key={t.value} value={t.value}>
                  {t.label}
                </option>
              ))}
            </select>
          </div>

          <hr className="border-gray-100" />

          {/* Birth date */}
          <div>
            <label className="label" htmlFor="birth_date">
              Birth date
            </label>
            <input
              id="birth_date"
              name="birth_date"
              type="date"
              value={form.birth_date}
              onChange={handleChange}
              className="input"
              required
            />
          </div>

          {/* Birth time */}
          <div>
            <label className="label" htmlFor="birth_time">
              Birth time
            </label>
            <input
              id="birth_time"
              name="birth_time"
              type="time"
              step="1"
              value={form.birth_time}
              onChange={handleChange}
              className="input"
              required
            />
          </div>

          {/* Birth city */}
          <div>
            <label className="label" htmlFor="birth_city">
              Birth city
            </label>
            <input
              id="birth_city"
              name="birth_city"
              type="text"
              value={form.birth_city}
              onChange={handleChange}
              placeholder="e.g. Mexico City"
              className="input"
              required
            />
          </div>

          {/* Coordinates */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label" htmlFor="birth_lat">
                Latitude
              </label>
              <input
                id="birth_lat"
                name="birth_lat"
                type="number"
                step="any"
                min="-90"
                max="90"
                value={form.birth_lat}
                onChange={handleChange}
                placeholder="19.4326"
                className="input"
                required
              />
            </div>
            <div>
              <label className="label" htmlFor="birth_lon">
                Longitude
              </label>
              <input
                id="birth_lon"
                name="birth_lon"
                type="number"
                step="any"
                min="-180"
                max="180"
                value={form.birth_lon}
                onChange={handleChange}
                placeholder="-99.1332"
                className="input"
                required
              />
            </div>
          </div>

          <p className="text-xs text-gray-400 -mt-2">
            Find coordinates at{" "}
            <span className="font-medium">latlong.net</span> or Google Maps (right-click → &quot;What&apos;s here?&quot;).
          </p>

          {error && (
            <div className="rounded-lg bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3">
              {error}
            </div>
          )}

          <div className="flex gap-3 pt-1">
            <button type="submit" disabled={submitting} className="btn-primary flex-1">
              {submitting ? "Calculating…" : "Create chart"}
            </button>
            <Link href="/dashboard" className="btn-secondary">
              Cancel
            </Link>
          </div>
        </form>
      </main>
    </div>
  );
}
