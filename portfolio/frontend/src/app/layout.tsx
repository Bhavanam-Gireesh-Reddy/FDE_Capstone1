import type { Metadata } from "next";
import { Shell } from "@/components/shell";
import "./globals.css";

export const metadata: Metadata = { title: { default: "TicketSense — Operations Overview", template: "%s · TicketSense" }, description: "Intelligent Support. Verified Resolution." };
export default function RootLayout({children}: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en" suppressHydrationWarning><body><Shell>{children}</Shell></body></html>;
}
