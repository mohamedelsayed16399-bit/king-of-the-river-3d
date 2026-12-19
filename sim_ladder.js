/* سلّم المحاكاة: يشغّل نفس الفيزياء ببذرة ثابتة ويرجّع بصمة للحالة.
   الاستخدام داخل الصفحة: window.__ladder(seed, steps)
   البصمة لازم تفضل ثابتة عبر أي تغيير شكلي/UI بس. لو اتغيرت يبقى الفيزياء اتلمست. */
/* r133: البوابة كانت بتقيس أثر أول بناء للعالم، مش الفيزياء.
   الدليل: ٣ نداءات متتالية في نفس الصفحة بتدي ٣ بصمات مختلفة (1136252444 / 2498803255 / 948828754)،
   وإضافة Object3D فاضي لمجموعة المدينة بتحرك النداء الأول بس — النداء التاني والتالت بيتطابقوا.
   الحل: نداء تسخين بيترمي، والقياس على النداء التاني. */
window.__ladderPass = function (seed, N) {
  var A = window.__api, G = A.G, PL = A.PL;
  var rnd0 = Math.random, st = (seed >>> 0) || 1;
  Math.random = function () { st = (Math.imul(st, 1664525) + 1013904223) >>> 0; return st / 4294967296; };
  try {
    G.score = 0; G.wpn = 1; G.hp = G.maxHp; G.bombs = 2;
    A.startLevel(0); G.bot = true;
    /* البصمة للفيزياء بس: بنشيل اللي بناء العالم حطّه (مراكب، أعداء، ركاب، عوائق)
       عشان أي تغيير في الديكور ميغيّرش النتيجة. لو الفيزياء نفسها اتلمست، البصمة تتغير. */
    A.EN.length = 0; A.boats.length = 0; A.RESCUE.length = 0; G.hazZ = [];
    if (A.wakes) A.wakes.length = 0; G.boss = null; G.boatCd = 0;
    G.time = 0; G.runT = 0;                     /* زمن الصفحة الحقيقي ميدخلش في البصمة */
    st = (seed >>> 0) || 1;
    var tr = [], i = 0;
    while ((G.phase === 'play' || G.phase === 'dying') && i < N) {
      A.botThink(); A.step(1 / 60); i++;
      if (i % 20 === 0) tr.push(PL.x.toFixed(3) + ',' + PL.y.toFixed(3) + ',' + PL.z.toFixed(3) + ',' +
        G.hp.toFixed(2) + ',' + G.score + ',' + A.EN.length);
    }
    var str = tr.join('|') + '#' + i + '#' + G.phase, h = 2166136261;
    for (var k = 0; k < str.length; k++) { h ^= str.charCodeAt(k); h = Math.imul(h, 16777619) >>> 0; }
    return { hash: h >>> 0, steps: i, phase: G.phase, hp: +G.hp.toFixed(2), score: G.score, samples: tr.length };
  } finally { Math.random = rnd0; }

};
window.__ladder = function (seed, N) { window.__ladderPass(seed, N); return window.__ladderPass(seed, N); };
