/*
 * Iguana Alts 3D skin viewer.
 *
 * Draws a Minecraft skin as a 3D player with CSS 3D transforms: no libraries, no WebGL.
 * Drag (or use the arrow keys) to turn it 360 degrees.
 *
 *   <div class="mc-viewer" data-scale="8" data-scale-small="5" data-name="Screxou"></div>
 *   <div class="mc-viewer" data-scale="26" data-scale-small="16" data-head-only="1"></div>   (just the head)
 *
 * Elements with data-preview="Name" open a dialog that shows that username as an in-game
 * nametag above the player, with the account details below. Elements with data-cape="texture.png"
 * open it with the player wearing that cape, turned to show it from behind.
 */
(function () {
  "use strict";

  var IMG = "/assets/images/mc/";
  // edged: draw thin dark edges on every face, so a one-colour skin still shows its shape.
  var IGUANA = { src: IMG + "iguana-skin-display.png", slim: true, legacy: false, edged: true };
  var REDUCED = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var SHADE = { top: 1, front: 0.94, left: 0.78, right: 0.78, back: 0.64, bottom: 0.52 };

  // Texture regions of a w*h*d box whose layout starts at (u, v) in a skin.
  function regions(u, v, w, h, d) {
    return {
      front: [u + d, v + d, w, h], back: [u + 2 * d + w, v + d, w, h],
      right: [u, v + d, d, h], left: [u + d + w, v + d, d, h],
      top: [u + d, v, w, d], bottom: [u + d + w, v, w, d]
    };
  }

  function el(cls, style) {
    var e = document.createElement("div");
    e.className = cls;
    if (style) e.style.cssText = style;
    return e;
  }

  /*
   * A box centred on its origin. size = [w, h, d] in skin pixels, grow = how far an outer
   * layer sticks out. faces[name] = { src, tw, th, r: [u, v, w, h] }.
   */
  function box(P, size, grow, faces) {
    var W = (size[0] + grow * 2) * P, H = (size[1] + grow * 2) * P, D = (size[2] + grow * 2) * P;
    var b = el("mc-box");
    var spec = {
      front: [W, H, "translateZ(" + D / 2 + "px)"],
      back: [W, H, "rotateY(180deg) translateZ(" + D / 2 + "px)"],
      right: [D, H, "rotateY(-90deg) translateZ(" + W / 2 + "px)"],
      left: [D, H, "rotateY(90deg) translateZ(" + W / 2 + "px)"],
      top: [W, D, "rotateX(90deg) translateZ(" + H / 2 + "px)"],
      bottom: [W, D, "rotateX(-90deg) translateZ(" + H / 2 + "px)"]
    };
    Object.keys(spec).forEach(function (name) {
      var f = faces[name];
      if (!f) return;
      var s = spec[name], fw = s[0], fh = s[1], r = f.r;
      var sx = fw / (r[2] * P), sy = fh / (r[3] * P); // stretch for outer layers
      b.appendChild(el("mc-face",
        "width:" + fw + "px;height:" + fh + "px;margin:" + (-fh / 2) + "px 0 0 " + (-fw / 2) + "px;" +
        "transform:" + s[2] + ";" +
        "background-image:url('" + f.src + "');" +
        "background-size:" + (f.tw * P * sx) + "px " + (f.th * P * sy) + "px;" +
        "background-position:" + (-r[0] * P * sx) + "px " + (-r[1] * P * sy) + "px;" +
        "filter:brightness(" + SHADE[name] + ")"));
    });
    return b;
  }

  function skinFaces(skin, u, v, w, h, d) {
    var rg = regions(u, v, w, h, d), out = {};
    Object.keys(rg).forEach(function (k) { out[k] = { src: skin.src, tw: 64, th: skin.legacy ? 32 : 64, r: rg[k] }; });
    return out;
  }

  function capeFaces(src) {
    var rg = regions(0, 0, 10, 16, 1), out = {};
    // The design (texture front) is on the side facing away from the player, which is the box's back.
    var swap = { front: rg.back, back: rg.front, left: rg.right, right: rg.left, top: rg.top, bottom: rg.bottom };
    Object.keys(swap).forEach(function (k) { out[k] = { src: src, tw: 64, th: 32, r: swap[k] }; });
    return out;
  }

  // Place a node at model position (x right, y up, z toward the viewer), in skin pixels.
  // Everything is shifted down 16 so the player turns around its middle.
  function at(node, P, x, y, z) {
    node.style.transform = "translate3d(" + x * P + "px," + -(y - 16) * P + "px," + z * P + "px)";
    return node;
  }

  /* Build the player (or just its head) for a skin, optionally wearing a cape. Returns the parts to animate. */
  function buildModel(model, skin, P, headOnly, cape) {
    model.textContent = "";
    model.classList.toggle("mc-edged", !!skin.edged);
    var aw = skin.slim ? 3 : 4, legacy = skin.legacy;

    function part(x, y, z, size, base, over, grow) {
      var g = el("mc-part");
      g.appendChild(box(P, size, 0, skinFaces(skin, base[0], base[1], size[0], size[1], size[2])));
      if (over) g.appendChild(box(P, size, grow, skinFaces(skin, over[0], over[1], size[0], size[1], size[2])));
      return at(g, P, x, y, z);
    }
    // A limb hangs from a joint so it can swing. The joint sits 2px below the top of the limb.
    function limb(x, top, size, base, over) {
      var joint = at(el("mc-joint"), P, x, top - 2, 0);
      var g = el("mc-part", "transform:translate3d(0," + (size[1] / 2 - 2) * P + "px,0)");
      g.appendChild(box(P, size, 0, skinFaces(skin, base[0], base[1], size[0], size[1], size[2])));
      if (over) g.appendChild(box(P, size, 0.25, skinFaces(skin, over[0], over[1], size[0], size[1], size[2])));
      joint.appendChild(g);
      model.appendChild(joint);
      return joint;
    }

    if (headOnly) {
      model.appendChild(part(0, 16, 0, [8, 8, 8], [0, 0], [32, 0], 0.5)); // centred on the pivot
      return null;
    }
    model.appendChild(part(0, 18, 0, [8, 12, 4], [16, 16], legacy ? null : [16, 32], 0.25));
    model.appendChild(part(0, 28, 0, [8, 8, 8], [0, 0], [32, 0], 0.5));
    var parts = {
      rArm: limb(-(4 + aw / 2), 24, [aw, 12, 4], [40, 16], legacy ? null : [40, 32]),
      lArm: limb(4 + aw / 2, 24, [aw, 12, 4], legacy ? [40, 16] : [32, 48], legacy ? null : [48, 48]),
      rLeg: limb(-2, 12, [4, 12, 4], [0, 16], legacy ? null : [0, 32]),
      lLeg: limb(2, 12, [4, 12, 4], legacy ? [0, 16] : [16, 48], legacy ? null : [0, 48])
    };
    if (cape) {
      // The cape hangs from the top of the back and swings out a little.
      var hinge = at(el("mc-joint"), P, 0, 24, -2.6);
      var cloth = el("mc-part", "transform:translate3d(0," + 8 * P + "px," + -0.5 * P + "px)");
      cloth.appendChild(box(P, [10, 16, 1], 0, capeFaces(cape)));
      hinge.appendChild(cloth);
      model.appendChild(hinge);
      parts.cape = hinge;
    }
    return parts;
  }

  /*
   * Nametag lettering: an original blocky pixel font in the style of in-game nametags,
   * covering everything a Minecraft username can contain (A-Z, a-z, 0-9 and _).
   * Each glyph is rows of "#" (ink) and "." (blank): 7 rows above the baseline, then
   * optional descender rows. Glyph width = row length.
   */
  var GLYPHS = {
    A: ".###.|#...#|#...#|#####|#...#|#...#|#...#", B: "####.|#...#|####.|#...#|#...#|#...#|####.",
    C: ".###.|#...#|#....|#....|#....|#...#|.###.", D: "####.|#...#|#...#|#...#|#...#|#...#|####.",
    E: "#####|#....|###..|#....|#....|#....|#####", F: "#####|#....|###..|#....|#....|#....|#....",
    G: ".####|#....|#..##|#...#|#...#|#...#|.####", H: "#...#|#...#|#####|#...#|#...#|#...#|#...#",
    I: "###|.#.|.#.|.#.|.#.|.#.|###", J: "....#|....#|....#|....#|....#|#...#|.###.",
    K: "#...#|#..#.|###..|#..#.|#...#|#...#|#...#", L: "#....|#....|#....|#....|#....|#....|#####",
    M: "#...#|##.##|#.#.#|#...#|#...#|#...#|#...#", N: "#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
    O: ".###.|#...#|#...#|#...#|#...#|#...#|.###.", P: "####.|#...#|####.|#....|#....|#....|#....",
    Q: ".###.|#...#|#...#|#...#|#...#|#..#.|.##.#", R: "####.|#...#|####.|#...#|#...#|#...#|#...#",
    S: ".####|#....|.###.|....#|....#|#...#|.###.", T: "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    U: "#...#|#...#|#...#|#...#|#...#|#...#|.###.", V: "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    W: "#...#|#...#|#...#|#...#|#.#.#|##.##|#...#", X: "#...#|.#.#.|..#..|.#.#.|#...#|#...#|#...#",
    Y: "#...#|.#.#.|..#..|..#..|..#..|..#..|..#..", Z: "#####|....#|...#.|..#..|.#...|#....|#####",
    a: ".....|.....|.###.|....#|.####|#...#|.####", b: "#....|#....|#.##.|##..#|#...#|#...#|####.",
    c: ".....|.....|.###.|#...#|#....|#...#|.###.", d: "....#|....#|.##.#|#..##|#...#|#...#|.####",
    e: ".....|.....|.###.|#...#|#####|#....|.####", f: "..##|.#..|####|.#..|.#..|.#..|.#..",
    g: ".....|.....|.####|#...#|#...#|#...#|.####|....#|####.", h: "#....|#....|#.##.|##..#|#...#|#...#|#...#",
    i: "#|.|#|#|#|#|#", j: "....#|.....|....#|....#|....#|....#|....#|#...#|.###.",
    k: "#...|#...|#..#|#.#.|##..|#.#.|#..#", l: "#.|#.|#.|#.|#.|#.|.#",
    m: ".....|.....|##.#.|#.#.#|#.#.#|#...#|#...#", n: ".....|.....|####.|#...#|#...#|#...#|#...#",
    o: ".....|.....|.###.|#...#|#...#|#...#|.###.", p: ".....|.....|#.##.|##..#|#...#|#...#|####.|#....|#....",
    q: ".....|.....|.##.#|#..##|#...#|#...#|.####|....#|....#", r: ".....|.....|#.##.|##..#|#....|#....|#....",
    s: ".....|.....|.####|#....|.###.|....#|####.", t: ".#.|.#.|###|.#.|.#.|.#.|..#",
    u: ".....|.....|#...#|#...#|#...#|#...#|.####", v: ".....|.....|#...#|#...#|#...#|.#.#.|..#..",
    w: ".....|.....|#...#|#...#|#.#.#|#.#.#|.####", x: ".....|.....|#...#|.#.#.|..#..|.#.#.|#...#",
    y: ".....|.....|#...#|#...#|#...#|#...#|.####|....#|####.", z: ".....|.....|#####|...#.|..#..|.#...|#####",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.", "1": "..#..|.##..|..#..|..#..|..#..|..#..|#####",
    "2": ".###.|#...#|....#|..##.|.#...|#...#|#####", "3": ".###.|#...#|....#|..##.|....#|#...#|.###.",
    "4": "...##|..#.#|.#..#|#...#|#####|....#|....#", "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": "..##.|.#...|#....|####.|#...#|#...#|.###.", "7": "#####|#...#|....#|...#.|..#..|..#..|..#..",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.", "9": ".###.|#...#|#...#|.####|....#|...#.|.##..",
    _: ".....|.....|.....|.....|.....|.....|.....|#####"
  };

  /* Draw text in the nametag font. s = screen pixels per font pixel. */
  function pixelText(text, s, color) {
    var glyphs = [], width = 0, rows = 7;
    for (var k = 0; k < text.length; k++) {
      var g = GLYPHS[text[k]];
      if (!g) continue;
      g = g.split("|");
      rows = Math.max(rows, g.length);
      glyphs.push(g);
      width += g[0].length + 1;
    }
    var c = document.createElement("canvas");
    c.width = Math.max(1, width) * s;
    c.height = (rows + 1) * s;
    var ctx = c.getContext("2d");
    // White nametags get the in-game drop shadow; coloured names (claim cards) are drawn flat.
    (color ? [[color, 0]] : [["#3f3f3f", 1], ["#ffffff", 0]]).forEach(function (pass) {
      ctx.fillStyle = pass[0];
      var x0 = 0;
      glyphs.forEach(function (g) {
        for (var y = 0; y < g.length; y++)
          for (var x = 0; x < g[y].length; x++)
            if (g[y][x] === "#") ctx.fillRect((x0 + x + pass[1]) * s, (y + pass[1]) * s, s, s);
        x0 += g[0].length + 1;
      });
    });
    c.setAttribute("aria-hidden", "true");
    return c;
  }

  /* A viewer inside `host`. */
  function Viewer(host, opts) {
    var small = window.innerWidth < 820 && opts.scaleSmall;
    var P = small ? opts.scaleSmall : opts.scale;
    var top = opts.name !== undefined ? 8 : 1, bottom = opts.ground ? 4 : 2;
    var H = (32 + top + bottom) * P, W = 22 * P;
    if (opts.headOnly) { H = W = 13 * P; top = bottom = 0; opts.name = undefined; }
    var font = P >= 8 ? 3 : 2; // screen pixels per nametag font pixel

    host.textContent = "";
    host.classList.add("is-live");
    if (opts.ground) host.style.setProperty("--ground", bottom * P + "px"); // grass strip the feet stand on
    var scene = el("mc-scene", "width:" + W + "px;height:" + H + "px;perspective:" + 70 * P + "px");
    var model = el("mc-model", "top:" + (opts.headOnly ? H / 2 : H - (bottom + 16) * P) + "px");
    scene.appendChild(model);
    // The nametag is part of the model, so it turns with the player. It has a front and a
    // back face, so the name reads the right way round from either side.
    var tag = at(el("mc-tag3d"), P, 0, 33.5, 0);
    var tagFaces = ["", "rotateY(180deg) "].map(function (turn) {
      var f = el("mc-nametag", "padding:" + font + "px " + 2 * font + "px;transform:" + turn + "translate(-50%,-100%)");
      tag.appendChild(f);
      return f;
    });
    host.appendChild(scene);

    scene.tabIndex = 0;
    scene.setAttribute("role", "img");
    scene.setAttribute("aria-label", opts.label || "3D Minecraft player. Drag or use the arrow keys to turn it.");

    var yaw = opts.yaw !== undefined ? opts.yaw : -30, pitch = -12, dragging = false, lastX = 0, lastY = 0, visible = true;
    // Turning by itself starts at once, or after a pause when asked to face a set angle (e.g. a cape's back).
    var idleAt = opts.yaw !== undefined ? performance.now() : -1e9;
    var limbs = null, t0 = performance.now();

    var skinNow = opts.skin || IGUANA, capeNow = opts.cape || null;
    this.setSkin = function (skin) {
      skinNow = skin;
      limbs = buildModel(model, skin, P, opts.headOnly, capeNow);
      if (opts.name !== undefined) model.appendChild(tag);
    };
    this.setName = function (name) {
      tagFaces.forEach(function (f) {
        f.textContent = "";
        if (name) f.appendChild(pixelText(name, font));
      });
      tag.hidden = !name;
    };
    /* Wear a cape (texture URL) or none (null). */
    this.setCape = function (src) { capeNow = src || null; this.setSkin(skinNow); };
    /* Turn to an angle, e.g. 160 to show the back. */
    this.turnTo = function (deg) { yaw = deg; idleAt = performance.now(); };
    this.setSkin(skinNow);
    if (opts.name !== undefined) this.setName(opts.name);

    scene.addEventListener("pointerdown", function (e) {
      dragging = true; lastX = e.clientX; lastY = e.clientY;
      scene.setPointerCapture(e.pointerId);
      scene.classList.add("is-dragging");
    });
    scene.addEventListener("pointermove", function (e) {
      if (!dragging) return;
      yaw += (e.clientX - lastX) * 0.6;
      if (e.pointerType === "mouse") pitch = Math.max(-40, Math.min(25, pitch - (e.clientY - lastY) * 0.3));
      lastX = e.clientX; lastY = e.clientY;
    });
    function release() { dragging = false; idleAt = performance.now(); scene.classList.remove("is-dragging"); }
    scene.addEventListener("pointerup", release);
    scene.addEventListener("pointercancel", release);
    scene.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") yaw -= 15;
      else if (e.key === "ArrowRight") yaw += 15;
      else if (e.key === "ArrowUp") pitch = Math.max(-40, pitch - 8);
      else if (e.key === "ArrowDown") pitch = Math.min(25, pitch + 8);
      else return;
      e.preventDefault(); idleAt = performance.now();
    });

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) { visible = entries[0].isIntersecting; if (visible) loop(); }).observe(scene);
    }

    model.style.transform = "rotateX(" + pitch + "deg) rotateY(" + yaw + "deg)"; // first pose, before any frame runs
    var last = performance.now(), running = false;
    function frame(now) {
      running = false;
      var dt = Math.min(50, now - last); last = now;
      if (!REDUCED && !dragging && now - idleAt > 2500) yaw += dt * 0.025;
      model.style.transform = "rotateX(" + pitch + "deg) rotateY(" + yaw + "deg)";
      if (limbs) {
        var a = REDUCED ? 0 : Math.sin((now - t0) / 650) * 14;
        limbs.rArm.style.transform = limbs.rArm.style.transform.replace(/ rotateX\([^)]*\)/, "") + " rotateX(" + a + "deg)";
        limbs.lArm.style.transform = limbs.lArm.style.transform.replace(/ rotateX\([^)]*\)/, "") + " rotateX(" + -a + "deg)";
        limbs.rLeg.style.transform = limbs.rLeg.style.transform.replace(/ rotateX\([^)]*\)/, "") + " rotateX(" + -a + "deg)";
        limbs.lLeg.style.transform = limbs.lLeg.style.transform.replace(/ rotateX\([^)]*\)/, "") + " rotateX(" + a + "deg)";
        if (limbs.cape) limbs.cape.style.transform = limbs.cape.style.transform.replace(/ rotateX\([^)]*\)/, "") + " rotateX(" + -(10 + Math.abs(a) * 0.4) + "deg)";
      }
      if (visible && host.isConnected) loop();
    }
    function loop() { if (!running) { running = true; requestAnimationFrame(frame); } }
    this.wake = loop;
    loop();
  }

  var dialog, dlgViewer, dlgName, dlgBuy;
  // What every account comes with, listed in the username preview.
  var INCLUDED = ["No bans", "Fresh stats across all servers", "0 playtime, no one has played before", "Comes with the original purchase email"];
  // What a cape code is, listed in the cape preview.
  var CAPE_INCLUDED = ["Cape code, redeemable on your own account"];

  /* The preview: a big player standing on grass, details below.
     `d` is the clicked card's dataset. Usernames: preview (the name), buy, price, note.
     Capes: cape (texture URL), capeName, buy, price. */
  function openPreview(d) {
    var isCape = !!d.cape, title = isCape ? d.capeName + " cape" : d.preview;
    if (!dialog) {
      dialog = document.createElement("dialog");
      dialog.className = "mc-dialog";
      dialog.setAttribute("aria-labelledby", "mc-dialog-title");
      dialog.innerHTML =
        '<button type="button" class="mc-close" aria-label="Close">&times;</button>' +
        '<div class="mc-viewer mc-viewer-dialog"></div>' +
        '<div class="mc-details">' +
        '<div class="mc-details-head"><h2 id="mc-dialog-title" class="mc-dialog-name"></h2><span class="mc-price"></span></div>' +
        '<p class="muted small mc-sub"></p>' +
        '<p class="mc-note-line" hidden></p>' +
        '<ul class="mc-included"></ul>' +
        '<a class="btn mc-buy" rel="noopener">Buy on Discord</a>' +
        "</div>";
      document.body.appendChild(dialog);
      dlgName = dialog.querySelector(".mc-dialog-name");
      dlgBuy = dialog.querySelector(".mc-buy");
      dialog.querySelector(".mc-close").addEventListener("click", function () { dialog.close(); });
      dialog.addEventListener("click", function (e) { if (e.target === dialog) dialog.close(); });
    }
    dlgName.textContent = title;
    dialog.querySelector(".mc-price").textContent = d.price || "";
    dialog.querySelector(".mc-sub").textContent = isCape
      ? "How the cape looks on a player. Drag the player to turn it."
      : "How the name looks above your head in game. Drag the player to turn it.";
    var note = dialog.querySelector(".mc-note-line");
    note.textContent = d.note || "";
    note.hidden = !d.note;
    var list = dialog.querySelector(".mc-included");
    list.textContent = "";
    (isCape ? CAPE_INCLUDED : INCLUDED).forEach(function (s) {
      var li = document.createElement("li");
      li.textContent = s;
      list.appendChild(li);
    });
    dlgBuy.textContent = "Buy " + (isCape ? "the " + title : title) + " on Discord";
    dlgBuy.href = d.buy || "/";
    dialog.showModal();
    dialog.scrollTop = 0;
    var label = isCape ? "3D player wearing the " + title + ". Drag to turn it."
                       : "3D player with the name " + title + " above its head. Drag to turn it.";
    if (!dlgViewer) {
      var roomy = window.innerHeight >= 980;
      dlgViewer = new Viewer(dialog.querySelector(".mc-viewer"), {
        scale: roomy ? 10 : 8, scaleSmall: 7, ground: true, skin: IGUANA,
        name: isCape ? "" : title, cape: isCape ? d.cape : null, yaw: isCape ? 160 : -30, label: label
      });
    } else {
      dlgViewer.setName(isCape ? "" : title);
      dlgViewer.setCape(isCape ? d.cape : null);
      dlgViewer.turnTo(isCape ? 160 : -30);
      dlgViewer.wake();
    }
    dialog.querySelector(".mc-scene").setAttribute("aria-label", label);
  }

  /* Claim cards: every few seconds the front card goes to the back of the deck. Stops while one is hovered or focused. */
  function cycleSnipes(stack) {
    var slots = [].slice.call(stack.children), first = 0;
    if (slots.length < 5) return;
    setInterval(function () {
      if (document.hidden || stack.matches(":hover") || stack.contains(document.activeElement)) return;
      first = (first + 1) % slots.length;
      slots.forEach(function (slot, k) {
        var i = (k - first + slots.length) % slots.length;
        slot.style.setProperty("--i", i);
        slot.classList.toggle("front", i === 0);
        slot.classList.toggle("far", i > 3);
        slot.tabIndex = i > 3 ? -1 : 0;
      });
    }, 2800);
  }

  function init() {
    document.querySelectorAll(".snipe-stack").forEach(cycleSnipes);
    // Static nametags (homepage cards): redraw the text in the nametag pixel font.
    document.querySelectorAll("[data-pixel-text]").forEach(function (node) {
      var text = node.textContent.trim();
      node.setAttribute("aria-label", text);
      node.textContent = "";
      node.appendChild(pixelText(text, +node.dataset.pixelText || 4, node.dataset.pixelColor));
      node.classList.add("is-drawn");
    });
    document.querySelectorAll(".mc-viewer[data-scale]").forEach(function (host) {
      new Viewer(host, {
        scale: +host.dataset.scale, scaleSmall: +host.dataset.scaleSmall || 0,
        name: host.dataset.name, label: host.dataset.label, headOnly: host.dataset.headOnly === "1"
      });
    });
    if (typeof HTMLDialogElement === "function") {
      document.addEventListener("click", function (e) {
        var btn = e.target.closest && e.target.closest("[data-preview],[data-cape]");
        if (!btn) return;
        e.preventDefault();
        openPreview(btn.dataset);
      });
    } else {
      // No dialog support: hide Preview buttons; name cards keep working as links to the Discord.
      document.querySelectorAll("button[data-preview]").forEach(function (b) { b.hidden = true; });
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
