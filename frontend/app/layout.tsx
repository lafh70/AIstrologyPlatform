import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "AI Astrology Platform",
  description: "AI-powered astrology platform for professionals and enthusiasts",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={inter.className}>
        {/* ClerkProvider disabled — configure CLERK keys to re-enable */}
        {children}
      </body>
    </html>
  );
}
