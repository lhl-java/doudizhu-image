'use strict';

const {screens, views} = globalThis.LAUNCH_ART_CATALOG;
const page = document.getElementById('screen');
const state = document.getElementById('state');
const ratio = document.getElementById('ratio');
const canvas = document.getElementById('art');
const context = canvas.getContext('2d');
const feedback = document.getElementById('feedback');
const base = document.getElementById('base');
const derivation = document.getElementById('derivation');
const prev = document.getElementById('prev');
const next = document.getElementById('next');
const images = new Map();
let paintTicket = 0;

function loadImage(path) {
    if (!images.has(path)) {
        const request = new Promise((resolve, reject) => {
            const image = new Image();
            image.onload = () => resolve(image);
            image.onerror = () => reject(new Error(path));
            image.src = path;
        });
        images.set(path, request);
        request.catch(() => images.delete(path));
        if (images.size > 14) images.delete(images.keys().next().value);
    }
    return images.get(path);
}

function currentPage() {
    return screens.find(row => row.id === page.value) || screens[0];
}

function populateStates(selected = '') {
    state.replaceChildren(new Option('基础画面', ''));
    for (const row of currentPage().states) state.add(new Option(row.name, String(row.index)));
    if (Array.from(state.options).some(option => option.value === selected)) state.value = selected;
}

async function draw() {
    const ticket = ++paintTicket;
    const current = currentPage();
    const view = ratio.value;
    const phase = current.states.find(row => String(row.index) === state.value);
    const [width, height] = views[view];
    const i = screens.indexOf(current);
    prev.disabled = i <= 0;
    next.disabled = i >= screens.length - 1;
    const label = phase ? current.name + ' · ' + phase.name : current.name;
    const backgroundFile = phase?.backdrops?.[view] ?? current.views[view];
    base.href = backgroundFile;
    derivation.href = phase?.backdropRecords?.[view] ?? current.records[view];
    canvas.width = width;
    canvas.height = height;
    canvas.setAttribute('aria-label', label);
    feedback.textContent = '正在读取 ' + label;
    try {
        const layer = phase?.mode === 'layer' ? phase : null;
        const [backdrop, overlay] = await Promise.all([
            loadImage(backgroundFile), layer ? loadImage(layer.atlas.file) : null,
        ]);
        if (ticket !== paintTicket) return;
        context.drawImage(backdrop, 0, 0, width, height);
        if (layer) {
            if (layer.modal) {
                context.fillStyle = 'rgba(20,42,33,.54)';
                context.fillRect(0, 0, width, height);
            }
            const [sx, sy, w, h] = layer.atlas.rect;
            const [dx, dy] = layer.position;
            context.drawImage(overlay, sx, sy, w, h, width / 2 + dx, dy, w, h);
        }
        feedback.textContent = label + ' · ' + width + ' × ' + height;
    } catch (error) {
        if (ticket === paintTicket) feedback.textContent = '画面读取失败。请重试或打开基础成图。';
        console.error(error);
    }
}

function saveRoute() {
    const route = new URLSearchParams({screen: page.value, ratio: ratio.value});
    if (state.value !== '') route.set('state', state.value);
    const hash = '#' + route;
    if (location.hash === hash) draw();
    else location.hash = hash;
}

function restoreRoute() {
    const route = new URLSearchParams(location.hash.slice(1));
    const wanted = screens.find(item => item.id === route.get('screen')) || screens[0];
    page.value = wanted.id;
    ratio.value = Object.hasOwn(views, route.get('ratio')) ? route.get('ratio') : 'standard';
    populateStates(route.get('state') ?? '');
    draw();
}

function movePage(step) {
    const nextPage = screens[screens.indexOf(currentPage()) + step];
    if (nextPage) {
        page.value = nextPage.id;
        populateStates();
        saveRoute();
    }
}

for (const row of screens) page.add(new Option(row.id.slice(0, 2) + ' · ' + row.name, row.id));
page.addEventListener('change', () => { populateStates(); saveRoute(); });
state.addEventListener('change', saveRoute);
ratio.addEventListener('change', saveRoute);
prev.addEventListener('click', () => movePage(-1));
next.addEventListener('click', () => movePage(1));
window.addEventListener('hashchange', restoreRoute);
restoreRoute();
