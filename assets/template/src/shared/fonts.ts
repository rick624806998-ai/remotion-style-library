import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';

// Explicit package-local fonts. Never rely on the target computer's system fonts.
await Promise.all([
 loadFont({family:'StyleSans',url:staticFile('fonts/NotoSansSC-Variable.ttf'),weight:'100 900'}),
 loadFont({family:'StyleHand',url:staticFile('fonts/ZCOOLKuaiLe-Regular.ttf'),weight:'400'}),
 loadFont({family:'StyleSerif',url:staticFile('fonts/Lora-Variable.ttf'),weight:'400 700'}),
 loadFont({family:'StyleMono',url:staticFile('fonts/RobotoMono-Variable.ttf'),weight:'100 700'}),
]);
