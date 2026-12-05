# Portable font assets

These four unchanged font binaries come from the official `google/fonts` repository at commit `bbda7253fc363238b05d97515ca71f8ae49c4fa9`. Retain every accompanying `*-OFL.txt` file when distributing the template or skill. Exact source URLs, SHA-256 digests, versions and coverage checks are in `references/font-assets.json` at the skill root.

| CSS alias | File | FontFace weight descriptor | Intended use |
| --- | --- | --- | --- |
| `StyleSans` | `NotoSansSC-Variable.ttf` | `100 900` | Chinese and Latin body, captions, regular and bold headings |
| `StyleHand` | `ZCOOLKuaiLe-Regular.ttf` | `400` | Chinese handwritten/doodle lettering |
| `StyleSerif` | `Lora-Variable.ttf` | `400 700` | Latin editorial serif lettering |
| `StyleMono` | `RobotoMono-Variable.ttf` | `100 700` | Latin HUD, counters, code and game interface lettering |

Register the fonts before mounting compositions, using the installed matching version of `@remotion/fonts`:

```tsx
import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';

await Promise.all([
  loadFont({family: 'StyleSans', url: staticFile('fonts/NotoSansSC-Variable.ttf'), weight: '100 900'}),
  loadFont({family: 'StyleHand', url: staticFile('fonts/ZCOOLKuaiLe-Regular.ttf'), weight: '400'}),
  loadFont({family: 'StyleSerif', url: staticFile('fonts/Lora-Variable.ttf'), weight: '400 700'}),
  loadFont({family: 'StyleMono', url: staticFile('fonts/RobotoMono-Variable.ttf'), weight: '100 700'}),
]);
```

Use `"StyleHand", "StyleSans"`, `"StyleSerif", "StyleSans"` and `"StyleMono", "StyleSans"` as the corresponding CSS stacks. The Latin-only serif and mono fonts intentionally have no Chinese characters; bundled `StyleSans` supplies them. For fixed descriptor registration, regular and bold registrations may reuse the same unchanged variable TTF.

Font binaries total **19,683,164 bytes (18.77 MiB)**. Noto Sans SC contains 27,558 CJK unified ideographs in its Unicode cmap and both Chinese fonts cover all 132 distinct CJK characters found in the original ten sample renderers. The Noto file is the complete official Simplified Chinese font, not a subtitle-only custom subset. New rare names or CJK extension characters still need text preflight.

No Microsoft or other operating-system font is bundled. These aliases are CSS registration names; the embedded font names and binaries have not been modified. After replacing the original system fonts, rerender the portable reference keyframes because glyph metrics and handwritten style differ.
