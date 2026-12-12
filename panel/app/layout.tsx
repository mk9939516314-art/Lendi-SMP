import "./globals.css";
import type { Viewport } from "next";
export const metadata = { title: "Lendi Panel", description: "Server control panel for Lendi SMP", icons: { icon: "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Crect width='16' height='16' fill='%235da130'/%3E%3Crect y='5' width='16' height='11' fill='%237a5230'/%3E%3C/svg%3E" } };
export const viewport: Viewport = { width: "device-width", initialScale: 1, viewportFit: "cover", interactiveWidget: "resizes-content", themeColor: "#0b0d0a" };
export default function L({ children }: { children: React.ReactNode }) { return <html lang="en"><body>{children}</body></html>; }
