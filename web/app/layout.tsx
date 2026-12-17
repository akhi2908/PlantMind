import type { Metadata } from "next";
import { IBM_Plex_Mono, IBM_Plex_Sans, Syne } from "next/font/google";
import { ClerkProvider } from "@clerk/nextjs";
import { Shell } from "@/components/Shell";
import "./globals.css";

const syne = Syne({ subsets: ["latin"], weight: ["600", "700"], variable: "--font-syne", display: "swap" });
const plex = IBM_Plex_Sans({ subsets: ["latin"], weight: ["400", "500", "600"], variable: "--font-plex", display: "swap" });
const mono = IBM_Plex_Mono({ subsets: ["latin"], weight: ["400", "500"], variable: "--font-plex-mono", display: "swap" });

export const metadata: Metadata = { title: "PlantMind", description: "AI agents running an industrial plant" };

const clerkKey = process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const body = (
    <html lang="en" className={`${syne.variable} ${plex.variable} ${mono.variable}`}>
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
  return clerkKey ? <ClerkProvider publishableKey={clerkKey}>{body}</ClerkProvider> : body;
}
