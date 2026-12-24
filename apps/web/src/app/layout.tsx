import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "CubeLab Workbench",
  description:
    "Edit a Rubik's Cube sticker by sticker, scramble it, solve Cross + F2L, and step through the solution in 3D.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
