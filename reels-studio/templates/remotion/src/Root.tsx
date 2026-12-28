import React from "react";
import { Composition } from "remotion";
import { ScienceReel, type ReelProps } from "./ScienceReel";

const defaultTimeline: ReelProps["timeline"] = {
  episode_id: "sample",
  language: "en",
  badge: "CLASS 9 • CHEMISTRY",
  title: "One Filter for EVERY Mixture?",
  total_duration_s: 6,
  scenes: [
    {
      id: "01",
      kind: "hook",
      speaker: "Dhruv",
      speaker_color: "#F5C451",
      headline: "ONE FILTER = ALL?",
      subtext: "Muddy water • Salt water • Milk",
      caption: "Can one filter separate all three mixtures?",
      formula: "Mixture → Choose Method",
      bullets: ["Muddy water", "Salt water", "Milk"],
      accent: "#F5C451",
      start_s: 0,
      duration_s: 6,
    },
  ],
};

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="ScienceReelVertical"
      component={ScienceReel}
      width={1080}
      height={1920}
      fps={30}
      durationInFrames={180}
      defaultProps={{ timeline: defaultTimeline }}
      calculateMetadata={({ props }) => {
        const tl = (props as ReelProps).timeline;
        const totalSec = Math.max(1, Number(tl?.total_duration_s || 6));
        return {
          durationInFrames: Math.ceil(totalSec * 30),
        };
      }}
    />
  );
};
