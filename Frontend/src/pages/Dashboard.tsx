import React, { useEffect } from "react";
import { useWaste } from "@/contexts/WasteContext";
import { useAuth } from "@/contexts/AuthContext";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { downloadCertificate } from "@/services/api";
import { Trophy, Award } from "lucide-react";

export const Dashboard: React.FC = () => {
  const {
    totalPoints,
    totalWeight,
    progress,
    currentGoal,
    lastCompletedGoal,
    refreshStats,
  } = useWaste();

  const { authAxios } = useAuth();

  useEffect(() => {
    refreshStats();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleDownloadCertificate = async () => {
    if (!authAxios) return;
    try {
      await downloadCertificate(authAxios);
    } catch (error) {
      console.error("Error downloading certificate:", error);
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <div className="container mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold text-foreground mb-6">Dashboard</h1>

        <div className="grid md:grid-cols-2 gap-6">
          {/* Total Points */}
          <Card className="shadow-lg border-0">
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Trophy className="h-5 w-5 text-primary" />
                <span>Total Points</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-4xl font-bold">{totalPoints}</p>
              <p className="text-muted-foreground">Points earned so far</p>
            </CardContent>
          </Card>

          {/* Current Goal */}
          <Card className="shadow-lg border-0">
            <CardHeader>
              <CardTitle>Current Goal</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-lg font-medium">
                {lastCompletedGoal} → {currentGoal} points
              </p>
              <Progress value={progress} className="mt-2" />
              <p className="text-sm text-muted-foreground mt-1">
                {progress.toFixed(1)}% completed
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Total Weight */}
        <Card className="shadow-lg border-0 mt-6">
          <CardHeader>
            <CardTitle>Total Waste Submitted</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{totalWeight} kg</p>
            <p className="text-muted-foreground">
              Equivalent to {totalPoints} points
            </p>
          </CardContent>
        </Card>

        {/* Certificate Download */}
        {lastCompletedGoal > 0 && (
          <div className="mt-8 text-center">
            <Button
              onClick={handleDownloadCertificate}
              className="bg-gradient-to-r from-primary to-primary-glow"
            >
              <Award className="h-5 w-5 mr-2" />
              Download Certificate
            </Button>
            <p className="text-muted-foreground mt-2">
              🎉 You’ve completed {lastCompletedGoal} points milestone!
            </p>
          </div>
        )}
      </div>
    </div>
  );
};
