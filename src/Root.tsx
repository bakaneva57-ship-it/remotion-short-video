import { Composition, staticFile } from "remotion";
import {
  CaptionedVideo,
  calculateCaptionedVideoMetadata,
  captionedVideoSchema,
} from "./CaptionedVideo";
import { PlanId } from "./scenes/plans";

// Each <Composition> is an entry in the sidebar!

// Один ролик = одна композиция: id, файл видео в public/ и план сцен.
const VIDEOS: readonly { id: string; file: string; plan: PlanId }[] = [
  { id: "CaptionedVideo", file: "video.mp4", plan: "video1" },
  { id: "CaptionedVideo2", file: "video2.mp4", plan: "video2" },
  { id: "Slezy-8343", file: "s8343.mp4", plan: "s8343" },
  { id: "Slezy-8344", file: "s8344.mp4", plan: "s8344" },
  { id: "Slezy-8345", file: "s8345.mp4", plan: "s8345" },
];

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {VIDEOS.map((video) => (
        <Composition
          key={video.id}
          id={video.id}
          component={CaptionedVideo}
          calculateMetadata={calculateCaptionedVideoMetadata}
          schema={captionedVideoSchema}
          width={1080}
          height={1920}
          defaultProps={{
            src: staticFile(video.file),
            plan: video.plan,
          }}
        />
      ))}
    </>
  );
};
