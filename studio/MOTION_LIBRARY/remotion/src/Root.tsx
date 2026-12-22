import { MyComposition } from "./Composition";
import { EndCardCompositions } from "./EndCards";
import { Pilot1Compositions } from "./Pilot1";
import { X13Compositions } from "./X13";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <EndCardCompositions />
      <Pilot1Compositions />
      <X13Compositions />
    </>
  );
};
