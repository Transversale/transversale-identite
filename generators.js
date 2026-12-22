/* Générateurs interactifs — Kit de marque « Le Trait » (Transversale ASBL)
 * 1. Carte de visite Recto / Verso (85 × 55 mm, export PNG 300 DPI : 1004 × 650 px)
 * 2. Visuel / bannière événement réseaux sociaux (1920×1005, 1080×1080, 1080×1920)
 *
 * Fontes garanties : Shrikhand (titres) + Alegreya Sans (corps).
 * Palette officielle : #4A1230 (prune), #FFFFFF (blanc), #E8361F (vermillon),
 * #FF9A1F (orange), #0B8F96 (sarcelle).
 */
(function () {
  'use strict';

  var COLORS = {
    prune: '#4A1230',
    vermillon: '#E8361F',
    orange: '#FF9A1F',
    sarcelle: '#0B8F96',
    blanc: '#FFFFFF',
  };

  var ASSETS = {
    lockupWhite: 'logos/le-trait/lockup-white.svg',
    lockupColor: 'logos/le-trait/lockup-color.svg',
    markWhite: 'logos/le-trait/mark-white.svg',
    markColor: 'logos/le-trait/mark-color.svg',
    barreOrange: 'logos/le-trait/barre-orange.svg',
    barreVermillon: 'logos/le-trait/barre-vermillon.svg',
    barreBlanche: 'logos/le-trait/barre-blanche.svg',
  };

  var imgCache = {};

  function loadImage(src) {
    if (imgCache[src]) return imgCache[src];
    var p = new Promise(function (resolve, reject) {
      var img = new Image();
      img.onload = function () { resolve(img); };
      img.onerror = function (err) { reject(err); };
      img.src = src;
    });
    imgCache[src] = p;
    return p;
  }

  async function ensureFonts() {
    if (!document.fonts) return;
    try {
      await Promise.all([
        document.fonts.load('400 64px "Shrikhand"'),
        document.fonts.load('400 32px "Alegreya Sans"'),
        document.fonts.load('700 32px "Alegreya Sans"'),
        document.fonts.load('800 32px "Alegreya Sans"'),
        document.fonts.ready,
      ]);
    } catch (e) {
      // Continuer avec les fontes chargées
    }
  }

  // Table de correspondance duotone Prune (#4A1230) -> Vermillon (#E8361F) -> Ivoire chaud (#FFE6D5)
  // Identique au filtre SVG #duo-kit (0.290/0.910/1.000, 0.071/0.212/0.902, 0.188/0.122/0.835)
  var DUOTONE_LUT = (function buildLut() {
    var rLut = new Uint8Array(256);
    var gLut = new Uint8Array(256);
    var bLut = new Uint8Array(256);
    var rStops = [74, 232, 255];
    var gStops = [18, 54, 230];
    var bStops = [48, 31, 213];
    for (var i = 0; i < 256; i++) {
      var t = i / 255;
      if (t <= 0.5) {
        var k = t * 2;
        rLut[i] = Math.round(rStops[0] + (rStops[1] - rStops[0]) * k);
        gLut[i] = Math.round(gStops[0] + (gStops[1] - gStops[0]) * k);
        bLut[i] = Math.round(bStops[0] + (bStops[1] - bStops[0]) * k);
      } else {
        var k2 = (t - 0.5) * 2;
        rLut[i] = Math.round(rStops[1] + (rStops[2] - rStops[1]) * k2);
        gLut[i] = Math.round(gStops[1] + (gStops[2] - gStops[1]) * k2);
        bLut[i] = Math.round(bStops[1] + (bStops[2] - bStops[1]) * k2);
      }
    }
    return { r: rLut, g: gLut, b: bLut };
  })();

  var offscreenCanvas = null;

  function drawPhotoCover(ctx, img, x, y, w, h, duotone) {
    if (!img || !img.naturalWidth || !img.naturalHeight) return;
    var iw = img.naturalWidth;
    var ih = img.naturalHeight;
    var targetRatio = w / h;
    var imgRatio = iw / ih;
    var sx, sy, sw, sh;
    if (imgRatio > targetRatio) {
      sh = ih;
      sw = ih * targetRatio;
      sx = (iw - sw) / 2;
      sy = 0;
    } else {
      sw = iw;
      sh = iw / targetRatio;
      sx = 0;
      sy = (ih - sh) * 0.36; // Léger cadrage haut pour préserver les visages
    }

    if (!duotone) {
      ctx.save();
      ctx.beginPath();
      ctx.rect(x, y, w, h);
      ctx.clip();
      ctx.drawImage(img, sx, sy, sw, sh, x, y, w, h);
      ctx.restore();
      return;
    }

    if (!offscreenCanvas) offscreenCanvas = document.createElement('canvas');
    var ow = Math.max(1, Math.round(w));
    var oh = Math.max(1, Math.round(h));
    offscreenCanvas.width = ow;
    offscreenCanvas.height = oh;
    var octx = offscreenCanvas.getContext('2d', { willReadFrequently: true });
    octx.drawImage(img, sx, sy, sw, sh, 0, 0, ow, oh);
    var imgData = octx.getImageData(0, 0, ow, oh);
    var d = imgData.data;
    var rL = DUOTONE_LUT.r;
    var gL = DUOTONE_LUT.g;
    var bL = DUOTONE_LUT.b;
    for (var i = 0; i < d.length; i += 4) {
      var lum = Math.min(255, (d[i] * 84 + d[i + 1] * 150 + d[i + 2] * 28) >> 8);
      d[i] = rL[lum];
      d[i + 1] = gL[lum];
      d[i + 2] = bL[lum];
    }
    octx.putImageData(imgData, 0, 0);
    ctx.drawImage(offscreenCanvas, x, y, w, h);
  }

  function drawSvgFit(ctx, img, x, y, maxW, maxH, alignX, alignY) {
    if (!img || !img.naturalWidth || !img.naturalHeight) return { w: 0, h: 0 };
    var ratio = img.naturalWidth / img.naturalHeight;
    var w = maxW;
    var h = w / ratio;
    if (h > maxH) {
      h = maxH;
      w = h * ratio;
    }
    var dx = x + (maxW - w) * (alignX == null ? 0.5 : alignX);
    var dy = y + (maxH - h) * (alignY == null ? 0.5 : alignY);
    ctx.drawImage(img, dx, dy, w, h);
    return { w: w, h: h, x: dx, y: dy };
  }

  function drawBarre(ctx, img, cx, cy, width, angleDeg) {
    if (!img || !img.naturalWidth) return;
    var h = width * (img.naturalHeight / img.naturalWidth);
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate((angleDeg * Math.PI) / 180);
    ctx.drawImage(img, -width / 2, -h / 2, width, h);
    ctx.restore();
  }

  function wrapLines(ctx, text, maxWidth, maxLines) {
    var clean = String(text || '').trim();
    if (!clean) return [];
    var paragraphs = clean.split(/\r?\n/);
    var out = [];
    for (var p = 0; p < paragraphs.length; p++) {
      var words = paragraphs[p].trim().split(/\s+/).filter(Boolean);
      if (!words.length) continue;
      var line = words[0];
      for (var i = 1; i < words.length; i++) {
        var test = line + ' ' + words[i];
        if (ctx.measureText(test).width <= maxWidth) {
          line = test;
        } else {
          out.push(line);
          line = words[i];
        }
      }
      out.push(line);
    }
    if (maxLines && out.length > maxLines) {
      var clipped = out.slice(0, maxLines);
      var last = clipped[maxLines - 1];
      while (last.length > 3 && ctx.measureText(last + '…').width > maxWidth) {
        last = last.slice(0, -1).trim();
      }
      clipped[maxLines - 1] = last + '…';
      return clipped;
    }
    return out;
  }

  function fitHeading(ctx, text, fontFamily, weight, maxSize, minSize, maxWidth, maxLines) {
    var clean = String(text || '').trim();
    if (!clean) return { size: maxSize, lines: [] };
    for (var size = maxSize; size >= minSize; size -= 2) {
      ctx.font = weight + ' ' + size + 'px ' + fontFamily;
      var lines = wrapLines(ctx, clean, maxWidth, 0);
      var tooWide = lines.some(function (l) { return ctx.measureText(l).width > maxWidth * 1.02; });
      if (lines.length <= maxLines && !tooWide) {
        return { size: size, lines: lines };
      }
    }
    ctx.font = weight + ' ' + minSize + 'px ' + fontFamily;
    return { size: minSize, lines: wrapLines(ctx, clean, maxWidth, maxLines) };
  }

  function slugify(str, fallback) {
    var s = String(str || '')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-+|-+$/g, '')
      .slice(0, 42);
    return s || fallback;
  }

  function downloadCanvasPng(canvas, filename) {
    return new Promise(function (resolve) {
      if (canvas.toBlob) {
        canvas.toBlob(function (blob) {
          if (!blob) {
            resolve(false);
            return;
          }
          var url = URL.createObjectURL(blob);
          var a = document.createElement('a');
          a.href = url;
          a.download = filename;
          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);
          setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
          resolve(true);
        }, 'image/png');
      } else {
        var a = document.createElement('a');
        a.href = canvas.toDataURL('image/png');
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        resolve(true);
      }
    });
  }

  // =========================================================================
  // 1. GÉNÉRATEUR DE CARTE DE VISITE (85 × 55 mm @ 300 DPI = 1004 × 650 px)
  // =========================================================================
  function initCardGenerator() {
    var root = document.getElementById('card-generator');
    if (!root) return;

    var rectoCanvas = document.getElementById('card-recto-canvas');
    var versoCanvas = document.getElementById('card-verso-canvas');
    var statusEl = document.getElementById('card-status');

    var fields = {
      name: document.getElementById('bc-name'),
      role: document.getElementById('bc-role'),
      tagline: document.getElementById('bc-tagline'),
      email: document.getElementById('bc-email'),
      phone: document.getElementById('bc-phone'),
      website: document.getElementById('bc-website'),
      address: document.getElementById('bc-address'),
      bce: document.getElementById('bc-bce'),
      theme: document.getElementById('bc-theme'),
    };

    var defaults = {};
    Object.keys(fields).forEach(function (k) {
      if (fields[k]) defaults[k] = fields[k].value;
    });

    function getState() {
      return {
        name: fields.name.value.trim() || 'Prénom Nom',
        role: fields.role.value.trim(),
        tagline: fields.tagline.value.trim(),
        email: fields.email.value.trim(),
        phone: fields.phone.value.trim(),
        website: fields.website.value.trim(),
        address: fields.address.value.trim(),
        bce: fields.bce.value.trim(),
        theme: fields.theme.value || 'prune-blanc',
      };
    }

    async function loadCardAssets() {
      var loaded = await Promise.all([
        loadImage(ASSETS.lockupWhite),
        loadImage(ASSETS.lockupColor),
        loadImage(ASSETS.markWhite),
        loadImage(ASSETS.markColor),
        loadImage(ASSETS.barreOrange),
        loadImage(ASSETS.barreVermillon),
      ]);
      return {
        lockupWhite: loaded[0],
        lockupColor: loaded[1],
        markWhite: loaded[2],
        markColor: loaded[3],
        barreOrange: loaded[4],
        barreVermillon: loaded[5],
      };
    }

    async function renderCards() {
      await ensureFonts();
      var imgs = await loadCardAssets();
      var st = getState();
      drawRecto(rectoCanvas, st, imgs);
      drawVerso(versoCanvas, st, imgs);
    }

    function drawRecto(canvas, st, imgs) {
      var W = 1004;
      var H = 650;
      canvas.width = W;
      canvas.height = H;
      var ctx = canvas.getContext('2d');
      ctx.textBaseline = 'alphabetic';

      var isWhiteRecto = st.theme === 'blanc-prune';
      var isSarcelle = st.theme === 'prune-sarcelle';

      // Fond
      ctx.fillStyle = isWhiteRecto ? COLORS.blanc : COLORS.prune;
      ctx.fillRect(0, 0, W, H);

      // Liseré sarcelle optionnel (variante Prune & Sarcelle)
      if (isSarcelle) {
        ctx.fillStyle = COLORS.sarcelle;
        ctx.fillRect(0, H - 18, W, 18);
      }

      // Lockup officiel centré (zone de protection respectée)
      var lockup = isWhiteRecto ? imgs.lockupColor : imgs.lockupWhite;
      drawSvgFit(ctx, lockup, 162, 130, 680, 210, 0.5, 0.5);

      // Barre transversale en biais (−4°)
      var barre = isWhiteRecto ? imgs.barreVermillon : imgs.barreOrange;
      drawBarre(ctx, barre, W * 0.5, 434, W * 1.24, -4);

      // Accroche institutionnelle en pied de recto
      ctx.fillStyle = isWhiteRecto ? COLORS.prune : COLORS.blanc;
      ctx.globalAlpha = isWhiteRecto ? 0.9 : 0.92;
      ctx.font = '700 24px "Alegreya Sans", sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('Créer  ·  Transmettre  ·  Accompagner', W / 2, 548);
      ctx.globalAlpha = 1;
      ctx.textAlign = 'left';
    }

    function drawVerso(canvas, st, imgs) {
      var W = 1004;
      var H = 650;
      canvas.width = W;
      canvas.height = H;
      var ctx = canvas.getContext('2d');
      ctx.textBaseline = 'alphabetic';

      var isDarkVerso = st.theme === 'blanc-prune';
      var isSarcelle = st.theme === 'prune-sarcelle';

      // Fond
      ctx.fillStyle = isDarkVerso ? COLORS.prune : COLORS.blanc;
      ctx.fillRect(0, 0, W, H);

      // Barre transversale en tête (−3,5°, bord supérieur)
      var topBarre = isDarkVerso ? imgs.barreOrange : imgs.barreVermillon;
      drawBarre(ctx, topBarre, W * 0.5, 22, W * 1.24, -3.5);

      // Mark officiel en haut à droite (zone de protection respectée)
      var mark = isDarkVerso ? imgs.markWhite : imgs.markColor;
      drawSvgFit(ctx, mark, W - 156, 78, 84, 84, 0.5, 0.5);

      var padX = 76;
      var contentX = padX;
      var maxTextW = W - padX - 180;

      // Filet vertical sarcelle sur la variante Prune & Sarcelle
      if (isSarcelle) {
        ctx.fillStyle = COLORS.sarcelle;
        ctx.fillRect(padX, 118, 8, 178);
        contentX = padX + 26;
        maxTextW = W - contentX - 180;
      }

      // Nom & Prénom en Shrikhand (auto-ajusté si long)
      var nameFit = fitHeading(ctx, st.name, '"Shrikhand", serif', '400', 54, 34, maxTextW, 2);
      ctx.fillStyle = isDarkVerso ? COLORS.orange : COLORS.prune;
      ctx.font = '400 ' + nameFit.size + 'px "Shrikhand", serif';
      var y = 160;
      var lineH = Math.round(nameFit.size * 1.12);
      nameFit.lines.forEach(function (line, idx) {
        ctx.fillText(line, contentX, y + idx * lineH);
      });
      y += (nameFit.lines.length - 1) * lineH;

      // Fonction / rôle
      if (st.role) {
        y += 38;
        ctx.fillStyle = isDarkVerso ? COLORS.blanc : (isSarcelle ? COLORS.sarcelle : COLORS.vermillon);
        ctx.font = '800 26px "Alegreya Sans", sans-serif';
        var roleLines = wrapLines(ctx, st.role, maxTextW, 2);
        roleLines.forEach(function (l, idx) {
          ctx.fillText(l, contentX, y + idx * 32);
        });
        y += (roleLines.length - 1) * 32;
      }

      // Texte libre / accroche ou projet
      if (st.tagline) {
        y += 34;
        ctx.fillStyle = isDarkVerso ? '#F2DCE7' : '#3A1E2D';
        ctx.font = '400 22px "Alegreya Sans", sans-serif';
        var tagLines = wrapLines(ctx, st.tagline, W - contentX - padX, 2);
        tagLines.forEach(function (l, idx) {
          ctx.fillText(l, contentX, y + idx * 28);
        });
        y += (tagLines.length - 1) * 28;
      }

      // Séparateur horizontal discret
      var sepY = Math.max(y + 34, 346);
      ctx.fillStyle = isDarkVerso ? 'rgba(255,255,255,0.22)' : 'rgba(74,18,48,0.16)';
      ctx.fillRect(padX, sepY, W - padX * 2, 2);

      // Coordonnées (e-mail, téléphone optionnel, site web)
      var contactLines = [];
      if (st.email) contactLines.push({ text: st.email, bold: true, accent: false });
      if (st.phone) contactLines.push({ text: st.phone, bold: false, accent: false });
      if (st.website) contactLines.push({ text: st.website, bold: true, accent: true });

      var cy = sepY + 46;
      contactLines.forEach(function (item) {
        ctx.font = (item.bold ? '700' : '400') + ' 24px "Alegreya Sans", sans-serif';
        if (item.accent) {
          ctx.fillStyle = isDarkVerso ? COLORS.orange : COLORS.sarcelle;
        } else {
          ctx.fillStyle = isDarkVerso ? COLORS.blanc : COLORS.prune;
        }
        ctx.fillText(item.text, padX, cy);
        cy += 34;
      });

      // Mentions légales & adresse réelle en pied de verso
      var legalParts = ['TRANSVERSALE ASBL'];
      if (st.address) legalParts.push(st.address);
      if (st.bce) legalParts.push(st.bce);
      var legalStr = legalParts.join('  ·  ');

      ctx.font = '400 18px "Alegreya Sans", sans-serif';
      ctx.fillStyle = isDarkVerso ? '#DFC2D1' : '#63384F';
      var legalLines = wrapLines(ctx, legalStr, W - padX * 2, 2);
      var footStartY = legalLines.length === 1 ? H - 46 : H - 68;
      legalLines.forEach(function (line, idx) {
        ctx.fillText(line, padX, footStartY + idx * 24);
      });
    }

    Object.keys(fields).forEach(function (k) {
      if (!fields[k]) return;
      fields[k].addEventListener('input', function () { renderCards(); });
      fields[k].addEventListener('change', function () { renderCards(); });
    });

    function setStatus(msg) {
      if (!statusEl) return;
      statusEl.textContent = msg;
    }

    var dlRectoBtn = document.getElementById('bc-dl-recto');
    var dlVersoBtn = document.getElementById('bc-dl-verso');
    var dlBothBtn = document.getElementById('bc-dl-both');
    var resetBtn = document.getElementById('bc-reset');

    if (dlRectoBtn) {
      dlRectoBtn.addEventListener('click', async function () {
        await renderCards();
        var slug = slugify(fields.name.value, 'equipe');
        var fname = 'carte-visite-transversale-recto-' + slug + '.png';
        await downloadCanvasPng(rectoCanvas, fname);
        setStatus('Recto téléchargé (' + fname + ', 1004 × 650 px).');
      });
    }

    if (dlVersoBtn) {
      dlVersoBtn.addEventListener('click', async function () {
        await renderCards();
        var slug = slugify(fields.name.value, 'equipe');
        var fname = 'carte-visite-transversale-verso-' + slug + '.png';
        await downloadCanvasPng(versoCanvas, fname);
        setStatus('Verso téléchargé (' + fname + ', 1004 × 650 px).');
      });
    }

    if (dlBothBtn) {
      dlBothBtn.addEventListener('click', async function () {
        await renderCards();
        var slug = slugify(fields.name.value, 'equipe');
        await downloadCanvasPng(rectoCanvas, 'carte-visite-transversale-recto-' + slug + '.png');
        setTimeout(async function () {
          await downloadCanvasPng(versoCanvas, 'carte-visite-transversale-verso-' + slug + '.png');
          setStatus('Recto et Verso téléchargés (1004 × 650 px · 300 DPI).');
        }, 280);
      });
    }

    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        Object.keys(defaults).forEach(function (k) {
          if (fields[k]) fields[k].value = defaults[k];
        });
        renderCards();
        setStatus('Exemple par défaut restauré.');
      });
    }

    renderCards();
  }

  // =========================================================================
  // 2. GÉNÉRATEUR DE BANNIÈRE ÉVÉNEMENT RÉSEAUX SOCIAUX
  // =========================================================================
  function initBannerGenerator() {
    var root = document.getElementById('banner-generator');
    if (!root) return;

    var canvas = document.getElementById('ev-canvas');
    var statusEl = document.getElementById('ev-status');
    var dimsLabel = document.getElementById('ev-dims-label');
    var photoWrap = document.getElementById('ev-photo-controls');
    var fileLabel = document.getElementById('ev-file-name');

    var FORMATS = {
      banner: { w: 1920, h: 1005, label: 'Bannière Facebook / LinkedIn · 1920 × 1005 px', slug: 'banniere-1920x1005' },
      square: { w: 1080, h: 1080, label: 'Post carré Instagram · 1080 × 1080 px', slug: 'post-1080x1080' },
      story: { w: 1080, h: 1920, label: 'Story Instagram · 1080 × 1920 px', slug: 'story-1080x1920' },
    };

    var fields = {
      format: document.getElementById('ev-format'),
      theme: document.getElementById('ev-theme'),
      category: document.getElementById('ev-category'),
      title: document.getElementById('ev-title'),
      datetime: document.getElementById('ev-datetime'),
      location: document.getElementById('ev-location'),
      info: document.getElementById('ev-info'),
      photoPreset: document.getElementById('ev-photo-preset'),
      duotone: document.getElementById('ev-duotone'),
    };
    var fileInput = document.getElementById('ev-photo-upload');
    var clearUploadBtn = document.getElementById('ev-photo-clear');

    var defaults = {};
    Object.keys(fields).forEach(function (k) {
      if (!fields[k]) return;
      defaults[k] = fields[k].type === 'checkbox' ? fields[k].checked : fields[k].value;
    });

    var customPhotoUrl = null;
    var customPhotoImg = null;

    function getState() {
      return {
        format: fields.format.value || 'banner',
        theme: fields.theme.value || 'photo-prune',
        category: fields.category.value.trim(),
        title: fields.title.value.trim() || 'Événement Transversale',
        datetime: fields.datetime.value.trim(),
        location: fields.location.value.trim(),
        info: fields.info.value.trim(),
        photoPreset: fields.photoPreset.value || 'photos/potlatch-tournai.jpg',
        duotone: !!fields.duotone.checked,
      };
    }

    function updateControlsState() {
      var st = getState();
      var fmt = FORMATS[st.format] || FORMATS.banner;
      if (dimsLabel) dimsLabel.textContent = fmt.label;
      var usesPhoto = st.theme === 'photo-prune' || st.theme === 'photo-sarcelle';
      if (photoWrap) photoWrap.classList.toggle('is-muted', !usesPhoto);
      canvas.setAttribute('data-format', st.format);
    }

    async function loadBannerAssets(photoSrc) {
      var list = [
        loadImage(ASSETS.lockupWhite),
        loadImage(ASSETS.lockupColor),
        loadImage(ASSETS.markWhite),
        loadImage(ASSETS.markColor),
        loadImage(ASSETS.barreOrange),
        loadImage(ASSETS.barreVermillon),
        loadImage(ASSETS.barreBlanche),
      ];
      if (customPhotoImg) {
        list.push(Promise.resolve(customPhotoImg));
      } else {
        list.push(loadImage(photoSrc));
      }
      var res = await Promise.all(list);
      return {
        lockupWhite: res[0],
        lockupColor: res[1],
        markWhite: res[2],
        markColor: res[3],
        barreOrange: res[4],
        barreVermillon: res[5],
        barreBlanche: res[6],
        photo: res[7],
      };
    }

    function drawCategoryPill(ctx, text, x, y, bg, fg, fontSize, padX, padY) {
      if (!text) return 0;
      ctx.font = '800 ' + fontSize + 'px "Alegreya Sans", sans-serif';
      var upper = text.toUpperCase();
      var tw = ctx.measureText(upper).width;
      var pw = tw + padX * 2;
      var ph = fontSize + padY * 2;
      ctx.fillStyle = bg;
      ctx.fillRect(x, y, pw, ph);
      ctx.fillStyle = fg;
      ctx.textBaseline = 'middle';
      ctx.fillText(upper, x + padX, y + ph / 2 + 1);
      ctx.textBaseline = 'alphabetic';
      return ph;
    }

    function drawEventBanner(targetCanvas, st, imgs) {
      var fmt = FORMATS[st.format] || FORMATS.banner;
      var W = fmt.w;
      var H = fmt.h;
      targetCanvas.width = W;
      targetCanvas.height = H;
      var ctx = targetCanvas.getContext('2d');
      ctx.textBaseline = 'alphabetic';

      var isPhotoPrune = st.theme === 'photo-prune';
      var isPhotoSarcelle = st.theme === 'photo-sarcelle';
      var isPruneTypo = st.theme === 'prune-typo';
      var isOrangePrune = st.theme === 'orange-prune';
      var hasPhoto = isPhotoPrune || isPhotoSarcelle;

      var bgMain = isOrangePrune ? COLORS.orange : (isPhotoSarcelle ? COLORS.sarcelle : COLORS.prune);
      var titleColor = isOrangePrune ? COLORS.prune : COLORS.blanc;
      var dateColor = isOrangePrune ? COLORS.prune : COLORS.orange;
      var bodyColor = isOrangePrune ? '#330B20' : '#FFFFFF';
      var pillBg = isOrangePrune ? COLORS.prune : (isPhotoSarcelle ? COLORS.prune : COLORS.vermillon);
      var pillFg = COLORS.blanc;
      var barreImg = isOrangePrune ? imgs.barreVermillon : imgs.barreOrange;

      // Fond principal
      ctx.fillStyle = bgMain;
      ctx.fillRect(0, 0, W, H);

      if (st.format === 'banner') {
        // ---- FORMAT 1920 × 1005 (Bannière événement Facebook / LinkedIn) ----
        var padX = 96;
        var textColW = hasPhoto ? 860 : 1460;

        if (hasPhoto) {
          var phX = Math.round(W * 0.52);
          drawPhotoCover(ctx, imgs.photo, phX, 0, W - phX, H, st.duotone);
          // Mark discret sur le coin photo
          drawSvgFit(ctx, imgs.markWhite, W - 148, 52, 92, 92, 0.5, 0.5);
        } else {
          // Filigrane mark géant pour les versions typographiques
          ctx.save();
          ctx.globalAlpha = isOrangePrune ? 0.1 : 0.08;
          drawSvgFit(ctx, isOrangePrune ? imgs.markColor : imgs.markWhite, W - 640, 80, 620, 620, 0.5, 0.5);
          ctx.restore();
        }

        // Bande de pied prune dédiée (assure contraste lockup blanc sur fond orange ou sarcelle)
        var footerH = 148;
        if (isOrangePrune || isPhotoSarcelle) {
          ctx.fillStyle = COLORS.prune;
          ctx.fillRect(0, H - footerH, hasPhoto ? Math.round(W * 0.52) : W, footerH);
        }

        // Barre transversale traversante (−3,5°, au-dessus du pied sans toucher le lockup)
        drawBarre(ctx, barreImg, W * 0.5, 788, W * 1.14, -3.5);

        var y = 84;
        if (st.category) {
          var ph = drawCategoryPill(ctx, st.category, padX, y, pillBg, pillFg, 28, 22, 12);
          y += ph + 30;
        } else {
          y += 24;
        }

        // Titre Shrikhand
        var titleFit = fitHeading(ctx, st.title, '"Shrikhand", serif', '400', hasPhoto ? 98 : 118, 54, textColW, 3);
        ctx.fillStyle = titleColor;
        ctx.font = '400 ' + titleFit.size + 'px "Shrikhand", serif';
        var titleLH = Math.round(titleFit.size * 1.04);
        var ty = y + Math.round(titleFit.size * 0.85);
        titleFit.lines.forEach(function (line, idx) {
          ctx.fillText(line, padX, ty + idx * titleLH);
        });
        y = ty + (titleFit.lines.length - 1) * titleLH + 42;

        // Date & heure
        if (st.datetime) {
          ctx.fillStyle = dateColor;
          ctx.font = '800 40px "Alegreya Sans", sans-serif';
          var dtLines = wrapLines(ctx, st.datetime, textColW, 2);
          dtLines.forEach(function (l, idx) {
            ctx.fillText(l, padX, y + idx * 46);
          });
          y += dtLines.length * 46 + 8;
        }

        // Lieu
        if (st.location) {
          ctx.fillStyle = bodyColor;
          ctx.font = '700 31px "Alegreya Sans", sans-serif';
          var locLines = wrapLines(ctx, st.location, textColW, 2);
          locLines.forEach(function (l, idx) {
            ctx.fillText(l, padX, y + idx * 36);
          });
          y += locLines.length * 36 + 8;
        }

        // Infos pratiques
        if (st.info) {
          ctx.fillStyle = isOrangePrune ? '#4A1230' : '#F3DCE8';
          ctx.font = '400 27px "Alegreya Sans", sans-serif';
          var infoLines = wrapLines(ctx, st.info, textColW, 2);
          infoLines.forEach(function (l, idx) {
            ctx.fillText(l, padX, y + idx * 33);
          });
        }

        // Pied : Lockup officiel blanc sur prune + transversale.be
        drawSvgFit(ctx, imgs.lockupWhite, padX, H - footerH + 38, 330, 78, 0, 0.5);
        if (!hasPhoto) {
          ctx.fillStyle = COLORS.orange;
          ctx.font = '800 28px "Alegreya Sans", sans-serif';
          ctx.textAlign = 'right';
          ctx.fillText('transversale.be', W - padX, H - footerH + 88);
          ctx.textAlign = 'left';
        }
      } else if (st.format === 'square') {
        // ---- FORMAT 1080 × 1080 (Post carré Instagram) ----
        var padX = 76;
        var textW = W - padX * 2;
        var splitY = hasPhoto ? 464 : 0;

        if (hasPhoto) {
          drawPhotoCover(ctx, imgs.photo, 0, 0, W, splitY + 26, st.duotone);
          // Panneau bas plein
          ctx.fillStyle = bgMain;
          ctx.fillRect(0, splitY, W, H - splitY);
          // Mark officiel blanc en haut à droite
          drawSvgFit(ctx, imgs.markWhite, W - 150, 48, 96, 96, 0.5, 0.5);
          // Barre transversale en biais (−4,5°) sur la coupure
          drawBarre(ctx, barreImg, W * 0.5, splitY + 4, W * 1.24, -4.5);
        } else {
          ctx.save();
          ctx.globalAlpha = isOrangePrune ? 0.1 : 0.08;
          drawSvgFit(ctx, isOrangePrune ? imgs.markColor : imgs.markWhite, W - 460, 40, 460, 460, 0.5, 0.5);
          ctx.restore();
          drawBarre(ctx, barreImg, W * 0.5, 110, W * 1.24, -4.5);
        }

        var footerH = 128;
        if (isOrangePrune || isPhotoSarcelle) {
          ctx.fillStyle = COLORS.prune;
          ctx.fillRect(0, H - footerH, W, footerH);
        }

        var y = hasPhoto ? splitY + 76 : 204;
        if (st.category) {
          var ph = drawCategoryPill(ctx, st.category, padX, y, pillBg, pillFg, 22, 18, 9);
          y += ph + 24;
        }

        var titleFit = fitHeading(ctx, st.title, '"Shrikhand", serif', '400', hasPhoto ? 76 : 100, 46, textW, hasPhoto ? 2 : 3);
        ctx.fillStyle = titleColor;
        ctx.font = '400 ' + titleFit.size + 'px "Shrikhand", serif';
        var titleLH = Math.round(titleFit.size * 1.04);
        var ty = y + Math.round(titleFit.size * 0.84);
        titleFit.lines.forEach(function (line, idx) {
          ctx.fillText(line, padX, ty + idx * titleLH);
        });
        y = ty + (titleFit.lines.length - 1) * titleLH + 34;

        if (st.datetime) {
          ctx.fillStyle = dateColor;
          ctx.font = '800 34px "Alegreya Sans", sans-serif';
          var dtLines = wrapLines(ctx, st.datetime, textW, 2);
          dtLines.forEach(function (l, idx) {
            ctx.fillText(l, padX, y + idx * 40);
          });
          y += dtLines.length * 40 + 6;
        }

        if (st.location) {
          ctx.fillStyle = bodyColor;
          ctx.font = '700 26px "Alegreya Sans", sans-serif';
          var locLines = wrapLines(ctx, st.location, textW, 2);
          locLines.forEach(function (l, idx) {
            ctx.fillText(l, padX, y + idx * 32);
          });
          y += locLines.length * 32 + 6;
        }

        if (st.info) {
          ctx.fillStyle = isOrangePrune ? '#4A1230' : '#F3DCE8';
          ctx.font = '400 24px "Alegreya Sans", sans-serif';
          var infoLines = wrapLines(ctx, st.info, textW, 2);
          infoLines.forEach(function (l, idx) {
            ctx.fillText(l, padX, y + idx * 30);
          });
        }

        // Pied : lockup blanc + transversale.be
        drawSvgFit(ctx, imgs.lockupWhite, padX, H - footerH + 28, 300, 72, 0, 0.5);
        ctx.fillStyle = COLORS.orange;
        ctx.font = '800 24px "Alegreya Sans", sans-serif';
        ctx.textAlign = 'right';
        ctx.fillText('transversale.be', W - padX, H - footerH + 74);
        ctx.textAlign = 'left';
      } else {
        // ---- FORMAT 1080 × 1920 (Story Instagram, zones sûres respectées) ----
        var padX = 84;
        var textW = W - padX * 2;
        var splitY = hasPhoto ? 860 : 0;

        if (hasPhoto) {
          drawPhotoCover(ctx, imgs.photo, 0, 0, W, splitY + 34, st.duotone);
          ctx.fillStyle = bgMain;
          ctx.fillRect(0, splitY, W, H - splitY);
          // Mark dans la zone sûre haute (sous la barre de story)
          drawSvgFit(ctx, imgs.markWhite, W - 164, 150, 96, 96, 0.5, 0.5);
          drawBarre(ctx, barreImg, W * 0.5, splitY + 6, W * 1.28, -5.5);
        } else {
          ctx.save();
          ctx.globalAlpha = isOrangePrune ? 0.1 : 0.08;
          drawSvgFit(ctx, isOrangePrune ? imgs.markColor : imgs.markWhite, W - 520, 200, 540, 540, 0.5, 0.5);
          ctx.restore();
          drawBarre(ctx, barreImg, W * 0.5, 310, W * 1.28, -5);
        }

        // Zone sûre basse Instagram (~220px) : bande prune ancrée en bas
        var footerH = 260;
        if (isOrangePrune || isPhotoSarcelle) {
          ctx.fillStyle = COLORS.prune;
          ctx.fillRect(0, H - footerH, W, footerH);
        }

        var y = hasPhoto ? splitY + 96 : 450;
        if (st.category) {
          var ph = drawCategoryPill(ctx, st.category, padX, y, pillBg, pillFg, 30, 24, 12);
          y += ph + 44;
        }

        var titleFit = fitHeading(ctx, st.title, '"Shrikhand", serif', '400', hasPhoto ? 104 : 122, 58, textW, 3);
        ctx.fillStyle = titleColor;
        ctx.font = '400 ' + titleFit.size + 'px "Shrikhand", serif';
        var titleLH = Math.round(titleFit.size * 1.06);
        var ty = y + Math.round(titleFit.size * 0.85);
        titleFit.lines.forEach(function (line, idx) {
          ctx.fillText(line, padX, ty + idx * titleLH);
        });
        y = ty + (titleFit.lines.length - 1) * titleLH + 58;

        if (st.datetime) {
          ctx.fillStyle = dateColor;
          ctx.font = '800 46px "Alegreya Sans", sans-serif';
          var dtLines = wrapLines(ctx, st.datetime, textW, 2);
          dtLines.forEach(function (l, idx) {
            ctx.fillText(l, padX, y + idx * 54);
          });
          y += dtLines.length * 54 + 16;
        }

        if (st.location) {
          ctx.fillStyle = bodyColor;
          ctx.font = '700 36px "Alegreya Sans", sans-serif';
          var locLines = wrapLines(ctx, st.location, textW, 2);
          locLines.forEach(function (l, idx) {
            ctx.fillText(l, padX, y + idx * 44);
          });
          y += locLines.length * 44 + 16;
        }

        if (st.info) {
          ctx.fillStyle = isOrangePrune ? '#4A1230' : '#F3DCE8';
          ctx.font = '400 32px "Alegreya Sans", sans-serif';
          var infoLines = wrapLines(ctx, st.info, textW, 3);
          infoLines.forEach(function (l, idx) {
            ctx.fillText(l, padX, y + idx * 40);
          });
        }

        // Pied au-dessus de la zone de réponse Story
        drawSvgFit(ctx, imgs.lockupWhite, padX, H - footerH + 46, 360, 88, 0, 0.5);
        ctx.fillStyle = COLORS.orange;
        ctx.font = '800 30px "Alegreya Sans", sans-serif';
        ctx.textAlign = 'right';
        ctx.fillText('transversale.be', W - padX, H - footerH + 100);
        ctx.textAlign = 'left';
      }
    }

    async function renderBanner() {
      updateControlsState();
      await ensureFonts();
      var st = getState();
      var imgs = await loadBannerAssets(st.photoPreset);
      drawEventBanner(canvas, st, imgs);
    }

    Object.keys(fields).forEach(function (k) {
      if (!fields[k]) return;
      fields[k].addEventListener('input', function () { renderBanner(); });
      fields[k].addEventListener('change', function () { renderBanner(); });
    });

    // Raccourcis de catégorie (chips)
    root.querySelectorAll('[data-ev-cat]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        fields.category.value = btn.getAttribute('data-ev-cat');
        renderBanner();
      });
    });

    // Import de photo personnalisée
    if (fileInput) {
      fileInput.addEventListener('change', function () {
        var file = fileInput.files && fileInput.files[0];
        if (!file) return;
        if (customPhotoUrl) URL.revokeObjectURL(customPhotoUrl);
        customPhotoUrl = URL.createObjectURL(file);
        var img = new Image();
        img.onload = function () {
          customPhotoImg = img;
          if (fileLabel) fileLabel.textContent = file.name;
          if (clearUploadBtn) clearUploadBtn.hidden = false;
          // Si l'utilisateur était sur un thème sans photo, basculer sur Photo + Prune
          if (fields.theme.value !== 'photo-prune' && fields.theme.value !== 'photo-sarcelle') {
            fields.theme.value = 'photo-prune';
          }
          renderBanner();
        };
        img.src = customPhotoUrl;
      });
    }

    if (clearUploadBtn) {
      clearUploadBtn.addEventListener('click', function () {
        if (customPhotoUrl) URL.revokeObjectURL(customPhotoUrl);
        customPhotoUrl = null;
        customPhotoImg = null;
        if (fileInput) fileInput.value = '';
        if (fileLabel) fileLabel.textContent = 'Photo de démonstration active';
        clearUploadBtn.hidden = true;
        renderBanner();
      });
    }

    var dlBtn = document.getElementById('ev-dl');
    var resetBtn = document.getElementById('ev-reset');

    if (dlBtn) {
      dlBtn.addEventListener('click', async function () {
        await renderBanner();
        var st = getState();
        var fmt = FORMATS[st.format] || FORMATS.banner;
        var titleSlug = slugify(st.title, 'evenement');
        var fname = 'transversale-' + titleSlug + '-' + fmt.slug + '.png';
        await downloadCanvasPng(canvas, fname);
        if (statusEl) {
          statusEl.textContent = 'Visuel téléchargé (' + fname + ', ' + fmt.w + ' × ' + fmt.h + ' px).';
        }
      });
    }

    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        Object.keys(defaults).forEach(function (k) {
          if (!fields[k]) return;
          if (fields[k].type === 'checkbox') fields[k].checked = defaults[k];
          else fields[k].value = defaults[k];
        });
        if (customPhotoUrl) URL.revokeObjectURL(customPhotoUrl);
        customPhotoUrl = null;
        customPhotoImg = null;
        if (fileInput) fileInput.value = '';
        if (fileLabel) fileLabel.textContent = 'Photo de démonstration active';
        if (clearUploadBtn) clearUploadBtn.hidden = true;
        renderBanner();
        if (statusEl) statusEl.textContent = 'Exemple par défaut restauré.';
      });
    }

    renderBanner();
  }

  function boot() {
    initCardGenerator();
    initBannerGenerator();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
