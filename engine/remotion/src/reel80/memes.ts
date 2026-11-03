// Мемы для ролика «Церковь» (Милена). Файлы: public/memes/<file>, звуки: public/memes/sfx/<id>.mp3.
// Источники: клипы с Tenor (поиск по названию мема), звуки с myinstants.com. Мем каждые 3-5 секунд, а в перечислениях свой мем на каждый пункт (правила пользователя, 22.10.2026).
// Времена в секундах ИСХОДНОГО видео (до вырезания пауз); их пересчитывает ReelMemes.
export type MemeClip = {
  readonly file: string;
  readonly sfx: string; // звук под эмоцию мема
  readonly fromSec: number;
  readonly toSec: number;
  readonly w: number; // размер клипа после кропа водяных знаков (px)
  readonly h: number;
  readonly dur: number; // длина клипа, сек (короткие зацикливаются)
  readonly why: string; // под какую мысль
};

export const CHURCH_MEMES: readonly MemeClip[] = [
  { file: "01_cringe.mp4", sfx: "sfx/01_cringe.mp3", fromSec: 1.9, toSec: 3.9, w: 512, h: 640, dur: 3.67, why: "разочаровались в мотивационных цитатах: невозмутимый взгляд" },
  { file: "25_tiktok.mp4", sfx: "sfx/25_tiktok.mp3", fromSec: 5.75, toSec: 6.55, w: 240, h: 296, dur: 8.0, why: "перечисление: ТикТоках" },
  { file: "26_doge.mp4", sfx: "sfx/26_doge.mp3", fromSec: 6.6, toSec: 7.3, w: 498, h: 382, dur: 1.07, why: "перечисление: мемах (Бадди-доге против Чимса)" },
  { file: "02_frog.mp4", sfx: "sfx/02_frog.mp3", fromSec: 7.35, toSec: 8.3, w: 320, h: 320, dur: 1.92, why: "перечисление: бесконечном скроллинге" },
  { file: "03_monkey.mp4", sfx: "sfx/03_monkey.mp3", fromSec: 9.2, toSec: 10.9, w: 388, h: 480, dur: 3.93, why: "вдруг обратились к древнейшей книге: обезьянка отводит взгляд" },
  { file: "14_nope.mp4", sfx: "sfx/14_nope.mp3", fromSec: 13.0, toSec: 14.8, w: 248, h: 200, dur: 8.7, why: "приходят не потому, что хотят стать религиозными: «нет»" },
  { file: "15_travolta.mp4", sfx: "sfx/15_travolta.mp3", fromSec: 16.5, toSec: 18.4, w: 498, h: 480, dur: 3.7, why: "ищут ответы на древние вопросы: Траволта озирается" },
  { file: "27_whyalive.mp4", sfx: "sfx/27_whyalive.mp3", fromSec: 18.75, toSec: 19.75, w: 320, h: 320, dur: 0.65, why: "перечисление: Зачем я живу?" },
  { file: "28_whatislove.mp4", sfx: "sfx/28_whatislove.mp3", fromSec: 19.8, toSec: 20.85, w: 498, h: 498, dur: 2.0, why: "перечисление: Что такое любовь?" },
  { file: "04_hamster.mp4", sfx: "sfx/04_hamster.mp3", fromSec: 20.9, toSec: 21.8, w: 320, h: 320, dur: 1.4, why: "перечисление: Почему мне больно?" },
  { file: "29_noidea.mp4", sfx: "sfx/29_noidea.mp3", fromSec: 21.85, toSec: 23.4, w: 166, h: 112, dur: 9.45, why: "перечисление: И что вообще делать со своей жизнью?" },
  { file: "05_math.mp4", sfx: "sfx/05_math.mp3", fromSec: 23.5, toSec: 25.5, w: 600, h: 386, dur: 4.1, why: "слишком много информации: мем с формулами" },
  { file: "06_cat_typing.mp4", sfx: "sfx/06_cat_typing.mp3", fromSec: 26.4, toSec: 28.2, w: 168, h: 176, dur: 1.49, why: "за секунду найти ответ на любой вопрос" },
  { file: "16_wonder.mp4", sfx: "sfx/16_wonder.mp3", fromSec: 30.0, toSec: 31.9, w: 320, h: 320, dur: 2.0, why: "слишком мало настоящих ответов, почему-то: I wonder why" },
  { file: "17_book.mp4", sfx: "sfx/17_book.mp3", fromSec: 34.0, toSec: 35.8, w: 320, h: 266, dur: 4.0, why: "древняя книга актуальна как никогда" },
  { file: "07_cry_cat.mp4", sfx: "sfx/07_cry_cat.mp3", fromSec: 38.7, toSec: 40.7, w: 226, h: 150, dur: 4.0, why: "просто устали от пустоты" },
  { file: "37_bible.mp4", sfx: "sfx/37_bible.mp3", fromSec: 41.1, toSec: 43.8, w: 360, h: 468, dur: 4, why: "вопросы, которые не менялись тысячи лет: пёс с крестом и Библией" },
  { file: "30_life.mp4", sfx: "sfx/30_life.mp3", fromSec: 44.4, toSec: 45.6, w: 320, h: 320, dur: 0.6, why: "перечисление: о жизни" },
  { file: "31_love.mp4", sfx: "sfx/31_love.mp3", fromSec: 45.65, toSec: 46.85, w: 498, h: 498, dur: 4.0, why: "перечисление: о любви" },
  { file: "18_think.mp4", sfx: "sfx/18_think.mp3", fromSec: 46.9, toSec: 48.0, w: 320, h: 180, dur: 2.85, why: "перечисление: о смысле" },
  { file: "32_pain.mp4", sfx: "sfx/32_pain.mp3", fromSec: 48.05, toSec: 49.0, w: 288, h: 252, dur: 1.92, why: "перечисление: о боли" },
  { file: "33_god.mp4", sfx: "sfx/33_god.mp3", fromSec: 49.05, toSec: 49.8, w: 640, h: 640, dur: 1.68, why: "перечисление: и о Боге" },
  { file: "19_hmm.mp4", sfx: "sfx/19_hmm.mp3", fromSec: 49.85, toSec: 51.6, w: 320, h: 180, dur: 2.5, why: "о том, кем мы вообще являемся: «хмм»" },
  { file: "20_eye.mp4", sfx: "sfx/20_eye.mp3", fromSec: 53.8, toSec: 55.6, w: 270, h: 480, dur: 1.4, why: "тот, кто знает нас по-настоящему: «слежу за тобой»" },
  { file: "09_noaura.mp4", sfx: "sfx/09_noaura.mp3", fromSec: 58.6, toSec: 60.3, w: 320, h: 320, dur: 8.07, why: "перечисление: не за наши достижения: no aura" },
  { file: "21_hug.mp4", sfx: "sfx/21_hug.mp3", fromSec: 60.4, toSec: 61.7, w: 480, h: 498, dur: 4.0, why: "перечисление: не за нашу идеальность: тёплые объятия" },
  { file: "34_expect.mp4", sfx: "sfx/34_expect.mp3", fromSec: 61.75, toSec: 63.3, w: 320, h: 180, dur: 2.5, why: "перечисление: не за то, какими мы должны стать" },
  { file: "10_jesus.mp4", sfx: "sfx/10_jesus.mp3", fromSec: 63.5, toSec: 65.3, w: 320, h: 246, dur: 4.0, why: "Это Иисус Христос!" },
  { file: "11_stonks.mp4", sfx: "sfx/11_stonks.mp3", fromSec: 65.9, toSec: 67.5, w: 640, h: 480, dur: 1.08, why: "самое быстрорастущее сообщество: stonks" },
  { file: "35_answers.mp4", sfx: "sfx/35_answers.mp3", fromSec: 68.6, toSec: 69.85, w: 320, h: 182, dur: 2.1, why: "перечисление: ищешь ответы: детектив Пикачу" },
  { file: "22_pray.mp4", sfx: "sfx/22_pray.mp3", fromSec: 69.9, toSec: 71.3, w: 320, h: 178, dur: 3.45, why: "перечисление: понять бога: кот «thoughts & prayers»" },
  { file: "36_mirror.mp4", sfx: "sfx/36_mirror.mp3", fromSec: 71.4, toSec: 72.7, w: 320, h: 320, dur: 1.29, why: "перечисление: себя и свою жизнь: зеркало" },
  { file: "12_pedro.mp4", sfx: "sfx/12_pedro.mp3", fromSec: 72.85, toSec: 74.6, w: 382, h: 480, dur: 6.47, why: "приходи к нам в церковь: Педро танцует" },
  { file: "23_read.mp4", sfx: "sfx/23_read.mp3", fromSec: 76.3, toSec: 78.0, w: 320, h: 240, dur: 4.0, why: "узнать больше о Библии: читает книгу" },
  { file: "24_welcome.mp4", sfx: "sfx/24_welcome.mp3", fromSec: 78.8, toSec: 80.45, w: 320, h: 198, dur: 1.3, why: "Мы будем рады видеть тебя: welcome home" },
];

// Ролик заказчика «Крипто тест» (crypto1): мемы по смыслу каждые 3–5 с, на перечисление свой мем на каждый пункт.
// Файлы: public/memes/crypto/<file>, звуки public/memes/crypto/sfx/. Времена в секундах public/crypto1.mp4 (до вырезания пауз).
export const CRYPTO_MEMES: readonly MemeClip[] = [
  { file: "crypto/01_chill.mp4", sfx: "crypto/sfx/01_chill.mp3", fromSec: 0.1, toSec: 1.6, w: 498, h: 398, dur: 3.87, why: "всё шло очень хорошо: chill guy" },
  { file: "crypto/02_cheers.mp4", sfx: "crypto/sfx/02_cheers.mp3", fromSec: 1.7, toSec: 4.95, w: 320, h: 320, dur: 2.13, why: "первые большие деньги, первые покупки: Ди Каприо с бокалом" },
  { file: "crypto/03_quad.mp4", sfx: "crypto/sfx/03_quad.mp3", fromSec: 6.25, toSec: 7.3, w: 320, h: 296, dur: 1.7, why: "перечисление: квадроциклов" },
  { file: "crypto/04_moto.mp4", sfx: "crypto/sfx/04_moto.mp3", fromSec: 7.35, toSec: 8.7, w: 320, h: 180, dur: 1.9, why: "перечисление: мотоциклов" },
  { file: "crypto/05_travel.mp4", sfx: "crypto/sfx/05_travel.mp3", fromSec: 8.76, toSec: 10.1, w: 498, h: 274, dur: 0.9, why: "перечисление: путешествий" },
  { file: "crypto/06_rollsafe.mp4", sfx: "crypto/sfx/06_rollsafe.mp3", fromSec: 11.6, toSec: 14.8, w: 320, h: 208, dur: 2.4, why: "зародилась мысль, как зарабатывать ещё больше: roll safe" },
  { file: "crypto/07_galaxy.mp4", sfx: "crypto/sfx/07_galaxy.mp3", fromSec: 16.6, toSec: 20.9, w: 320, h: 180, dur: 12.1, why: "не нашлось идеи лучше: galaxy brain (ирония)" },
  { file: "crypto/08_stonks.mp4", sfx: "crypto/sfx/08_stonks.mp3", fromSec: 21.7, toSec: 26.9, w: 640, h: 480, dur: 1.08, why: "больше денег, больше процент доходности: stonks" },
  { file: "crypto/09_success.mp4", sfx: "crypto/sfx/09_success.mp3", fromSec: 27.9, toSec: 29.9, w: 498, h: 498, dur: 2.0, why: "чистой прибыли: success kid" },
  { file: "crypto/10_harold.mp4", sfx: "crypto/sfx/10_harold.mp3", fromSec: 30.37, toSec: 33.2, w: 300, h: 374, dur: 4.0, why: "как мне казалось, всё просто: Гарольд, скрывающий боль" },
  { file: "crypto/11_tbc.mp4", sfx: "crypto/sfx/11_tbc.mp3", fromSec: 33.45, toSec: 35.25, w: 320, h: 178, dur: 9.0, why: "чем эта история продолжилась: To Be Continued" },
];
