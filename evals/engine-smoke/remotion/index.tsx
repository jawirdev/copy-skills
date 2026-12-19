import React from 'react';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame} from 'remotion';
const Scene: React.FC = () => {
  const f=useCurrentFrame();
  return <AbsoluteFill style={{backgroundColor:'#111827'}}>
    <div style={{position:'absolute',left:10+f*8,top:30,width:36,height:30,background:'#ff4020',borderRadius:6}}/>
  </AbsoluteFill>;
};
const Root: React.FC = () => <Composition id="Main" component={Scene} durationInFrames={12} fps={12} width={160} height={90}/>;
registerRoot(Root);
