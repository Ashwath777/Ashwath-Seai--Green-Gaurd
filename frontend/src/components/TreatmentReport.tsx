// frontend/src/components/TreatmentReport.tsx
// Drop this into your existing frontend components folder.
// Import and use: <TreatmentReport report={...} confidence_pct={...} />

import React from "react";
import { TreatmentReport as T, getSeverityColor } from "../services/api";

interface Props {
  report: T;
  confidence_pct: number;
  inference_source: string;
  processing_time_ms: number;
}

const Card = ({ title, children }: { title: string; children: React.ReactNode }) => (
  <div style={{ background: "#fff", border: "1px solid #e5e7eb", borderRadius: 10, padding: "16px 20px", marginBottom: 16 }}>
    <h3 style={{ margin: "0 0 12px", fontSize: 15, color: "#374151" }}>{title}</h3>
    <div style={{ fontSize: 14, color: "#4b5563" }}>{children}</div>
  </div>
);

const Stat = ({ label, value }: { label: string; value: string }) => (
  <div>
    <div style={{ fontSize: 11, color: "#9ca3af", textTransform: "uppercase", letterSpacing: 0.5 }}>{label}</div>
    <div style={{ fontSize: 13, color: "#1f2937", fontWeight: 500, marginTop: 2 }}>{value}</div>
  </div>
);

const TreatmentReport: React.FC<Props> = ({ report, confidence_pct, inference_source, processing_time_ms }) => (
  <div style={{ fontFamily: "system-ui,sans-serif", maxWidth: 800, margin: "0 auto", padding: "0 16px" }}>

    {/* Header */}
    <div style={{ background: "linear-gradient(135deg,#1e3a1e,#2d5a27)", color: "#fff", borderRadius: 12, padding: "24px 28px", marginBottom: 20 }}>
      <div style={{ fontSize: 13, opacity: 0.7, marginBottom: 6 }}>🌿 Disease Detected</div>
      <h2 style={{ margin: "0 0 4px", fontSize: 24 }}>{report.common_name || report.disease_name}</h2>
      <div style={{ fontSize: 13, opacity: 0.8 }}>{report.affected_plant} · {confidence_pct.toFixed(1)}% confidence</div>
      <div style={{ display: "inline-block", marginTop: 12, padding: "4px 14px", borderRadius: 20, background: getSeverityColor(report.severity), fontSize: 13, fontWeight: 600 }}>
        {report.severity} Severity
      </div>
      <div style={{ marginTop: 10, fontSize: 11, opacity: 0.6 }}>⚡ {inference_source} · {processing_time_ms}ms · AI: {report.llm_provider}</div>
    </div>

    {/* Description */}
    <Card title="📋 About This Disease">
      <p style={{ margin: "0 0 12px", lineHeight: 1.6 }}>{report.description}</p>
      <div style={{ display: "flex", gap: 16, flexWrap: "wrap" }}>
        <Stat label="Yield Loss" value={report.estimated_yield_loss} />
        <Stat label="Recovery Time" value={report.recovery_time} />
      </div>
    </Card>

    {/* Symptoms + Causes */}
    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: 16 }}>
      <Card title="🔍 Symptoms">
        <ul style={{ margin: 0, paddingLeft: 18 }}>{report.symptoms.map((s, i) => <li key={i} style={{ marginBottom: 4 }}>{s}</li>)}</ul>
      </Card>
      <Card title="⚠️ Causes">
        <ul style={{ margin: 0, paddingLeft: 18 }}>{report.causes.map((c, i) => <li key={i} style={{ marginBottom: 4 }}>{c}</li>)}</ul>
      </Card>
    </div>

    {/* Immediate Treatment */}
    <Card title="🚨 Immediate Treatment">
      <ol style={{ margin: 0, paddingLeft: 20 }}>{report.immediate_treatment.map((s, i) => <li key={i} style={{ marginBottom: 8, lineHeight: 1.5 }}>{s}</li>)}</ol>
    </Card>

    {/* Chemical Treatment */}
    <Card title="💊 Chemical Treatment">
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
        <Stat label="Product" value={report.chemical_treatment.fungicide_or_pesticide} />
        <Stat label="Dosage" value={report.chemical_treatment.dosage} />
        <Stat label="Application" value={report.chemical_treatment.application} />
        <Stat label="Frequency" value={report.chemical_treatment.frequency} />
      </div>
    </Card>

    {/* Organic + Prevention */}
    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: 16 }}>
      <Card title="🌱 Organic Alternatives">
        <ul style={{ margin: 0, paddingLeft: 18 }}>{report.organic_treatment.map((o, i) => <li key={i} style={{ marginBottom: 4 }}>{o}</li>)}</ul>
      </Card>
      <Card title="🛡️ Prevention Tips">
        <ul style={{ margin: 0, paddingLeft: 18 }}>{report.prevention_tips.map((p, i) => <li key={i} style={{ marginBottom: 4 }}>{p}</li>)}</ul>
      </Card>
    </div>

    {/* Expert advice */}
    <div style={{ background: "#fef3c7", border: "1px solid #fbbf24", borderRadius: 8, padding: "14px 18px", marginBottom: 20, fontSize: 14 }}>
      <strong>👨‍⚕️ Seek Expert Help When: </strong>{report.when_to_seek_expert}
    </div>
  </div>
);

export default TreatmentReport;
