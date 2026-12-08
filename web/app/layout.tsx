import type { Metadata } from "next";
import { ClerkProvider } from "@clerk/nextjs";
import { Shell } from "@/components/Shell";
import "./globals.css";

export const metadata: Metadata = { title: "PlantMind", description: "AI agents running an industrial plant" };

const clerkKey = process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const body = (
    <html lang="en">
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
  return clerkKey ? <ClerkProvider publishableKey={clerkKey}>{body}</ClerkProvider> : body;
}
