import { Composition, Folder, staticFile } from "remotion";
import { loadFont } from "@remotion/fonts";
import { Surinam, SURINAM_FRAMES } from "./surinam/Surinam";

loadFont({ family: "Nunito", url: staticFile("fonts/Nunito.ttf"), weight: "200 1000" });
loadFont({ family: "Caveat", url: staticFile("fonts/Caveat.ttf"), weight: "400 700" });

export const RemotionRoot: React.FC = () => {
  return (
    <Folder name="LittleMapStories">
      <Composition id="Surinam" component={Surinam} durationInFrames={SURINAM_FRAMES} fps={30} width={1080} height={1920} />
      <Composition
        id="SurinamCanli"
        component={Surinam}
        defaultProps={{ alive: true }}
        durationInFrames={SURINAM_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="SurinamKapak"
        component={Surinam}
        defaultProps={{ alive: true, kapak: true }}
        durationInFrames={SURINAM_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
    </Folder>
  );
};
