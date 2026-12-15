(() => {
    'use strict';
    const story = document.querySelector('#home-picker');
    const $ = selector => story.querySelector(selector);
    const all = selector => Array.from(story.querySelectorAll(selector));
    const stage = $('#stage'),
        camera = $('#camera'),
        pose = $('#pose');
    const nav = document.querySelector('.site-header-shell');
    const lid = $('.lid'),
        grab = $('#grab'),
        shadow = $('#shadow'),
        desk = $('#desk');
    const studio = $('#studio'),
        ribbon = $('#ribbon'),
        hint = $('#hint'),
        line = $('.line div');
    const steps = all('.steps button'),
        copies = all('.copy'),
        prev = $('#prev'),
        next = $('#nextScene');
    const titleRows = copies.map(copy => Array.from(copy.querySelectorAll('h1 i, h2 i'), row => ({
        row,
        exponent: row.parentElement.previousElementSibling ? 0.78 : 1.2,
    })));
    const motion = $('.motion'),
        reduced = matchMedia('(prefers-reduced-motion: reduce)');
    const phone = matchMedia('(max-width:760px) and (orientation:portrait)');
    const clamp = v => Math.max(0, Math.min(1, v));
    const ease = v => v * v * (3 - 2 * v);
    const ramp = (v, min, max) => ease(clamp((v - min) / (max - min)));
    const mix = (a, b, t) => a + (b - a) * t;

    function rect(ctx, x, y, w, h, r, fill) {
        ctx.beginPath();
        ctx.roundRect(x, y, w, h, r);
        ctx.fillStyle = fill;
        ctx.fill();
    }

    function keyboard(hue) {
        const ctx = $('#keys').getContext('2d');
        const c = (s, l) => 'hsl(' + hue + ' ' + s + '% ' + l + '%)';
        ctx.setTransform(2, 0, 0, 2, 0, 0);
        ctx.clearRect(0, 0, 680, 457);
        rect(ctx, 30, 0, 620, 9, 3, '#161d27');
        for (let i = 0; i < 2; i++) {
            rect(ctx, i ? 555 : 43, 1, 82, 11, 4, '#424758');
            for (let j = 0; j < 106; j++) rect(ctx, 75 + j * 5, 23, 2.5, 9, 1, '#1d2637');
            for (let x = 0; x < 6; x++)
                for (let y = 0; y < 68; y++) {
                    rect(ctx, (i ? 646 : 13) + x * 4, y * 3.35 + 52, 1.7, 1.7, .8, '#232c3a');
                }
        }
        rect(ctx, 42, 42, 596, 247, 8, '#a9afbf');
        rect(ctx, 42, 40, 596, 247, 8, '#121925');
        rect(ctx, 45, 44, 590, 240, 5, c(68, 29));
        const rows = [
            ['esc', 'F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10', 'F11', 'F12', 'del', '⏻'],
            ['~', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '–', '=', '←'],
            ['tab', 'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '[', ']', '\\'],
            ['caps', 'A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L', ';', '’', 'enter'],
            ['shift', 'Z', 'X', 'C', 'V', 'B', 'N', 'M', ',', '.', '/', '↑', 'shift'],
            ['ctrl', 'fn', '◆', 'alt', ' ', 'alt', 'ctrl', '←', '↓', '→']
        ];
        const weights = {
            tab: 1.5,
            caps: 1.8,
            enter: 2.15,
            shift: 1.94,
            ' ': 5.65,
            ctrl: 1.3,
            alt: 1.18
        };
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        rows.forEach((row, j) => {
            const widths = row.map(label => j === 1 && label === '←' ? 2 : (weights[label] || 1));
            const unit = 584 / widths.reduce((a, b) => a + b);
            const y = j === 0 ? 47 : 79 + (j - 1) * 41,
                h = j === 0 ? 26 : 37;
            let x = 48;
            row.forEach((key, i) => {
                const w = unit * widths[i] - 3;
                rect(ctx, x, y, w, h, 4, '#090e19');
                rect(ctx, x + 1, y + 1, w - 2, h - 3, 4, c(78, 53));
                const grad = ctx.createLinearGradient(x, y, x, y + h);
                grad.addColorStop(0, '#313948');
                grad.addColorStop(1, '#101620');
                rect(ctx, x + 1.5, y + 1, w - 3, h - 4, 3, grad);
                ctx.fillStyle = c(100, 87);
                ctx.font = key.length > 1 ? 'bold 8px Arial' : 'bold 11px Arial';
                ctx.fillText(key, x + w / 2, y + h / 2 - 1);
                x += unit * widths[i];
            });
        });
        rect(ctx, 214, 302, 251, 135, 8, '#b1bbcc');
        rect(ctx, 214, 301, 251, 135, 8, '#374052');
        const pad = ctx.createLinearGradient(214, 302, 465, 438);
        pad.addColorStop(0, '#8592a6');
        pad.addColorStop(1, '#707d90');
        rect(ctx, 215.5, 302.5, 248, 132, 7, pad);
    }

    function wallpaper(hue) {
        const ctx = $('#display').getContext('2d');
        const c = (shift, s, l, a = 1) => 'hsl(' + (hue + shift) + ' ' + s + '% ' + l + '% / ' + a + ')';
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        ctx.globalCompositeOperation = 'source-over';
        const sky = ctx.createLinearGradient(0, 0, 1160, 760);
        sky.addColorStop(0, c(7, 90, 8));
        sky.addColorStop(.45, c(7, 95, 27));
        sky.addColorStop(.92, c(15, 97, 6));
        ctx.fillStyle = sky;
        ctx.fillRect(0, 0, 1320, 800);
        ctx.globalCompositeOperation = 'lighter';
        for (const [x, y, r, h] of [
                [100, 690, 580, -6],
                [1050, 80, 600, -15],
                [830, 530, 430, 37]
            ]) {
            const glow = ctx.createRadialGradient(x, y, 0, x, y, r);
            glow.addColorStop(0, c(h, 100, 41, .72));
            glow.addColorStop(1, c(h, 100, 39, 0));
            ctx.fillStyle = glow;
            ctx.fillRect(0, 0, 1320, 800);
        }
        const grad = ctx.createLinearGradient(0, 720, 1320, 120);
        grad.addColorStop(0, c(-30, 93, 53, .18));
        grad.addColorStop(.36, c(6, 100, 62, .35));
        grad.addColorStop(.65, c(-17, 100, 63, .26));
        grad.addColorStop(1, c(24, 95, 55, .13));
        ctx.strokeStyle = grad;
        ctx.lineWidth = 2.5;
        for (let i = 0; i < 260; i++) {
            const t = i / 259;
            ctx.beginPath();
            ctx.moveTo(-5, 603 + 240 * t);
            ctx.bezierCurveTo(385, -145 + 1008 * t, 746, 1060 - 1060 * t, 1325, -231 + 455 * t);
            ctx.stroke();
        }
        for (let i = 0; i < 90; i++) {
            const t = i / 89;
            ctx.strokeStyle = c(35 - 65 * t, 100, 61, .27);
            ctx.lineWidth = i % 8 === 0 ? 3 : 1.5;
            ctx.beginPath();
            ctx.moveTo(-5, 790 - t * 385);
            ctx.bezierCurveTo(588, 1000 - 330 * t, 439, 748 - 680 * t, 1340, 136 + 500 * t);
            ctx.stroke();
        }
        ctx.globalCompositeOperation = 'source-over';
        const sheen = ctx.createLinearGradient(70, 90, 550, 240);
        sheen.addColorStop(0, '#fff2');
        sheen.addColorStop(.71, '#fff0');
        ctx.fillStyle = sheen;
        ctx.fillRect(0, 0, 1320, 800);
    }
    const dialog = $('#models'),
        uses = all('[data-use]'),
        turns = $('.turns');
    let chosen = story.dataset.initial;

    // Draw the chosen activity on the display, leaving the lid and keyboard free to rotate.
    const screenCanvas = $('#display');
    const intro = document.createElement('canvas');
    intro.width = screenCanvas.width;
    intro.height = screenCanvas.height;
    keyboard(217);
    wallpaper(217);
    intro.getContext('2d').drawImage(screenCanvas, 0, 0);

    function showActivity(mode) {
        const ctx = screenCanvas.getContext('2d');
        ctx.drawImage(intro, 0, 0);
        if (mode === 'intro') return;
        if (mode === 'game') {
            // Neon controller drawn at display resolution, visible even on a phone.
            const bg = ctx.createRadialGradient(660, 400, 25, 660, 400, 755);
            bg.addColorStop(0, '#3444cb');
            bg.addColorStop(.62, '#121451');
            bg.addColorStop(1, '#040721');
            ctx.fillStyle = bg;
            ctx.fillRect(0, 0, 1320, 800);
            ctx.save();
            ctx.translate(660, 400);
            ctx.rotate(-.105);
            for (let i = 1; i < 6; i++) {
                ctx.lineWidth = 3;
                ctx.strokeStyle = 'rgba(125,157,255,' + (.28 - .04 * i) + ')';
                ctx.beginPath();
                ctx.ellipse(0, 0, 420 + i * 73, 230 + i * 49, -.26, 0, Math.PI * 2);
                ctx.stroke();
            }
            const pad = new Path2D(
                'M-243 -228 Q-164 -241 -77 -211 Q0 -195 77 -211 Q164 -241 243 -228 C370 -209 425 -45 465 136 C490 276 368 315 289 236 L172 115 Q155 99 123 99 H-123 Q-155 99 -172 115 L-289 236 C-368 315 -490 276 -465 136 C-425 -45 -370 -209 -243 -228Z'
                );
            const light = ctx.createLinearGradient(-430, -100, 430, 180);
            light.addColorStop(0, '#52fcff');
            light.addColorStop(.47, '#dceaff');
            light.addColorStop(1, '#ef75ff');
            ctx.fillStyle = '#0d123c';
            ctx.fill(pad);
            ctx.lineWidth = 18;
            ctx.strokeStyle = light;
            ctx.shadowColor = '#518aff';
            ctx.shadowBlur = 35;
            ctx.stroke(pad);
            ctx.shadowBlur = 0;
            ctx.fillStyle = light;
            ctx.fill(new Path2D('M-245 -151h55v66h66v55h-66v66h-55v-66h-66v-55h66Z'));
            const dot = (x, y, r, color) => {
                ctx.fillStyle = color;
                ctx.beginPath();
                ctx.arc(x, y, r, 0, Math.PI * 2);
                ctx.fill();
            };
            for (const x of [-82, 82]) {
                dot(x, 22, 49, light);
                dot(x, 22, 36, '#202962');
            }
            dot(213, -135, 29, '#7ce4ff');
            dot(288, -60, 29, '#fe83e8');
            dot(213, 15, 29, '#a897ff');
            dot(138, -60, 29, '#62f5d7');
            rect(ctx, -53, -133, 106, 15, 7, '#8ca7ff');
            ctx.restore();
            return;
        }
        const study = mode === 'study';
        rect(ctx, 92, 79, 1136, 644, 33, study ? '#f6f9ff' : '#0b1632');
        ['#ff8d88', '#ffd578', '#6bdfc6'].forEach((color, i) => rect(ctx, 142 + 34 * i, 118, 18, 18, 9, color));
        ctx.font = 'bold 61px Arial';
        ctx.fillStyle = study ? '#132960' : '#f3f8ff';
        ctx.fillText(study ? 'Мій конспект' : 'Мої проєкти', 147, 243);
        if (study) {
            for (let i = 0; i < 7; i++) rect(ctx, 147, 314 + i * 51, [382, 436, 301, 395, 341, 410, 239][i], 17,
                8, i === 0 ? '#3167ed' : '#aabfdf');
            rect(ctx, 654, 202, 497, 438, 26, '#e1ebff');
            const graph = new Path2D('M710 424H1090M900 241V588');
            ctx.lineWidth = 4;
            ctx.strokeStyle = '#809dcc';
            ctx.stroke(graph);
            ctx.strokeStyle = '#2851e1';
            ctx.lineWidth = 13;
            ctx.stroke(new Path2D('M708 337C771 64 997 790 1092 478'));
            rect(ctx, 888, 413, 25, 25, 13, '#fe6f66');
        } else {
            for (let col = 0; col < 3; col++) {
                const x = 144 + 351 * col;
                rect(ctx, x, 296, 324, 341, 25, '#1c2b4a');
                rect(ctx, x + 27, 333, 144, 18, 9, ['#77b7ff', '#ae91ff', '#6be8bb'][col]);
                for (let k = 0; k < [3, 2, 1][col]; k++) {
                    const y = 381 + 78 * k;
                    rect(ctx, x + 24, y, 276, 62, 12, '#344567');
                    rect(ctx, x + 45, y + 24, 141 + k * 19, 13, 6, '#cddafa');
                    rect(ctx, x + 243, y + 15, 32, 32, 16, ['#ff997a', '#9db6fa', '#7ed9c1'][(k + col) % 3]);
                }
            }
        }
    }
    // Product data and detail links are rendered by Flask. Selection only changes visibility.
    function choose(key) {
        chosen = key;
        uses.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.use === key)));
        for (const part of all('[data-choice]')) part.hidden = part.dataset.choice !== key;
        for (const card of all('[data-card]')) {
            const selected = card.dataset.card === key;
            card.classList.toggle('selected', selected);
            const pick = card.querySelector('[data-pick]');
            pick.disabled = selected;
            pick.textContent = selected ? 'Твій вибір' : 'Обрати модель';
            pick.setAttribute('aria-label', (selected ? 'Твій вибір — ' : 'Обрати ') + card.querySelector('h4')
                .textContent);
        }
        if (current === 1) {
            showActivity(key);
            target = 360 * Math.round(rotation / 360);
            schedule();
        }
    }
    uses.forEach(button => button.onclick = () => choose(button.dataset.use));
    all('[data-compare]').forEach(button => button.onclick = () => {
        dialog.showModal();
        dialog.scrollTop = 0;
    });
    all('[data-pick]').forEach(button => button.onclick = () => {
        dialog.close();
        choose(button.dataset.pick);
        $('[data-choice]:not([hidden]) [data-compare]')?.focus({
            preventScroll: true
        });
    });

    let current = -1,
        still = reduced.matches,
        rotation = 0,
        target = 0,
        press = null,
        frame = 0;
    let travel = 0,
        unit = 1,
        width = 0,
        height = 0,
        y = 0,
        mobile = false,
        start = 0;

    function measure() {
        const navHeight = nav.offsetHeight;
        story.style.setProperty('--nav', navHeight + 'px');
        start = window.scrollY + story.getBoundingClientRect().top - navHeight;
        width = stage.clientWidth;
        height = stage.clientHeight;
        mobile = phone.matches;
        travel = Math.max(1, story.offsetHeight - height);
        unit = mobile ? Math.min(width / 975, height * .35 / 690) : Math.min(width * .495 / 850, height * .60 /
            697);
        y = mobile ? 31 : 51;
        shadow.style.top = (y + unit * 317 / height * 100) + '%';
        grab.style.top = camera.style.top = y + '%';
        schedule();
    }

    function select(i) {
        if (i === current) return;
        const moveFocus = copies.some(copy => copy.contains(document.activeElement));
        stage.dataset.part = String(i);
        current = i;
        if (i < 2) showActivity(i === 0 ? 'intro' : chosen);
        copies.forEach((copy, k) => {
            copy.inert = i !== k;
            copy.classList.toggle('active', k === i);
            if (i === k) steps[k].setAttribute('aria-current', 'step');
            else steps[k].removeAttribute('aria-current');
        });
        prev.disabled = i === 0;
        next.disabled = i === 2;
        if (moveFocus) steps[i].focus({
            preventScroll: true
        });
    }

    function draw() {
        frame = 0;
        const p = still ? Math.max(0, current) : 2 * clamp((window.scrollY - start) / travel);
        if (p > .01) stage.classList.remove('start');
        const a = ramp(p, .06, .94),
            b = ramp(p, 1.09, 1.91);
        const reveal = ramp(p, 1.59, 1.91);
        const active = p < .5 ? 0 : p < 1.65 ? 1 : 2;
        select(active);
        const cx = mobile ? 50 : mix(mix(73.7, 27, a), 50, b);
        camera.style.left = grab.style.left = shadow.style.left = cx + '%';
        grab.style.pointerEvents = active === 2 ? 'none' : 'auto';
        const turning = target - rotation;
        rotation += still || press || Math.abs(turning) < .12 ? turning : turning * .2;
        if (Math.abs(target - rotation) > .01) schedule();
        // The screen comes parallel to the viewer just before the room is revealed.
        const size = unit * (1 - .22 * Math.sin(a * Math.PI) + 3.35 * ramp(p, 1.44, 1.97));
        const spin = mix(-29, 29, a) + rotation - 360 * a;
        const yaw = spin - (spin - 360 * Math.round(spin / 360)) * b;
        const tilt = mix(mix(-8, 7, a), 0, b);
        const rise = mix(mix(-15, -26, a), -10, b);
        const lift = b * unit * (mobile ? 145 : 272);
        pose.style.transform = 'translateY(' + lift + 'px) scale3d(' + size + ',' + size + ',' + size +
            ') rotateZ(' + tilt + 'deg) rotateX(' + rise + 'deg) rotateY(' + yaw + 'deg)';
        lid.style.transform = 'rotateX(' + (12 + Math.sin(a * Math.PI) * 32 - 2 * b) + 'deg)';
        camera.style.visibility = reveal === 1 ? 'hidden' : 'visible';
        desk.style.opacity = reveal;
        studio.style.opacity = ramp(p, .24, .76);
        ribbon.style.opacity = 1 - b;
        ribbon.querySelector('path').style.strokeDashoffset = String(a * .46);
        shadow.style.opacity = (.32 + a * .15) * (1 - b);
        hint.style.opacity = 1 - ramp(p, 0, .23);
        turns.hidden = mobile || active !== 1 || p < .8 || p > 1.22;
        line.style.transform = 'scaleX(' + (.03 + .97 * p / 2) + ')';
        const alpha = [1 - ramp(p, .2, .5), ramp(p, .5, .8) * (1 - ramp(p, 1.26, 1.6)), ramp(p, 1.68, 1.94)];
        copies.forEach((copy, i) => {
            copy.style.opacity = alpha[i];
            copy.style.pointerEvents = alpha[i] > .4 ? 'auto' : 'none';
            copy.inert = i !== current || alpha[i] <= .4;
            copy.style.transform = 'translateY(calc(-50% + ' + (p > i ? -1 : 1) * (1 - alpha[i]) * 26 +
                'px))';
            titleRows[i].forEach(({ row, exponent }) => {
                row.style.transform = `translateY(${100 * Math.pow(1 - alpha[i], exponent)}%)`;
            });
        });
    }

    function schedule() {
        if (!frame) frame = requestAnimationFrame(draw);
    }

    function go(index) {
        index = Math.max(0, Math.min(2, index));
        if (index === 0) {
            target = 0;
            rotation %= 360;
        }
        if (still) {
            select(index);
            schedule();
        } else window.scrollTo({
            top: start + travel * index / 2,
            behavior: 'smooth'
        });
    }

    function setMotion(disabled) {
        const inView = story.getBoundingClientRect().bottom > nav.offsetHeight;
        still = disabled;
        motion.setAttribute('aria-pressed', String(!still));
        story.classList.toggle('still', still);
        measure();
        if (inView) window.scrollTo({
            top: start + (still ? 0 : Math.max(0, current) * travel / 2),
            behavior: 'instant'
        });
        schedule();
    }
    motion.onclick = () => setMotion(!still);
    reduced.addEventListener('change', () => setMotion(reduced.matches));
    all('[data-go]').forEach(b => b.onclick = () => go(Number(b.dataset.go)));
    all('[data-turn]').forEach(b => b.onclick = () => {
        target += Number(b.dataset.turn) * 42;
        schedule();
    });
    prev.onclick = () => go(current - 1);
    next.onclick = () => go(current + 1);
    grab.onpointerdown = e => {
        if (!e.isPrimary || e.button !== 0 || current === 2) return;
        grab.setPointerCapture(e.pointerId);
        press = {
            x: e.clientX,
            angle: rotation,
            id: e.pointerId
        };
    };
    grab.onpointermove = e => {
        if (press?.id !== e.pointerId) return;
        target = press.angle + (e.clientX - press.x) * 280 / grab.offsetWidth;
        schedule();
    };
    grab.onlostpointercapture = () => {
        press = null;
        schedule();
    };
    window.addEventListener('scroll', () => {
        if (!still && (current !== 2 || window.scrollY <= start + travel + height)) schedule();
    }, {
        passive: true
    });
    window.addEventListener('resize', measure);
    story.addEventListener('keydown', e => {
        if (dialog?.open || e.ctrlKey || e.altKey || e.metaKey || e.target.matches(
                'input,textarea,select')) return;
        if (current !== 2 && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) {
            target += e.key === 'ArrowRight' ? 36 : -36;
            schedule();
        }
        if (still && ['ArrowDown', 'ArrowUp'].includes(e.key)) {
            e.preventDefault();
            go(current + (e.key === 'ArrowDown' ? 1 : -1));
        }
    });
    story.classList.toggle('still', still);
    motion.setAttribute('aria-pressed', String(!still));
    choose(chosen);
    story.classList.add('ready');
    measure();
    if ('ResizeObserver' in window) new ResizeObserver(measure).observe(nav);
})();