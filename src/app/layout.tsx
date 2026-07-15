import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Strategy Game Agent",
  description: "Multi-agent content strategy optimizer for Xiaohongshu content."
};

export default function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
}
