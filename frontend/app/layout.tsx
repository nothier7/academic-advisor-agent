import type { Metadata } from "next";

import "./globals.css";


export const metadata: Metadata = {
  title: "Academic Advisor Agent",
  description: "Deterministic academic planning with grounded explanations.",
};


export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

