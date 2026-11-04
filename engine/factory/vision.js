// Текст и лица на кадрах через Apple Vision (встроено в macOS, без установок): osascript -l JavaScript vision.js <папка кадров>
// Выход (stdout): JSON [{frame, text:[{s,x,y,w,h,c}], faces:[{x,y,w,h}]}], координаты 0..1 от левого ВЕРХНЕГО угла.
// Почему JXA, а не Swift: на этом Mac компилятор Swift старше системных библиотек (research/2026-11-04-video-reader.md).
ObjC.import('Vision');
ObjC.import('Foundation');

function box(b) {
  const r = (v) => Math.round(v * 1000) / 1000;
  return { x: r(b.origin.x), y: r(1 - b.origin.y - b.size.height), w: r(b.size.width), h: r(b.size.height) };
}

function run(argv) {
  const dir = argv[0];
  const names = ObjC.deepUnwrap($.NSFileManager.defaultManager.contentsOfDirectoryAtPathError(dir, null))
    .filter((n) => /\.(png|jpg)$/.test(n)).sort();
  const rows = [];
  for (const n of names) {
    const text = $.VNRecognizeTextRequest.alloc.init;
    text.recognitionLanguages = $(['ru-RU', 'en-US']);
    text.recognitionLevel = 0; // точно, не быстро
    const faces = $.VNDetectFaceRectanglesRequest.alloc.init;
    const handler = $.VNImageRequestHandler.alloc.initWithURLOptions($.NSURL.fileURLWithPath(dir + '/' + n), $({}));
    handler.performRequestsError($([text, faces]), null);
    const t = [];
    for (let i = 0; i < text.results.count; i++) {
      const o = text.results.objectAtIndex(i);
      t.push({ s: o.topCandidates(1).objectAtIndex(0).string.js, ...box(o.boundingBox), c: Math.round(o.confidence * 100) / 100 });
    }
    const f = [];
    for (let i = 0; i < faces.results.count; i++) f.push(box(faces.results.objectAtIndex(i).boundingBox));
    rows.push({ frame: n, text: t, faces: f });
  }
  return JSON.stringify(rows);
}
