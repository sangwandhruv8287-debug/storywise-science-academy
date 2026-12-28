import React from "react";
import {
  AbsoluteFill,
  interpolate,
  Sequence,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export interface TimelineScene {
  id: string;
  kind: string;
  speaker: string;
  speaker_color: string;
  headline: string;
  subtext?: string;
  caption?: string;
  formula?: string;
  bullets?: string[];
  accent?: string;
  start_s: number;
  duration_s: number;
}

export type ReelProps = {
  timeline: {
    episode_id: string;
    language: "en" | "hi";
    badge?: string;
    title: string;
    total_duration_s: number;
    scenes: TimelineScene[];
  };
};

const SceneCard: React.FC<{
  scene: TimelineScene;
  badge: string;
  lang: "en" | "hi";
  sceneIndex: number;
  totalScenes: number;
}> = ({ scene, badge, lang, sceneIndex, totalScenes }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const accent = scene.accent || "#F5C451";
  const fontFamily =
    lang === "hi"
      ? "'Noto Sans Devanagari', 'Noto Sans', sans-serif"
      : "'Noto Sans', sans-serif";

  const enter = spring({ frame, fps, config: { damping: 16, stiffness: 130 } });
  const fadeOut = interpolate(
    frame,
    [Math.max(0, durationInFrames - 8), durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const scale = interpolate(enter, [0, 1], [0.94, 1]);
  const translateY = interpolate(enter, [0, 1], [44, 0]);
  const progressPct = Math.min(100, ((sceneIndex + frame / Math.max(1, durationInFrames)) / Math.max(1, totalScenes)) * 100);

  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(circle at 20% 18%, #1D3E5E 0%, #10243A 55%, #0A1828 100%)",
        fontFamily,
        color: "#F4F7FB",
        padding: "185px 105px 450px 75px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        opacity: fadeOut,
      }}
    >
      <div>
        <div
          style={{
            width: "100%",
            height: 12,
            borderRadius: 99,
            background: "#234263",
            overflow: "hidden",
            marginBottom: 26,
          }}
        >
          <div
            style={{
              width: `${progressPct}%`,
              height: "100%",
              background: accent,
              borderRadius: 99,
            }}
          />
        </div>
        <div
          style={{
            display: "inline-block",
            padding: "12px 28px",
            borderRadius: 999,
            background: "rgba(10,24,40,0.92)",
            border: `3px solid ${accent}`,
            color: accent,
            fontSize: 30,
            fontWeight: 700,
          }}
        >
          {badge}
        </div>
      </div>

      <div
        style={{
          transform: `translateY(${translateY}px) scale(${scale})`,
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontSize: 78,
            fontWeight: 800,
            lineHeight: 1.15,
            marginBottom: 20,
          }}
        >
          {scene.headline}
        </div>
        {scene.subtext && (
          <div style={{ fontSize: 38, color: "#B8C7D9", lineHeight: 1.35 }}>
            {scene.subtext}
          </div>
        )}
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
        {scene.formula && (
          <div
            style={{
              textAlign: "center",
              fontSize: 42,
              fontWeight: 700,
              color: accent,
              background: "rgba(10,24,40,0.9)",
              border: `3px solid ${accent}`,
              borderRadius: 24,
              padding: "22px 28px",
            }}
          >
            {scene.formula}
          </div>
        )}
        {(scene.bullets || []).slice(0, 3).map((item, i) => {
          const itemSpring = spring({
            frame: Math.max(0, frame - i * 6),
            fps,
            config: { damping: 14, stiffness: 120 },
          });
          return (
            <div
              key={i}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 18,
                fontSize: 40,
                fontWeight: 600,
                background: "rgba(23,50,79,0.94)",
                border: "2px solid #2B4E73",
                borderRadius: 22,
                padding: "22px 30px",
                opacity: itemSpring,
                transform: `translateX(${interpolate(itemSpring, [0, 1], [-24, 0])}px)`,
              }}
            >
              <span
                style={{
                  width: 18,
                  height: 18,
                  borderRadius: "50%",
                  background: accent,
                  flexShrink: 0,
                }}
              />
              <span>{item}</span>
            </div>
          );
        })}
      </div>

      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        <div
          style={{
            padding: "14px 30px",
            borderRadius: 999,
            border: `3px solid ${scene.speaker_color || accent}`,
            background: "rgba(10,24,40,0.92)",
            color: scene.speaker_color || accent,
            fontSize: 32,
            fontWeight: 700,
          }}
        >
          ● {scene.speaker}
        </div>
        <div style={{ fontSize: 28, color: "#B8C7D9", fontWeight: 600 }}>
          {sceneIndex + 1}/{totalScenes}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const ScienceReel: React.FC<ReelProps> = ({ timeline }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: "#10243A" }}>
      {timeline.scenes.map((scene, idx) => {
        const from = Math.round(scene.start_s * fps);
        const duration = Math.max(15, Math.round(scene.duration_s * fps));
        return (
          <Sequence key={scene.id} from={from} durationInFrames={duration}>
            <SceneCard
              scene={scene}
              badge={timeline.badge || "STORYWISE SCIENCE"}
              lang={timeline.language}
              sceneIndex={idx}
              totalScenes={timeline.scenes.length}
            />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
