const channel = 'https://t.me/bakaneva_dar?utm_source=vk';
const offers = [
  { name: 'Клуб<br>«ИИ-контент»', tags: ['Старт [уточнить]', '1 990 ₽/мес'], action: 'Узнать о клубе' },
  { name: 'Контент для<br>экспертов', tags: ['Старт [уточнить]', 'Распаковка тем', 'Сценарии и монтаж', 'Цена [уточнить]'], action: 'Обсудить контент' },
  { name: 'Нейро-контент<br>под ключ', tags: ['Старт [уточнить]', 'ИИ-визуалы', 'UGC-реклама', 'Цена [уточнить]'], action: 'Обсудить проект' },
];
const live = [
  { name: 'Даша собирает<br>ИИ-студию', tags: ['Монтаж', 'Карусели', 'Субтитры'] },
  { name: 'Клуб<br>«ИИ-контент»', tags: ['Старт [уточнить]', '1 990 ₽/мес'] },
  { name: 'Контент для<br>экспертов', tags: ['Распаковка тем', 'Сценарии', 'Монтаж'] },
  { name: 'Нейро-контент<br>для брендов', tags: ['ИИ-визуалы', 'UGC-реклама'] },
];
const menu = [
  { id: 'menu-start', name: 'С чего<br>начать' },
  { id: 'menu-club', name: 'Клуб<br>«ИИ-контент»' },
  { id: 'menu-experts', name: 'Контент для<br>экспертов' },
  { id: 'menu-brands', name: 'Нейро-контент<br>для брендов' },
  { id: 'menu-telegram', name: 'Telegram', url: channel },
];
const photo = (id) => `<img class="portrait" src="photos/${id}.jpg" alt="Даша Баканева">`;
const sun = '<span class="sun" aria-hidden="true"></span>';
const chips = (values) => `<ul class="chips">${values.map(value => `<li>${value}</li>`).join('')}</ul>`;
const button = (label) => `<span class="plate">${label} <span aria-hidden="true">↗</span></span>`;
const serial = (index) => String(index + 1).padStart(2, '0');

const assets = {
  desktop: [1920, 768, `
    <div class="facts">
      ${chips(['Старт [уточнить]', 'Число уроков [уточнить]', 'С нуля, без кода [уточнить]'])}
      ${button('С чего начать')}
    </div>
    <h2 class="masthead"><small>Даша собирает</small>ИИ-студию</h2>
    ${sun}${photo('desktop')}
    <aside class="device" aria-label="Предпросмотр навигации">
      <span>Даша Баканева</span>
      <strong>Начни<br>отсюда</strong>
      <ul><li>Клуб «ИИ-контент»</li><li>Контент для экспертов</li><li>Нейро-контент для брендов</li></ul>
      ${button('С чего начать')}
    </aside>`],
  avatar: [800, 800, photo('avatar')],
  pin: [1080, 1350, `
    ${sun}${photo('pin')}
    <div class="pin-copy"><h2>Начни<br>отсюда</h2>
    ${chips(['Клуб «ИИ-контент»', 'Контент для экспертов', 'Нейро-контент для брендов', 'Telegram'])}</div>`],
};
for (const [index, slide] of live.entries()) {
  const id = `live-${serial(index)}`;
  assets[id] = [1080, 1920, `
    <h2>${slide.name}</h2>${sun}${photo(id)}${chips(slide.tags)}`];
}
for (const tile of menu) {
  const graphic = tile.id === 'menu-start' ? photo(tile.id) : sun;
  const contents = `<h2>${tile.name}</h2>${graphic}`;
  assets[tile.id] = [376, 256, tile.url
    ? `<a class="tile-link" href="${tile.url}">${contents}</a>`
    : contents];
}
for (const [index, offer] of offers.entries()) {
  const id = `offer-${serial(index)}`;
  assets[id] = [1000, 1200, `
    <p class="step">Ступень ${serial(index)}</p>
    <h2>${offer.name}</h2>${sun}${photo(id)}
    <div class="offer-copy">${chips(offer.tags)}${button(offer.action)}</div>`];
}

const main = document.querySelector('#layouts');
const format = new URLSearchParams(location.search).get('format');
const frame = (id) => {
  const [width, height, contents] = assets[id];
  const kind = id.replace(/-\d+$/, '');
  return `<article class="art ${kind.startsWith('menu-') ? 'menu' : kind} ${id}" data-format="${id}"
    style="width:${width}px;height:${height}px">${contents}</article>`;
};
const inset = (id) => `<div class="inset" data-fit="${id}">${frame(id)}</div>`;

if (format && Object.hasOwn(assets, format)) {
  document.body.classList.add('export');
  main.innerHTML = frame(format);
} else {
  main.innerHTML = `
    <div class="board-fit">
      <div class="board">
        <header><h1>Даша собирает<br>ИИ-студию в ВК</h1>
          <p>Обложка 1920×768 · живая обложка 4 × 1080×1920<br>
          Аватар 800×800 · меню 5 × 376×256<br>
          Услуги 3 × 1000×1200 · закреп 1080×1350</p>
        </header>
        <div class="board-columns">
          <div class="wide">
            <section class="community" aria-label="Обложка сообщества">
              ${inset('desktop')}
              <div class="community-name">${inset('avatar')}<strong>Даша собирает ИИ-студию</strong></div>
            </section>
            <section><h2>Меню</h2><div class="row menu-row">${menu.map(tile => inset(tile.id)).join('')}</div></section>
            <section><h2>Услуги</h2><div class="row offer-row">${offers.map((_, i) => inset(`offer-${serial(i)}`)).join('')}</div></section>
          </div>
          <div class="narrow">
            <section><h2>Живая обложка · 4 слайда</h2>
              <div class="phone-frame">${inset('live-01')}</div>
              <div class="row live-row">${live.slice(1).map((_, i) => inset(`live-${serial(i + 1)}`)).join('')}</div>
            </section>
            <section><h2>Закреп</h2><div class="pin-preview">${inset('pin')}</div></section>
          </div>
        </div>
      </div>
    </div>`;
  const board = main.querySelector('.board');
  const fit = main.querySelector('.board-fit');
  for (const node of board.querySelectorAll('[data-fit]')) {
    const [width, height] = assets[node.dataset.fit];
    node.style.height = `${node.clientWidth * height / width}px`;
    node.firstElementChild.style.transform = `scale(${node.clientWidth / width})`;
  }
  const scaleBoard = () => {
    const scale = Math.min(1, fit.clientWidth / board.offsetWidth);
    board.style.transform = `scale(${scale})`;
    fit.style.height = `${board.offsetHeight * scale}px`;
  };
  new ResizeObserver(scaleBoard).observe(fit);
  scaleBoard();
}
