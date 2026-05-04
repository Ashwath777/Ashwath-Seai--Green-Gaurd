import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { useMutation } from "@tanstack/react-query";
import { 
  Upload, 
  AlertCircle, 
  CheckCircle, 
  Loader2, 
  TrendingUp, 
  Leaf, 
  CloudSun, 
  Calendar,
  ChevronRight,
  Zap,
  LayoutDashboard
} from "lucide-react";
import { predict } from "@/services/api";
import { PredictionResult } from "@/types/api";
import { PredictionCard } from "@/components/PredictionCard";

export function HomePage() {
  const [prediction, setPrediction] = useState<PredictionResult | null>(null);
  const [recentScans, setRecentScans] = useState<any[]>([]);

  // Mock stats
  const stats = [
    { label: "Total Scans", value: "124", icon: LayoutDashboard, color: "text-blue-600", bg: "bg-blue-50" },
    { label: "Healthy Plants", value: "85%", icon: CheckCircle, color: "text-green-600", bg: "bg-green-50" },
    { label: "Alerts Issued", value: "12", icon: AlertCircle, color: "text-amber-600", bg: "bg-amber-50" },
    { label: "AI Accuracy", value: "99.2%", icon: Zap, color: "text-purple-600", bg: "bg-purple-50" },
  ];

  const mutation = useMutation({
    mutationFn: predict,
    onSuccess: (data) => {
      setPrediction(data);
      // Save to recent scans (mock)
      const newScan = {
        id: Date.now(),
        name: data.class_name,
        confidence: (data.confidence * 100).toFixed(1),
        date: new Date().toLocaleDateString(),
        status: data.label.toLowerCase().includes("healthy") ? "Healthy" : "Diseased"
      };
      setRecentScans(prev => [newScan, ...prev.slice(0, 4)]);
    },
  });

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      const file = acceptedFiles[0];
      if (file) {
        setPrediction(null);
        mutation.mutate(file);
      }
    },
    [mutation]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "image/*": [".png", ".jpg", ".jpeg", ".webp"] },
    multiple: false,
    maxSize: 10 * 1024 * 1024,
  });

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Welcome Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard Overview</h1>
          <p className="text-gray-500 mt-1">Welcome back, Ashwath! Here's what's happening with your crops.</p>
        </div>
        <div className="flex items-center space-x-3 bg-white p-2 rounded-2xl border border-gray-100 shadow-sm">
          <div className="p-2 bg-amber-50 rounded-xl">
            <CloudSun className="h-5 w-5 text-amber-600" />
          </div>
          <div>
            <p className="text-xs font-bold text-gray-400 uppercase">Weather</p>
            <p className="text-sm font-bold text-gray-900">24°C • Sunny</p>
          </div>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat, i) => {
          const Icon = stat.icon === LayoutDashboard ? TrendingUp : stat.icon;
          return (
            <div key={i} className="dashboard-card flex items-center space-x-4">
              <div className={`p-3 rounded-2xl ${stat.bg}`}>
                <Icon className={`h-6 w-6 ${stat.color}`} />
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">{stat.label}</p>
                <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Main Analysis Column */}
        <div className="lg:col-span-2 space-y-8">
          {/* Upload Area */}
          <section className="dashboard-card !p-0 overflow-hidden relative border-none shadow-xl ring-1 ring-black/5">
            <div className="absolute inset-0 bg-gradient-to-br from-primary-600/5 to-transparent pointer-events-none" />
            <div className="p-8">
              <div className="flex items-center justify-between mb-6">
                <div>
                  <h2 className="text-xl font-bold text-gray-900">New Diagnosis</h2>
                  <p className="text-sm text-gray-500">Upload a leaf photo for instant AI analysis</p>
                </div>
                <div className="p-2 bg-primary-100 rounded-lg">
                  <Leaf className="h-5 w-5 text-primary-600" />
                </div>
              </div>

              <div
                {...getRootProps()}
                className={`group relative border-2 border-dashed rounded-2xl p-12 text-center transition-all duration-300 cursor-pointer ${
                  isDragActive
                    ? "border-primary-500 bg-primary-50/50"
                    : "border-gray-200 hover:border-primary-400 hover:bg-gray-50/50"
                }`}
              >
                <input {...getInputProps()} />
                <div className="flex flex-col items-center space-y-4">
                  <div className="p-4 bg-white rounded-2xl shadow-sm border border-gray-100 group-hover:scale-110 transition-transform duration-300">
                    <Upload className="h-8 w-8 text-primary-600" />
                  </div>
                  <div>
                    <p className="text-lg font-bold text-gray-900">
                      {isDragActive ? "Drop image here" : "Click or drag image to upload"}
                    </p>
                    <p className="text-sm text-gray-500 mt-1">Supports JPG, PNG, WEBP (Max 10MB)</p>
                  </div>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center justify-center space-x-4 mt-8">
                <button className="btn-primary flex items-center space-x-2">
                  <Upload className="h-4 w-4" />
                  <span>Start Analysis</span>
                </button>
                <button className="btn-secondary">View Guidelines</button>
              </div>
            </div>
          </section>

          {/* Result Display */}
          {(mutation.isPending || mutation.isError || prediction) && (
            <div className="space-y-6 animate-slide-up">
              {mutation.isPending && (
                <div className="dashboard-card flex items-center justify-center p-12">
                  <div className="flex flex-col items-center space-y-4">
                    <div className="relative">
                      <Loader2 className="h-12 w-12 animate-spin text-primary-600" />
                      <div className="absolute inset-0 blur-xl bg-primary-600/20 animate-pulse" />
                    </div>
                    <span className="text-lg font-bold text-gray-900">GreenGaurd Ai is analyzing...</span>
                  </div>
                </div>
              )}

              {mutation.isError && (
                <div className="dashboard-card border-red-100 bg-red-50/30">
                  <div className="flex items-start space-x-4">
                    <div className="p-2 bg-red-100 rounded-lg">
                      <AlertCircle className="h-6 w-6 text-red-600" />
                    </div>
                    <div>
                      <h3 className="text-lg font-bold text-red-900">Analysis Error</h3>
                      <p className="text-red-700 mt-1">{(mutation.error as any)?.message || "Failed to process image."}</p>
                    </div>
                  </div>
                </div>
              )}

              {prediction && !mutation.isPending && (
                <div className="space-y-6">
                  <div className="dashboard-card bg-primary-900 text-white border-none shadow-primary-900/20">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-4">
                        <div className="p-2 bg-white/10 rounded-lg backdrop-blur-sm">
                          <CheckCircle className="h-6 w-6 text-primary-400" />
                        </div>
                        <div>
                          <h3 className="text-lg font-bold">Analysis Complete</h3>
                          <p className="text-primary-200 text-sm">Our AI has identified the following results.</p>
                        </div>
                      </div>
                      <div className="hidden sm:block text-right">
                        <p className="text-xs font-bold text-primary-400 uppercase">Process Time</p>
                        <p className="text-sm font-bold">1.2s</p>
                      </div>
                    </div>
                  </div>
                  <PredictionCard prediction={prediction} />
                </div>
              )}
            </div>
          )}
        </div>

        {/* Sidebar Features Column */}
        <div className="space-y-8">
          {/* Recent Scans */}
          <section className="dashboard-card">
            <div className="flex items-center justify-between mb-6">
              <h3 className="font-bold text-gray-900">Recent Scans</h3>
              <button className="text-primary-600 text-xs font-bold hover:underline">View All</button>
            </div>
            <div className="space-y-4">
              {recentScans.length > 0 ? (
                recentScans.map(scan => (
                  <div key={scan.id} className="flex items-center justify-between p-3 rounded-xl hover:bg-gray-50 transition-colors border border-transparent hover:border-gray-100">
                    <div className="flex items-center space-x-3">
                      <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${scan.status === "Healthy" ? "bg-green-100" : "bg-red-100"}`}>
                        <Leaf className={`h-5 w-5 ${scan.status === "Healthy" ? "text-green-600" : "text-red-600"}`} />
                      </div>
                      <div>
                        <p className="text-sm font-bold text-gray-900 truncate max-w-[120px]">{scan.name}</p>
                        <p className="text-xs text-gray-500">{scan.date}</p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className={`text-xs font-bold ${scan.status === "Healthy" ? "text-green-600" : "text-red-600"}`}>{scan.status}</p>
                      <p className="text-xs font-medium text-gray-400">{scan.confidence}%</p>
                    </div>
                  </div>
                ))
              ) : (
                <div className="py-8 text-center">
                  <Calendar className="h-8 w-8 text-gray-300 mx-auto mb-2" />
                  <p className="text-sm text-gray-400 font-medium">No recent scans yet</p>
                </div>
              )}
            </div>
          </section>

          {/* Quick Tips */}
          <section className="dashboard-card bg-gradient-to-br from-primary-600 to-primary-800 text-white border-none">
            <h3 className="font-bold mb-2">Pro Tip</h3>
            <p className="text-sm text-primary-100 leading-relaxed mb-4">
              For the best results, ensure the leaf is well-lit and centered in the frame with a clean background.
            </p>
            <button className="w-full py-2 bg-white/10 hover:bg-white/20 rounded-lg text-xs font-bold transition-colors flex items-center justify-center">
              Learn More <ChevronRight className="h-4 w-4 ml-1" />
            </button>
          </section>
        </div>
      </div>
    </div>
  );
}
