import { Composition, Folder, staticFile } from "remotion";
import { loadFont } from "@remotion/fonts";
import { Surinam, SURINAM_FRAMES } from "./surinam/Surinam";
import { Kablo, KABLO_FRAMES } from "./kablo/Kablo";
import { Savas, SAVAS_FRAMES } from "./savas/Savas";
import { Sulun, SULUN_FRAMES } from "./sulun/Sulun";
import { KanalIntro, KanalOutro, INTRO_FRAMES, OUTRO_FRAMES } from "./kanal/Kanal";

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
      <Composition
        id="Kablo"
        component={Kablo}
        durationInFrames={KABLO_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="KabloCanli"
        component={Kablo}
        defaultProps={{ alive: true }}
        durationInFrames={KABLO_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="KabloKapak"
        component={Kablo}
        defaultProps={{ alive: true, kapak: true }}
        durationInFrames={KABLO_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="Sulun"
        component={Sulun}
        defaultProps={{}}
        durationInFrames={SULUN_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="SulunCanli"
        component={Sulun}
        defaultProps={{ alive: true }}
        durationInFrames={SULUN_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="SulunUc"
        component={Sulun}
        defaultProps={{ alive: true, uc: true }}
        durationInFrames={SULUN_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="SulunKapak"
        component={Sulun}
        defaultProps={{ alive: true, kapak: true }}
        durationInFrames={SULUN_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="Savas"
        component={Savas}
        defaultProps={{}}
        durationInFrames={SAVAS_FRAMES}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="SavasCanli"
        component={Savas}
        defaultProps={{ alive: true }}
        durationInFrames={SAVAS_FRAMES}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="SavasKapak"
        component={Savas}
        defaultProps={{ alive: true, kapak: true }}
        durationInFrames={SAVAS_FRAMES}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition id="KanalIntro" component={KanalIntro} durationInFrames={INTRO_FRAMES} fps={30} width={1920} height={1080} />
      <Composition id="KanalOutro" component={KanalOutro} durationInFrames={OUTRO_FRAMES} fps={30} width={1920} height={1080} />
    </Folder>
  );
};
