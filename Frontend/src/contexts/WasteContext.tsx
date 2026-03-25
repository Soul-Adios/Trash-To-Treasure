import React, { createContext, useContext, useEffect, useState } from "react";
import { useAuth } from "./AuthContext";
import { getUserStats } from "@/services/api";

interface WasteContextType {
  totalPoints: number;
  totalWeight: number;
  progress: number;
  currentGoal: number;
  lastCompletedGoal: number;
  goalReached: boolean;
  refreshStats: () => Promise<void>;
}

const WasteContext = createContext<WasteContextType | undefined>(undefined);

export const WasteProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, authAxios } = useAuth();
  const [totalPoints, setTotalPoints] = useState(0);
  const [totalWeight, setTotalWeight] = useState(0);
  const [progress, setProgress] = useState(0);
  const [currentGoal, setCurrentGoal] = useState(100);
  const [lastCompletedGoal, setLastCompletedGoal] = useState(0);
  const [goalReached, setGoalReached] = useState(false);

  const refreshStats = async () => {
    if (!user || !authAxios) return;

    try {
      const data = await getUserStats(user.id, authAxios);

      setTotalPoints(data.totalPoints);
      setTotalWeight(data.totalWeight);
      setProgress(data.progress);
      setCurrentGoal(data.currentGoal);
      setLastCompletedGoal(data.lastCompletedGoal);
      setGoalReached(data.goalReached);
    } catch (error) {
      console.error("Error fetching stats:", error);
    }
  };

  useEffect(() => {
    refreshStats();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  return (
    <WasteContext.Provider
      value={{
        totalPoints,
        totalWeight,
        progress,
        currentGoal,
        lastCompletedGoal,
        goalReached,
        refreshStats,
      }}
    >
      {children}
    </WasteContext.Provider>
  );
};

export const useWaste = (): WasteContextType => {
  const context = useContext(WasteContext);
  if (!context) {
    throw new Error("useWaste must be used within a WasteProvider");
  }
  return context;
};
