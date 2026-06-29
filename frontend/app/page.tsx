import Link from "next/link";

export default async function HomePage() {
  // Clerk auth disabled — configure CLERK keys to enable auto-redirect
  return (
    <main className="min-h-screen flex flex-col items-center justify-center bg-gradient-to-br from-brand-900 via-brand-700 to-indigo-900 text-white px-4">
      <div className="text-center max-w-2xl">
        <div className="text-6xl mb-6">✨</div>
        <h1 className="text-5xl font-bold mb-4 tracking-tight">AI Astrology Platform</h1>
        <p className="text-xl text-brand-100 mb-10">
          Natal charts, AI interpretations and professional tools — all in one place.
        </p>
        <div className="flex gap-4 justify-center">
          <Link href="/sign-up" className="btn-primary text-base px-6 py-3">
            Get started free
          </Link>
          <Link
            href="/sign-in"
            className="btn-secondary text-base px-6 py-3 bg-white/10 border-white/30 text-white hover:bg-white/20"
          >
            Sign in
          </Link>
        </div>
      </div>
    </main>
  );
}
