"use client";

import { useEffect, useState } from "react";
import { apiClient } from "@/lib/api";
import { Activity, ShieldCheck, Newspaper, Sparkles, CheckCircle2, Share2 } from "lucide-react";

interface HealthStatus {
  status: string;
  project: string;
  version: string;
  database: string;
  timestamp: string;
}

export default function Home() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiClient
      .get<HealthStatus>("/health")
      .then((res) => setHealth(res.data))
      .catch((err) => console.error("Health check error:", err))
      .finally(() => setLoading(false));
  }, []);

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100 flex flex-col justify-between p-8">
      <div className="max-w-6xl mx-auto w-full space-y-12">
        {/* Header */}
        <header className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-slate-800 pb-6 gap-4">
          <div>
            <h1 className="text-3xl font-bold tracking-tight bg-gradient-to-r from-sky-400 to-indigo-400 bg-clip-text text-transparent">
              AI Content Agent
            </h1>
            <p className="text-slate-400 text-sm mt-1">
              Production AI-Powered Content Automation & Approval Platform
            </p>
          </div>
          <div className="flex items-center gap-3 bg-slate-900 border border-slate-800 px-4 py-2 rounded-full text-xs font-mono">
            <Activity className="w-4 h-4 text-emerald-400 animate-pulse" />
            <span>Backend Status:</span>
            {loading ? (
              <span className="text-slate-500">Checking...</span>
            ) : health?.status === "online" ? (
              <span className="text-emerald-400 font-semibold">ONLINE ({health.database})</span>
            ) : (
              <span className="text-rose-400 font-semibold">OFFLINE</span>
            )}
          </div>
        </header>

        {/* Feature Cards Grid */}
        <section className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-slate-900/60 border border-slate-800 p-6 rounded-xl space-y-3 hover:border-slate-700 transition">
            <div className="w-10 h-10 rounded-lg bg-sky-500/10 border border-sky-500/20 flex items-center justify-center text-sky-400">
              <Newspaper className="w-5 h-5" />
            </div>
            <h3 className="text-lg font-semibold text-slate-200">1. News Collection</h3>
            <p className="text-slate-400 text-sm leading-relaxed">
              Monitors RSS feeds and APIs across OpenAI, DeepMind, Anthropic, TechCrunch, arXiv, and Hugging Face.
            </p>
          </div>

          <div className="bg-slate-900/60 border border-slate-800 p-6 rounded-xl space-y-3 hover:border-slate-700 transition">
            <div className="w-10 h-10 rounded-lg bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400">
              <Sparkles className="w-5 h-5" />
            </div>
            <h3 className="text-lg font-semibold text-slate-200">2. AI Pipeline</h3>
            <p className="text-slate-400 text-sm leading-relaxed">
              Generates summary, importance score, Instagram captions, WhatsApp messages, carousel text, and image prompts.
            </p>
          </div>

          <div className="bg-slate-900/60 border border-slate-800 p-6 rounded-xl space-y-3 hover:border-slate-700 transition">
            <div className="w-10 h-10 rounded-lg bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <h3 className="text-lg font-semibold text-slate-200">3. Approval Workflow</h3>
            <p className="text-slate-400 text-sm leading-relaxed">
              Strict multi-admin manual approval (<span className="text-amber-400 font-medium">Pending</span> → <span className="text-sky-400 font-medium">Review</span> → <span className="text-emerald-400 font-medium">Approve</span>) before publishing.
            </p>
          </div>
        </section>

        {/* Workflow State Diagram */}
        <section className="bg-slate-900/40 border border-slate-800/80 rounded-xl p-8 space-y-4">
          <h2 className="text-xl font-bold text-slate-200 flex items-center gap-2">
            <CheckCircle2 className="w-5 h-5 text-sky-400" />
            Approval Pipeline Lifecycle
          </h2>
          <div className="flex flex-wrap items-center gap-3 text-sm font-mono pt-2">
            <span className="px-3 py-1.5 rounded-md bg-amber-500/10 border border-amber-500/30 text-amber-300">Pending</span>
            <span className="text-slate-600">→</span>
            <span className="px-3 py-1.5 rounded-md bg-sky-500/10 border border-sky-500/30 text-sky-300">Review</span>
            <span className="text-slate-600">→</span>
            <span className="px-3 py-1.5 rounded-md bg-purple-500/10 border border-purple-500/30 text-purple-300">Edit</span>
            <span className="text-slate-600">→</span>
            <span className="px-3 py-1.5 rounded-md bg-emerald-500/10 border border-emerald-500/30 text-emerald-300">Approve</span>
            <span className="text-slate-600">→</span>
            <span className="px-3 py-1.5 rounded-md bg-indigo-500/10 border border-indigo-500/30 text-indigo-300 flex items-center gap-1.5">
              <Share2 className="w-3.5 h-3.5" />
              Publish (Instagram / WhatsApp Channel)
            </span>
          </div>
        </section>
      </div>

      {/* Footer */}
      <footer className="max-w-6xl mx-auto w-full border-t border-slate-800 pt-6 text-center text-xs text-slate-500">
        AI Content Agent Platform &bull; Clean Architecture &bull; Next.js 15 & FastAPI
      </footer>
    </main>
  );
}
