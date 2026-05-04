// frontend/src/services/api.ts
// Connects React UI to FastAPI /predict and /analyze endpoints

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

import { PredictionResult as UIPredictionResult } from "@/types/api";

export interface TopPrediction {
  rank: number;
  disease_name: string;
  confidence_pct: number;
}

export interface PredictionResult {
  disease_name: string;
  confidence: number;
  confidence_pct: number;
  class_index: number;
  top_3: TopPrediction[];
  inference_source: string;
  processing_time_ms: number;
}

export interface TreatmentReport {
  disease_name: string;
  common_name: string;
  severity: "Low" | "Medium" | "High" | "Critical";
  affected_plant: string;
  description: string;
  symptoms: string[];
  causes: string[];
  immediate_treatment: string[];
  chemical_treatment: {
    fungicide_or_pesticide: string;
    dosage: string;
    application: string;
    frequency: string;
  };
  organic_treatment: string[];
  prevention_tips: string[];
  estimated_yield_loss: string;
  recovery_time: string;
  when_to_seek_expert: string;
  llm_provider?: string;
}

export interface AnalysisResult {
  prediction: PredictionResult;
  treatment_report: TreatmentReport;
  processing_time_ms: number;
}

export async function predictDisease(imageFile: File): Promise<PredictionResult> {
  const form = new FormData();
  form.append("file", imageFile);
  const res = await fetch(`${API_BASE}/api/predict`, { method: "POST", body: form });
  if (!res.ok) throw new Error((await res.json()).detail || "Prediction failed");
  return res.json();
}

export async function analyzeDisease(imageFile: File): Promise<AnalysisResult> {
  const form = new FormData();
  form.append("file", imageFile);
  const res = await fetch(`${API_BASE}/api/analyze`, { method: "POST", body: form });
  if (!res.ok) throw new Error((await res.json()).detail || "Analysis failed");
  return res.json();
}

export async function predict(imageFile: File): Promise<UIPredictionResult> {
  const analysis = await analyzeDisease(imageFile);
  const t = analysis.treatment_report;
  const p = analysis.prediction;
  
  return {
    label: p.disease_name,
    confidence: p.confidence_pct / 100,
    class_name: p.disease_name,
    plant: t.affected_plant,
    disease: t.common_name,
    severity: t.severity.toLowerCase(),
    severity_level: t.severity === "Low" ? 1 : t.severity === "Medium" ? 2 : t.severity === "High" ? 3 : 4,
    severity_color: getSeverityColor(t.severity),
    treatment: {
      chemical: `${t.chemical_treatment.fungicide_or_pesticide} (${t.chemical_treatment.dosage})`,
      cultural: t.organic_treatment.join(", "),
      preventive: t.prevention_tips.join(", ")
    },
    symptoms: t.symptoms,
    causes: t.causes.join(", "),
    urgency: t.when_to_seek_expert,
    economic_impact: t.estimated_yield_loss,
    timestamp: new Date().toISOString()
  };
}

export async function checkHealth() {
  const res = await fetch(`${API_BASE}/api/health`);
  return res.json();
}

export function getSeverityColor(s: string) {
  return ({ Low: "#22c55e", Medium: "#f59e0b", High: "#ef4444", Critical: "#7c3aed" } as any)[s] || "#6b7280";
}

export function formatDiseaseName(name: string) {
  const p = name.split("_");
  return p.length < 2 ? name : `${p[0]} — ${p.slice(1).join(" ").replace(/\b\w/g, c => c.toUpperCase())}`;
}
