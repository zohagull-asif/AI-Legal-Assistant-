"use client";

import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { AlertTriangle, AlertCircle, Info, CheckCircle } from "lucide-react";
import { Progress } from "@/components/ui/progress";

interface Risk {
  risk_id: string;
  severity: "critical" | "high" | "medium" | "low";
  category: string;
  title: string;
  description: string;
  score: number;
}

interface RiskDashboardProps {
  overallScore: number;
  riskLevel: string;
  risks: Risk[];
  summary: {
    by_severity: {
      critical: number;
      high: number;
      medium: number;
      low: number;
    };
  };
}

export function RiskDashboard({ overallScore, riskLevel, risks, summary }: RiskDashboardProps) {
  const getRiskColor = (severity: string) => {
    switch (severity) {
      case "critical":
        return "bg-red-500";
      case "high":
        return "bg-orange-500";
      case "medium":
        return "bg-yellow-500";
      case "low":
        return "bg-green-500";
      default:
        return "bg-gray-500";
    }
  };

  const getRiskIcon = (severity: string) => {
    switch (severity) {
      case "critical":
        return <AlertTriangle className="w-5 h-5 text-red-500" />;
      case "high":
        return <AlertCircle className="w-5 h-5 text-orange-500" />;
      case "medium":
        return <Info className="w-5 h-5 text-yellow-500" />;
      case "low":
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      default:
        return null;
    }
  };

  const getRiskBadgeVariant = (severity: string) => {
    switch (severity) {
      case "critical":
        return "destructive";
      case "high":
        return "warning";
      case "medium":
        return "secondary";
      case "low":
        return "success";
      default:
        return "default";
    }
  };

  return (
    <div className="space-y-6">
      {/* Overall Risk Score */}
      <Card className="p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xl font-semibold">Overall Risk Assessment</h3>
          <Badge variant={getRiskBadgeVariant(riskLevel)} className="text-sm">
            {riskLevel.toUpperCase()}
          </Badge>
        </div>

        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-600">Risk Score</span>
            <span className="text-2xl font-bold">{overallScore.toFixed(1)}/10</span>
          </div>
          <Progress
            value={overallScore * 10}
            className={`h-3 ${getRiskColor(riskLevel)}`}
          />
        </div>
      </Card>

      {/* Risk Summary by Severity */}
      <Card className="p-6">
        <h3 className="text-lg font-semibold mb-4">Risk Breakdown</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center p-4 bg-red-50 rounded-lg">
            <AlertTriangle className="w-8 h-8 text-red-500 mx-auto mb-2" />
            <div className="text-2xl font-bold text-red-700">
              {summary.by_severity.critical}
            </div>
            <div className="text-sm text-gray-600">Critical</div>
          </div>

          <div className="text-center p-4 bg-orange-50 rounded-lg">
            <AlertCircle className="w-8 h-8 text-orange-500 mx-auto mb-2" />
            <div className="text-2xl font-bold text-orange-700">
              {summary.by_severity.high}
            </div>
            <div className="text-sm text-gray-600">High</div>
          </div>

          <div className="text-center p-4 bg-yellow-50 rounded-lg">
            <Info className="w-8 h-8 text-yellow-500 mx-auto mb-2" />
            <div className="text-2xl font-bold text-yellow-700">
              {summary.by_severity.medium}
            </div>
            <div className="text-sm text-gray-600">Medium</div>
          </div>

          <div className="text-center p-4 bg-green-50 rounded-lg">
            <CheckCircle className="w-8 h-8 text-green-500 mx-auto mb-2" />
            <div className="text-2xl font-bold text-green-700">
              {summary.by_severity.low}
            </div>
            <div className="text-sm text-gray-600">Low</div>
          </div>
        </div>
      </Card>

      {/* Individual Risks */}
      <div className="space-y-4">
        <h3 className="text-lg font-semibold">Identified Risks</h3>
        {risks.map((risk) => (
          <Card key={risk.risk_id} className="p-5 hover:shadow-md transition-shadow">
            <div className="flex items-start space-x-4">
              <div className="flex-shrink-0 mt-1">{getRiskIcon(risk.severity)}</div>

              <div className="flex-1 space-y-3">
                {/* Header */}
                <div className="flex items-start justify-between">
                  <div>
                    <h4 className="font-semibold text-lg">{risk.title}</h4>
                    <div className="flex items-center space-x-2 mt-1">
                      <Badge variant={getRiskBadgeVariant(risk.severity)}>
                        {risk.severity}
                      </Badge>
                      <span className="text-sm text-gray-500">{risk.category.replace(/_/g, " ")}</span>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-gray-700">
                      {risk.score.toFixed(1)}
                    </div>
                    <div className="text-xs text-gray-500">Risk Score</div>
                  </div>
                </div>

                {/* Description */}
                <p className="text-gray-600 text-sm leading-relaxed">
                  {risk.description}
                </p>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
