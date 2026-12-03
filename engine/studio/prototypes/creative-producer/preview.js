const topic = document.querySelector("#topic");
const voice = document.querySelector("#voice");
const status = document.querySelector("#status");
const plan = document.querySelector("#plan");
const examples = document.querySelector("#examples");

function element(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}

function addSpeech(parent, text, source, usedSources) {
  usedSources.add(source);
  const speech = element("div", "", "speech");
  speech.append(element("p", text), element("small", sources[source][0]));
  parent.append(speech);
}

function showSample(index) {
  const sample = samples[index];
  topic.value = sample.topic;
  voice.value = "";
  status.textContent = "";
  for (const button of examples.querySelectorAll("button")) {
    button.setAttribute("aria-pressed", String(Number(button.dataset.index) === index));
  }

  const usedSources = new Set();
  const heading = element("div", "", "line");
  heading.append(element("h2", "План ролика"), element("span", sample.duration, "small muted"));
  const hooks = element("div", "", "hooks");
  for (const [type, text, source, cue] of sample.hooks) {
    const card = element("article", "");
    card.append(element("h3", type));
    addSpeech(card, text, source, usedSources);
    card.append(element("p", cue, "cue"));
    hooks.append(card);
  }

  const beats = element("div", "", "beats");
  for (const [time, title, cue, lines] of sample.beats) {
    const card = element("article", "");
    card.append(element("time", time), element("h3", title), element("p", cue, "cue"));
    for (const [text, source] of lines) addSpeech(card, text, source, usedSources);
    beats.append(card);
  }

  const details = element("details", "");
  details.append(element("summary", "Где найти исходные фразы"));
  const list = element("ul", "");
  for (const key of usedSources) list.append(element("li", sources[key].join(" · ")));
  details.append(list);
  plan.replaceChildren(heading, element("h2", "Хук · выбери один"), hooks, beats, details);
}

samples.forEach((sample, index) => {
  const button = element("button", sample.topic);
  button.type = "button";
  button.dataset.index = index;
  button.addEventListener("click", () => showSample(index));
  examples.append(button);
});

function clearPlan() {
  plan.replaceChildren();
  for (const button of examples.querySelectorAll("button")) {
    button.setAttribute("aria-pressed", "false");
  }
}

topic.addEventListener("input", () => {
  status.textContent = "";
  clearPlan();
});
voice.addEventListener("change", () => {
  if (!voice.files.length) return;
  topic.value = "";
  clearPlan();
  status.textContent = "Голосовая выбрана. Расшифровка появится после подключения. Для просмотра выбери пробу или введи тему текстом.";
});
document.querySelector("#theme").addEventListener("submit", (event) => {
  event.preventDefault();
  const input = topic.value.trim().toLocaleLowerCase("ru");
  const index = samples.findIndex((sample) => sample.topic.toLocaleLowerCase("ru") === input);
  if (index >= 0) {
    showSample(index);
  } else {
    clearPlan();
    status.textContent = "В макете доступны три готовые пробы. Для новых тем нужно подключить генерацию.";
  }
});
showSample(0);
