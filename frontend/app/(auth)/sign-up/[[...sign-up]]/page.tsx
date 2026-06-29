import Link from "next/link";

// Clerk not configured yet — shows placeholder until CLERK keys are added
export default function SignUpPage() {
  return (
    <main className="min-h-screen flex items-center justify-center bg-gradient-to-br from-brand-900 via-brand-700 to-indigo-900">
      <div className="bg-white rounded-2xl shadow-xl p-10 max-w-sm w-full text-center">
        <div className="text-4xl mb-4">✨</div>
        <h1 className="text-xl font-bold text-gray-900 mb-2">Sign up coming soon</h1>
        <p className="text-gray-500 text-sm mb-6">
          Authentication is being configured. Check back shortly.
        </p>
        <Link href="/" className="text-sm text-brand-600 hover:underline">
          ← Back to home
        </Link>
      </div>
    </main>
  );
}
