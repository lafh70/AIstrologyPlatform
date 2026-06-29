import Link from "next/link";

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white border-b border-gray-200">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <Link href="/dashboard" className="flex items-center gap-2 font-semibold text-brand-700">
            <span className="text-xl">✨</span>
            <span>AI Astrology</span>
          </Link>
          <div className="flex items-center gap-4">
            <Link href="/charts/new" className="btn-primary text-sm">
              + New chart
            </Link>
            {/* UserButton disabled — configure CLERK keys to enable */}
            <div className="w-8 h-8 rounded-full bg-brand-200 flex items-center justify-center text-xs text-brand-700 font-bold">
              ?
            </div>
          </div>
        </div>
      </nav>
      <main className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">{children}</main>
    </div>
  );
}
