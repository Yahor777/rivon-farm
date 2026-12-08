import { MyComposition } from "./Composition";
import { EndCardCompositions } from "./EndCards";
import { Pilot1Compositions } from "./Pilot1";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <EndCardCompositions />
      <Pilot1Compositions />
    </>
  );
};
