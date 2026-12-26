/* tw-nd.js: two cords tied in a tangle that loosens, step by step, into a heart (nd-stage.js draws it).
   TWN.mount(el, {loose: 0..1, leaves: n, boxes: n}) -> true; then TWN.loose(el, 0..1), TWN.pull(el, 'left' | 'right').
   The tangle is a picture of the state the page passes in; the same buttons and words are beside it in the page. */
(function () {
  'use strict';
  var TWN = window.TWN = {}, SEG = 260, RAD = 15, R = 0.115;
  function mix(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = Math.max(0, Math.min(1, k)); return k * k * (3 - 2 * k); }

  // one cord as a list of points: side -1 comes in from the left, +1 from the right
  function points(T, side, s, pull) {
    var out = [], tail = 0.34, i, u, k, t, a, w, tx, ty, tz, lx, ly, lz;
    for (i = 0; i <= SEG; i++) {
      u = i / SEG;
      // loose: a tail to the bottom of the heart, then up the far lobe to the dip in the middle
      if (u < tail) {
        k = u / tail;
        lx = side * mix(3.75, 0.0, k); ly = -1.5 + 0.34 * Math.sin(k * Math.PI) * (1 - k * 0.3) - 0.12 * k; lz = side * 0.12 * Math.sin(k * Math.PI);
      } else {
        t = Math.PI * (1 - (u - tail) / (1 - tail));
        lx = -side * 1.62 * Math.pow(Math.sin(t), 3) * 1.12;
        ly = 0.1 * (13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t)) + 0.08;
        lz = side * 0.12 * Math.sin((u - tail) / (1 - tail) * Math.PI * 2);
      }
      // tight: the same tail, then loops through each other around the middle
      a = Math.max(0, u - 0.24) / 0.76; w = smooth(a * 6);
      tx = 1.02 * Math.sin(a * 13.6 + (side < 0 ? 0.4 : 2.3)) * (0.75 + 0.25 * Math.sin(a * 5 + side));
      ty = 0.86 * Math.sin(a * 10.3 + (side < 0 ? 1.9 : 0.2)) * (0.8 + 0.2 * Math.cos(a * 7)) - 0.05;
      tz = 0.52 * Math.cos(a * 17.2 + (side < 0 ? 0 : 1.6));
      k = Math.min(1, u / 0.24);
      tx = mix(side * mix(3.75, 0.95, k), tx, w); ty = mix(-0.75 + 0.62 * k + 0.16 * Math.sin(k * 5 + side), ty, w); tz = mix(0, tz, w);
      k = smooth(s * 1.18 - 0.18 * (1 - u));   // the free ends let go last
      out.push(new T.Vector3(mix(tx, lx, k) + side * pull * 0.55 * Math.pow(1 - u, 4), mix(ty, ly, k), mix(tz, lz, k) + 0.3 * Math.sin(k * Math.PI) * side * Math.sin(u * 7)));
    }
    return out;
  }
  // a three-strand rope along the points (positions only; three.js works out the normals)
  function rope(T, geo, pts) {
    var pos = geo.attributes.position, n = pts.length, t = new T.Vector3(), nn = new T.Vector3(0, 0, 1), b = new T.Vector3(), i, j, a, r, len = 0;
    for (i = 0; i < n; i++) {
      t.subVectors(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]).normalize();
      b.crossVectors(t, nn).normalize(); nn.crossVectors(b, t).normalize();
      if (i) len += pts[i].distanceTo(pts[i - 1]);
      for (j = 0; j <= RAD; j++) {
        a = j / RAD * Math.PI * 2;
        r = R * (0.86 + 0.2 * Math.abs(Math.cos(1.5 * a + len * 7)));
        if (i === 0 || i === n - 1) r *= 0.5;
        pos.setXYZ(i * (RAD + 1) + j, pts[i].x + r * (Math.cos(a) * nn.x + Math.sin(a) * b.x), pts[i].y + r * (Math.cos(a) * nn.y + Math.sin(a) * b.y), pts[i].z + r * (Math.cos(a) * nn.z + Math.sin(a) * b.z));
      }
    }
    pos.needsUpdate = true; geo.computeVertexNormals();
    // close the seam: first and last ring vertex share one normal
    var N = geo.attributes.normal;
    for (i = 0; i < n; i++) {
      a = i * (RAD + 1); j = a + RAD;
      t.set(N.getX(a) + N.getX(j), N.getY(a) + N.getY(j), N.getZ(a) + N.getZ(j)).normalize();
      N.setXYZ(a, t.x, t.y, t.z); N.setXYZ(j, t.x, t.y, t.z);
    }
    geo.computeBoundingSphere();
  }
  function blank(T) {
    var g = new T.BufferGeometry(), idx = [], i, j, a, b;
    g.setAttribute('position', new T.BufferAttribute(new Float32Array((SEG + 1) * (RAD + 1) * 3), 3));
    for (i = 0; i < SEG; i++) for (j = 0; j < RAD; j++) { a = i * (RAD + 1) + j; b = a + RAD + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    g.setIndex(idx);
    return g;
  }
  function giftBox(T, m, k) {
    var g = new T.Group(), sh = new T.Shape(), w = 0.36, q = 0.05;
    sh.moveTo(-w + q, -w); sh.lineTo(w - q, -w); sh.quadraticCurveTo(w, -w, w, -w + q); sh.lineTo(w, w - q); sh.quadraticCurveTo(w, w, w - q, w);
    sh.lineTo(-w + q, w); sh.quadraticCurveTo(-w, w, -w, w - q); sh.lineTo(-w, -w + q); sh.quadraticCurveTo(-w, -w, -w + q, -w);
    function slab(depth, s, y, mat) {
      var e = new T.Mesh(new T.ExtrudeGeometry(sh, { depth: depth, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2 }), mat);
      e.rotation.x = -Math.PI / 2; e.scale.set(s, s, 1); e.position.y = y; e.castShadow = e.receiveShadow = true; g.add(e);
    }
    slab(0.4, 1, 0.02, k % 2 ? m.boxB : m.boxA); slab(0.12, 1.08, 0.46, k % 2 ? m.boxB : m.boxA);
    var band = new T.Mesh(new T.BoxGeometry(0.13, 0.63, 0.83), m.band); band.position.y = 0.31; band.castShadow = true; g.add(band);
    return g;
  }

  TWN.mount = function (el, o) {
    if (!el || !window.ND) return false;
    o = o || {};
    var st = { goal: o.loose || 0, at: o.loose || 0, pullL: 0, pullR: 0, dirty: true }, m = {}, parts = null;
    function tint(ctx) {
      m.a.color.copy(ctx.color('--c-heart', '#e83e8c')); m.b.color.copy(ctx.color('--c-accent', '#6b2fa0'));
      m.leaf.color.copy(ctx.color('--c-good', '#1c7b51')); m.boxA.color.copy(ctx.color('--c-blush', '#f7a8c4')); m.boxB.color.copy(ctx.color('--c-lilac', '#a58ad8'));
      m.band.color.copy(ctx.color('--c-plum', '#7b2a7f'));
    }
    var h = window.ND.stage(el, { fov: 30, camera: [0, 0.5, 11], look: [0, -0.1, 0], build: function (ctx) {
      var T = ctx.THREE, g = new T.Group(), i;
      ctx.renderer.shadowMap.enabled = true; ctx.renderer.shadowMap.type = T.PCFSoftShadowMap;
      ctx.scene.add(new T.HemisphereLight(0xffffff, 0xd9a9c8, 1.55));
      var sun = new T.DirectionalLight(0xfff3ea, 2.6); sun.position.set(-3.5, 6, 5.5); sun.castShadow = true;
      sun.shadow.mapSize.set(ctx.small ? 1024 : 2048, ctx.small ? 1024 : 2048); sun.shadow.radius = 5; sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03;
      var c = sun.shadow.camera; c.left = -5; c.right = 5; c.top = 4; c.bottom = -4; c.near = 1; c.far = 20;
      ctx.scene.add(sun);
      var rim = new T.DirectionalLight(0xffc4e2, 1.1); rim.position.set(4, 2, -4); ctx.scene.add(rim);
      ['a', 'b'].forEach(function (k) { m[k] = new T.MeshPhysicalMaterial({ roughness: 0.62, sheen: 0.6, sheenRoughness: 0.5, sheenColor: new T.Color(0xffffff) }); });
      m.bead = new T.MeshPhysicalMaterial({ color: 0xd7a273, roughness: 0.42, clearcoat: 0.5, clearcoatRoughness: 0.35 });
      m.leaf = new T.MeshStandardMaterial({ roughness: 0.6, side: T.DoubleSide });
      m.boxA = new T.MeshStandardMaterial({ roughness: 0.75 }); m.boxB = m.boxA.clone(); m.band = m.boxA.clone();
      tint(ctx);
      var L = new T.Mesh(blank(T), m.a), Q = new T.Mesh(blank(T), m.b), beads = [];
      [L, Q].forEach(function (x) { x.castShadow = x.receiveShadow = true; g.add(x); });
      for (i = 0; i < 2; i++) {   // the two ends you can pull
        var bead = new T.Mesh(new T.SphereGeometry(0.26, 32, 24), m.bead); bead.scale.set(1.15, 1, 1); bead.castShadow = true;
        bead.userData.side = i ? 'right' : 'left'; beads.push(bead); g.add(bead); ctx.pickables.push(bead);
      }
      L.userData.side = 'left'; Q.userData.side = 'right'; ctx.pickables.push(L, Q);
      var leafShape = new T.Shape(); leafShape.moveTo(0, 0); leafShape.quadraticCurveTo(0.17, 0.16, 0, 0.44); leafShape.quadraticCurveTo(-0.17, 0.16, 0, 0);
      var leafGeo = new T.ShapeGeometry(leafShape, 8), lp = leafGeo.attributes.position;
      for (i = 0; i < lp.count; i++) lp.setZ(i, 0.9 * lp.getX(i) * lp.getX(i) + 0.35 * lp.getY(i) * lp.getY(i));
      leafGeo.computeVertexNormals();
      var leaves = [];
      for (i = 0; i < Math.min(16, o.leaves || 0); i++) { var lf = new T.Mesh(leafGeo, m.leaf); lf.castShadow = true; leaves.push(lf); g.add(lf); }
      var floorY = -2.02;
      var spots = [[-2.35, 0.5, 0.3], [2.45, 0.35, -0.35], [-1.35, 1.0, -0.2], [1.5, 1.05, 0.25], [-3.2, 1.1, 0.1]];
      for (i = 0; i < Math.min(5, o.boxes || 0); i++) { var gb = giftBox(T, m, i); gb.position.set(spots[i][0], floorY, spots[i][1]); gb.rotation.y = spots[i][2]; ctx.scene.add(gb); }
      var floor = new T.Mesh(new T.PlaneGeometry(30, 14), new T.ShadowMaterial({ opacity: 0.2 })); floor.rotation.x = -Math.PI / 2; floor.position.y = floorY; floor.receiveShadow = true;
      ctx.scene.add(floor); ctx.scene.add(g);
      function shape() {
        var s = smooth(st.at), pl = points(T, -1, s, st.pullL), pr = points(T, 1, s, st.pullR);
        rope(T, L.geometry, pl); rope(T, Q.geometry, pr);
        beads[0].position.copy(pl[0]); beads[1].position.copy(pr[0]);
        leaves.forEach(function (lf, n) {
          var src = n % 2 ? pr : pl, at = Math.round(SEG * (0.42 + 0.5 * ((n >> 1) + 0.5) / Math.max(1, Math.ceil(leaves.length / 2)))), p = src[at], q = src[at + 2];
          lf.position.copy(p); lf.position.z += 0.06;
          var ang = Math.atan2(q.y - p.y, q.x - p.x); lf.rotation.set(0.35, 0, ang + (n % 4 < 2 ? 0.2 : -2.6)); lf.scale.setScalar(0.85 + 0.25 * ((n * 7) % 5) / 5);
        });
      }
      shape(); st.dirty = false;
      parts = { ctx: ctx };
      return {
        resize: function (w, hh) {   // the whole width of the cords always fits
          var half = Math.tan(ctx.camera.fov * Math.PI / 360), d = Math.max(4.5 / (half * w / hh), 2.75 / half);
          ctx.camera.position.set(0, 0.075 * d - 0.15, d); ctx.camera.lookAt(0, -0.22, 0);
        },
        frame: function (t, dt) {
          var still = matchMedia('(prefers-reduced-motion: reduce)').matches, d = st.goal - st.at;
          if (Math.abs(d) > 0.0005) { st.at = still ? st.goal : st.at + d * Math.min(1, dt * 2.6); st.dirty = true; } else if (d) { st.at = st.goal; st.dirty = true; }
          ['pullL', 'pullR'].forEach(function (k) { if (st[k]) { st[k] = still || st[k] < 0.004 ? 0 : st[k] * Math.exp(-dt * 3.2); st.dirty = true; } });
          if (st.dirty) { shape(); st.dirty = false; }
          if (!still) { g.rotation.y = Math.sin(t * 0.45) * 0.09; g.rotation.x = Math.sin(t * 0.36 + 1) * 0.025; }
        },
        pick: function (obj) { if (obj.userData.side) el.dispatchEvent(new CustomEvent('tw-pull', { detail: obj.userData.side, bubbles: true })); }
      };
    } });
    var mo = new MutationObserver(function () { if (!el.isConnected) return mo.disconnect(); if (parts) { tint(parts.ctx); h.redraw(); } });
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    var dark = matchMedia('(prefers-color-scheme: dark)');
    if (dark.addEventListener) dark.addEventListener('change', function () { if (parts && el.isConnected) { tint(parts.ctx); h.redraw(); } });
    el.__tw = { st: st, h: h };
    return true;
  };
  TWN.loose = function (el, v) { if (el && el.__tw) { el.__tw.st.goal = v; el.__tw.h.redraw(); } };
  TWN.pull = function (el, side) { if (el && el.__tw) { el.__tw.st[side === 'left' ? 'pullL' : 'pullR'] = 1; el.__tw.st.dirty = true; el.__tw.h.redraw(); } };
})();
