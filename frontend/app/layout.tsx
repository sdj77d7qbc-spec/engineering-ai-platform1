import type { ReactNode } from "react";
import "./globals.css";

export const metadata = {
  title: "Engineering AI Platform",
  description: "AI-assisted structural & geotechnical engineering",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="site-header">
          <strong>Engineering AI Platform</strong>
          <nav>
            <a href="/">Home</a>
            <a href="/dashboard">Dashboard</a>
            <a href="/engineering">Engineering</a>
            <a href="/projects">Projects</a>
          </nav>
        </header>
        <main className="site-main">{children}</main>
      </body>
    </html>
  );
}
