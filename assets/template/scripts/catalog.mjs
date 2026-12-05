export const CATALOG=[
 {id:'typography',name:'文字动画',composition:'Typography',module:'Typography',component:'TypographySample',palette:['#171512','#f8f1df','#f25535'],signature:{composition:'type-dominant-editorial',medium:'oversized-live-type',motion:'word-reflow-and-scale',transition:'type-mask-cut',sound:'rhythmic-key-tap'}},
 {id:'flat-mg',name:'扁平MG',composition:'FlatMG',module:'FlatMG',component:'FlatMGSample',palette:['#f6cb52','#f36748','#82b9a5'],signature:{composition:'vector-diagram-stage',medium:'solid-vector-shapes',motion:'path-and-shape-morph',transition:'shape-wipe',sound:'rubber-morph-pop'}},
 {id:'hud',name:'科技HUD',composition:'HUD',module:'HUD',component:'HUDSample',palette:['#071622','#55d9e8','#f19a56'],signature:{composition:'radial-target-interface',medium:'technical-wireframe',motion:'scan-and-lock',transition:'scan-reveal',sound:'scan-ping'}},
 {id:'minimal',name:'商务极简',composition:'Minimal',module:'Minimal',component:'MinimalSample',palette:['#f5f3eb','#263c35','#9b7651'],signature:{composition:'editorial-whitespace-columns',medium:'clean-photo-and-rule',motion:'restrained-eased-slide',transition:'quiet-editorial-cut',sound:'soft-click'}},
 {id:'data-viz',name:'数据可视化',composition:'DataViz',module:'DataViz',component:'DataVizSample',palette:['#edf1f4','#244f75','#ef9860'],signature:{composition:'chart-and-timeline-led',medium:'traceable-data-marks',motion:'axis-reveal-and-count',transition:'chart-state-update',sound:'count-ticks'}},
 {id:'doodle',name:'手绘涂鸦',composition:'Doodle',module:'Doodle',component:'DoodleSample',palette:['#fff5da','#27211d','#e3543d'],signature:{composition:'freehand-annotation-map',medium:'growing-irregular-strokes',motion:'stroke-draw-and-wobble',transition:'scribble-reveal',sound:'pencil-scratch'}},
 {id:'paper',name:'拼贴剪纸',composition:'Paper',module:'Paper',component:'PaperSample',palette:['#ede1c8','#bb4834','#263c34'],signature:{composition:'overlapping-photo-collage',medium:'torn-paper-and-tape',motion:'layer-drop-and-occlude',transition:'paper-tear-swipe',sound:'paper-rustle'}},
 {id:'pixel',name:'复古像素',composition:'Pixel',module:'Pixel',component:'PixelSample',palette:['#152346','#f4ce5f','#ec7861'],signature:{composition:'retro-game-world',medium:'low-resolution-grid',motion:'quantized-step-motion',transition:'tile-wipe',sound:'eight-bit-bleep'}},
 {id:'three-d',name:'3D动画',composition:'ThreeD',module:'ThreeD',component:'ThreeDSample',palette:['#f7e8cf','#eeb879','#a5baa4'],signature:{composition:'volumetric-studio-stage',medium:'real-lit-mesh-and-texture',motion:'camera-orbit-and-depth',transition:'spatial-object-exchange',sound:'rounded-spatial-pop'}},
 {id:'mixed-media',name:'影像混合',composition:'MixedMedia',module:'MixedMedia',component:'MixedMediaSample',palette:['#161a18','#f5ebd4','#d85b37'],signature:{composition:'live-action-montage-panels',medium:'footage-and-photo-masks',motion:'image-pan-and-match-cut',transition:'film-strip-and-split',sound:'film-shutter-swish'}},
].map(x=>({...x,version:'4.0.0',signature:{...x.signature,composition:`full-primary-${x.id}-showcase-v4`}}));
export function resolveStyle(value){
 const key=(value??'').toLowerCase();
 const found=CATALOG.find(x=>[x.id,x.name,x.composition].some(alias=>alias.toLowerCase()===key));
 if(!found)throw new Error(`Unknown style: ${value}. Use ${CATALOG.map(x=>x.id).join(', ')}`);
 return found;
}
