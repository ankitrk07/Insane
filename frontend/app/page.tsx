import Link from "next/link";
import { Navbar } from "@/components/layout/Navbar";
import { Footer } from "@/components/layout/Footer";
import { HeroSourceInput } from "@/components/upload/HeroSourceInput";
import { LandingPricingPreview } from "@/components/pricing/LandingPricingPreview";

const STEPS = [
  { title: "Submit", body: "Paste a video URL or upload an MP4 and tell us which languages and steps you want." },
  { title: "AI Processes", body: "We transcribe, translate, dub, lip-sync, and upscale — watch each step light up live." },
  { title: "Download", body: "Preview the result, request tweaks if needed, then approve and download the final cut." },
];

export default function LandingPage() {
  return (
    <div className="flex min-h-screen flex-col">
      <Navbar />

      <main className="flex-1">
        <section className="mx-auto max-w-4xl px-6 pb-20 pt-24 text-center">
          <h1 className="text-4xl font-bold tracking-tight md:text-6xl">
            Turn any video into any language.
            <br />
            <span className="bg-accent-gradient bg-clip-text text-transparent">Automatically.</span>
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg text-muted">
            AI-powered translation, dubbing, lip-sync, and upscaling — from a source URL or upload to a finished,
            localized video.
          </p>

          <div className="mt-10">
            <HeroSourceInput />
          </div>
        </section>

        <section id="how-it-works" className="mx-auto max-w-5xl px-6 py-20">
          <h2 className="text-center text-3xl font-bold">How it works</h2>
          <div className="mt-12 grid gap-8 md:grid-cols-3">
            {STEPS.map((step, i) => (
              <div key={step.title} className="card p-8">
                <span className="bg-accent-gradient bg-clip-text text-4xl font-bold text-transparent">
                  {String(i + 1).padStart(2, "0")}
                </span>
                <h3 className="mt-4 text-xl font-semibold">{step.title}</h3>
                <p className="mt-2 text-sm text-muted">{step.body}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="mx-auto max-w-5xl px-6 py-20">
          <h2 className="text-center text-3xl font-bold">See it in action</h2>
          <div className="mt-10 grid gap-6 md:grid-cols-2">
            <div className="card aspect-video overflow-hidden">
              <div className="flex h-full w-full items-center justify-center text-muted">Before (source)</div>
            </div>
            <div className="card aspect-video overflow-hidden shadow-glow">
              <div className="flex h-full w-full items-center justify-center text-muted">After (localized)</div>
            </div>
          </div>
        </section>

        <section className="mx-auto max-w-5xl px-6 py-20">
          <h2 className="text-center text-3xl font-bold">Simple, transparent pricing</h2>
          <p className="mt-3 text-center text-muted">Start free. Upgrade when you need more.</p>
          <div className="mt-12">
            <LandingPricingPreview />
          </div>
          <p className="mt-8 text-center text-sm text-muted">
            <Link href="/pricing" className="text-accent-to hover:underline">
              See full plan comparison →
            </Link>
          </p>
        </section>
      </main>

      <Footer />
    </div>
  );
}
