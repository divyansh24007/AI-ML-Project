import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const K = 70;
const C = 12.5;
const SUB_STEPS = 4;

const coarsePointer = window.matchMedia("(pointer: coarse)").matches;

function createPageEdgeTexture(verticalLines = false) {
  const canvas = document.createElement("canvas");
  canvas.width = 256;
  canvas.height = 256;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#efe7d6";
  ctx.fillRect(0, 0, 256, 256);

  for (let p = 0; p < 256; p += 2) {
    const alpha = 0.05 + ((p * 17) % 13) / 100;
    ctx.fillStyle = `rgba(92, 68, 42, ${alpha.toFixed(3)})`;
    if (verticalLines) {
      ctx.fillRect(p, 0, 1, 256);
    } else {
      ctx.fillRect(0, p, 256, 1);
    }
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeSubTexture(baseTex, box, sheetW, sheetH, maxAniso) {
  const [x, y, w, h] = box;
  const tex = baseTex.clone();
  tex.repeat.set((w - 6) / sheetW, (h - 6) / sheetH);
  tex.offset.set((x + 3) / sheetW, 1 - (y + h - 3) / sheetH);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = maxAniso;
  tex.needsUpdate = true;
  return tex;
}

function runIntroAnimations() {
  const wordmark = document.getElementById("hero-wordmark");
  const nav = document.querySelector(".hero-nav");
  const links = document.getElementById("hero-links");

  if (wordmark && wordmark.animate) {
    wordmark.animate(
      [
        { opacity: 0, transform: "translateX(-50%) translateY(4vh)", filter: "blur(14px)" },
        { opacity: 1, transform: "translateX(-50%) translateY(0)", filter: "blur(0px)" },
      ],
      { duration: 1400, delay: 150, easing: "cubic-bezier(.2,.8,.2,1)", fill: "both" }
    );
  }
  if (nav && nav.animate) {
    nav.animate(
      [
        { opacity: 0, transform: "translateY(-1.2vh)" },
        { opacity: 1, transform: "translateY(0)" },
      ],
      { duration: 900, delay: 700, easing: "cubic-bezier(.2,.8,.2,1)", fill: "both" }
    );
  }
  if (links && links.animate) {
    links.animate(
      [
        { opacity: 0, transform: "translateX(-50%) translateY(1.2vh)" },
        { opacity: 1, transform: "translateX(-50%) translateY(0)" },
      ],
      { duration: 900, delay: 850, easing: "cubic-bezier(.2,.8,.2,1)", fill: "both" }
    );
  }
}

function initCssFallbackHero({ items, sheetW, sheetH, updateHud, onSelectMovie }) {
  const canvas = document.getElementById("hero-canvas");
  const cssStage = document.getElementById("hero-css-stage");
  if (!cssStage) return { setHeroActive() {}, refreshScores: async () => {} };

  if (canvas) canvas.classList.add("is-hidden");
  cssStage.classList.remove("is-hidden");
  cssStage.innerHTML = "";

  const visibleCount = Math.min(items.length, 32);
  const cards = [];

  for (let i = visibleCount - 1; i >= 0; i -= 1) {
    const item = items[i];
    const [x, y, w, h] = item.box;
    const sheetUrl = item.sheet === "A" ? "/assets/posters_sheet_a.webp" : "/assets/posters_sheet_b.webp";
    const bgSizeX = (sheetW / w) * 100;
    const bgSizeY = (sheetH / h) * 100;
    const posX = (x / (sheetW - w)) * 100;
    const posY = (y / (sheetH - h)) * 100;

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "css-poster-card";
    btn.setAttribute("aria-label", item.movie?.title || "Movie poster");
    btn.style.setProperty("--spine", item.spine_color || "#2e4d66");
    btn.style.backgroundImage = `url('${sheetUrl}')`;
    btn.style.backgroundSize = `${bgSizeX.toFixed(4)}% ${bgSizeY.toFixed(4)}%`;
    btn.style.backgroundPosition = `${posX.toFixed(4)}% ${posY.toFixed(4)}%`;

    const rightPct = 2 + i * 3.15;
    const bottomOffset = -18 + i * 7.2;
    const baseScale = Math.max(0.58, 1.0 - i * 0.011);
    btn.style.right = `${rightPct.toFixed(2)}vw`;
    btn.style.bottom = `${bottomOffset.toFixed(1)}px`;
    btn.style.zIndex = String(visibleCount - i);

    const baseTransform = `rotateY(-24deg) scale(${baseScale.toFixed(3)})`;
    btn.dataset.baseTransform = baseTransform;
    btn.dataset.liftTransform = `translateY(-76px) translateZ(44px) rotateY(-18deg) scale(${(baseScale * 1.05).toFixed(3)})`;
    btn.style.transform = `translateY(260px) ${baseTransform}`;

    setTimeout(() => {
      btn.style.transform = baseTransform;
    }, 220 + (visibleCount - i) * 32);

    btn.addEventListener("pointerenter", () => {
      updateHud({ item });
    });
    btn.addEventListener("pointerleave", () => {
      updateHud(null);
    });
    btn.addEventListener("click", () => {
      onSelectMovie(item.movie.movie_id);
    });

    cssStage.appendChild(btn);
    cards.push({ btn, item, slot: i });
  }

  let pointerX = -9999;
  let lastMove = performance.now();
  let active = true;

  cssStage.addEventListener("pointermove", (e) => {
    pointerX = e.clientX;
    lastMove = performance.now();
  });
  cssStage.addEventListener("pointerleave", () => {
    pointerX = -9999;
  });

  function waveTick(nowMs) {
    requestAnimationFrame(waveTick);
    if (!active) return;

    let waveX = pointerX;
    if (coarsePointer || nowMs - lastMove > 3500) {
      const u = (Math.sin((nowMs / 1000) * 0.55) + 1) / 2;
      waveX = window.innerWidth * (0.12 + 0.78 * u);
    }

    const spread = Math.max(window.innerWidth, window.innerHeight) * 0.095;
    for (const c of cards) {
      const rect = c.btn.getBoundingClientRect();
      const cx = rect.left + rect.width * 0.5;
      const dist = cx - waveX;
      const influence = waveX > -1000 ? Math.exp(-(dist * dist) / (spread * spread)) : 0;
      const lift = 82 * influence;
      const z = 44 * influence;
      const scale = Math.max(0.58, 1.0 - c.slot * 0.011) * (1 + 0.04 * influence);
      c.btn.style.transform = `translateY(${(-lift).toFixed(1)}px) translateZ(${z.toFixed(1)}px) rotateY(${(-24 + 5 * influence).toFixed(1)}deg) scale(${scale.toFixed(3)})`;
    }
  }
  setTimeout(() => requestAnimationFrame(waveTick), 1200);

  return {
    setHeroActive(val) {
      active = Boolean(val);
      if (!active) updateHud(null);
    },
    async refreshScores(userId) {
      try {
        const res = await fetch(`/api/v1/posters?user_id=${encodeURIComponent(userId)}`);
        if (!res.ok) return;
        const data = await res.json();
        const bySlot = new Map((data.items || []).map((it) => [it.slot, it]));
        cards.forEach((c) => {
          const updated = bySlot.get(c.slot);
          if (updated) c.item = updated;
        });
      } catch (err) {
        console.warn("Could not refresh hero scores:", err);
      }
    },
  };
}

export async function initHeroScene({ getActiveUserId, initialPosters, onSelectMovie }) {
  const canvas = document.getElementById("hero-canvas");
  const hud = document.getElementById("hero-hover-hud");
  const hudKicker = document.getElementById("hud-kicker");
  const hudTitle = document.getElementById("hud-title");
  const hudCommunity = document.getElementById("hud-community");
  const hudSvd = document.getElementById("hud-svd");

  runIntroAnimations();

  let activeHero = true;

  function updateHud(book) {
    if (!hud) return;
    if (!book || !activeHero) {
      hud.classList.add("is-hidden");
      return;
    }
    const { item } = book;
    const m = item.movie;
    const genres = (m.genres || []).slice(0, 3).join(" · ") || "Catalogue";
    hudKicker.textContent = `${m.year || "—"} · ${genres}`;
    hudTitle.textContent = m.title;
    hudCommunity.textContent = `MovieLens Avg: ★ ${Number(m.community_mean || 0).toFixed(2)} (${m.community_count || 0})`;
    hudSvd.textContent = item.predicted_rating != null
      ? `SVD Est: ★ ${Number(item.predicted_rating).toFixed(2)}`
      : "SVD Est: ★ —";
    hud.classList.remove("is-hidden");
  }

  async function loadPostersMetadata(userId) {
    const res = await fetch(`/api/v1/posters?user_id=${encodeURIComponent(userId)}`);
    if (!res.ok) throw new Error("Failed to load poster manifest");
    return res.json();
  }

  let posterData = initialPosters;
  try {
    if (!posterData) {
      posterData = await loadPostersMetadata(getActiveUserId());
    }
  } catch (err) {
    console.error("Failed to fetch hero posters:", err);
    return { setHeroActive() {}, refreshScores: async () => {} };
  }

  const items = posterData.items || [];
  const sheetW = posterData.sheet_width || 2336;
  const sheetH = posterData.sheet_height || 1744;

  let renderer;
  let sheetA;
  let sheetB;

  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(Math.max(1, window.innerWidth), Math.max(1, window.innerHeight));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    renderer.outputColorSpace = THREE.SRGBColorSpace;

    const texLoader = new THREE.TextureLoader();
    [sheetA, sheetB] = await Promise.all([
      texLoader.loadAsync("/assets/posters_sheet_a.webp"),
      texLoader.loadAsync("/assets/posters_sheet_b.webp"),
    ]);
    sheetA.colorSpace = THREE.SRGBColorSpace;
    sheetB.colorSpace = THREE.SRGBColorSpace;
  } catch (err) {
    console.warn("WebGL 3D renderer/textures unavailable, activating CSS 3D fallback:", err);
    if (renderer) {
      try {
        renderer.dispose();
      } catch (_) {}
    }
    return initCssFallbackHero({ items, sheetW, sheetH, updateHud, onSelectMovie });
  }

  const scene = new THREE.Scene();

  try {
    const pmrem = new THREE.PMREMGenerator(renderer);
    const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = envTex;
    scene.environmentIntensity = 0.55;
  } catch (envErr) {
    console.warn("RoomEnvironment PMREM skipped:", envErr);
  }

  const keyLight = new THREE.DirectionalLight(0xfff3e4, 2.4);
  keyLight.position.set(-4, 6, 6);
  scene.add(keyLight);

  const rimLight = new THREE.DirectionalLight(0xbfd2ff, 1.1);
  rimLight.position.set(6, 3, -4);
  scene.add(rimLight);

  const ambientLight = new THREE.AmbientLight(0xffffff, 0.22);
  scene.add(ambientLight);

  function computeFov() {
    return window.innerWidth <= 760 || window.innerWidth < window.innerHeight ? 40 : 19.5;
  }

  const camera = new THREE.PerspectiveCamera(
    computeFov(),
    Math.max(1, window.innerWidth) / Math.max(1, window.innerHeight),
    0.1,
    100
  );
  camera.position.set(3.6, 2.15, 7.4);
  camera.lookAt(-1.4, 0.05, -0.6);

  const maxAniso = Math.max(1, renderer.capabilities.getMaxAnisotropy());
  const edgeHoriz = createPageEdgeTexture(false);
  const edgeVert = createPageEdgeTexture(true);
  const geometry = new THREE.BoxGeometry(1, 1.5, 0.2);

  const books = [];
  items.forEach((item, i) => {
    const baseSheet = item.sheet === "A" ? sheetA : sheetB;
    const coverTex = makeSubTexture(baseSheet, item.box, sheetW, sheetH, maxAniso);
    const spineCol = new THREE.Color(item.spine_color || "#2e4d66").multiplyScalar(0.62);

    const materials = [
      new THREE.MeshStandardMaterial({ map: edgeHoriz, roughness: 0.9 }),
      new THREE.MeshPhysicalMaterial({ color: spineCol, roughness: 0.55, clearcoat: 0.3 }),
      new THREE.MeshStandardMaterial({ map: edgeVert, roughness: 0.9 }),
      new THREE.MeshStandardMaterial({ map: edgeVert, roughness: 0.9 }),
      new THREE.MeshPhysicalMaterial({
        map: coverTex,
        roughness: 0.42,
        clearcoat: 0.55,
        clearcoatRoughness: 0.35,
      }),
      new THREE.MeshPhysicalMaterial({ color: spineCol, roughness: 0.6 }),
    ];

    const mesh = new THREE.Mesh(geometry, materials);
    mesh.position.y = -3.0;
    mesh.userData = { slot: i, item };

    const group = new THREE.Group();
    group.position.set(1.55 + i * -0.5, -1.12, 0.9 + i * -0.2);
    group.rotation.y = 0.32;
    group.add(mesh);
    scene.add(group);

    books.push({
      index: i,
      group,
      mesh,
      item,
      y: -3.0,
      vy: 0,
      z: 0,
      vz: 0,
    });
  });

  let pointerX = -9999;
  let pointerY = -9999;
  let pointerInside = false;
  let lastPointerMoveMs = performance.now();
  let hoveredBook = null;

  const raycaster = new THREE.Raycaster();
  const ndc = new THREE.Vector2();
  const projVec = new THREE.Vector3();

  function updateRaycast(clientX, clientY) {
    if (!activeHero) return;
    ndc.x = (clientX / Math.max(1, window.innerWidth)) * 2 - 1;
    ndc.y = -(clientY / Math.max(1, window.innerHeight)) * 2 + 1;
    raycaster.setFromCamera(ndc, camera);
    const meshes = books.map((b) => b.mesh);
    const hits = raycaster.intersectObjects(meshes, false);
    if (hits.length > 0) {
      const slot = hits[0].object.userData.slot;
      hoveredBook = books[slot] || null;
      document.body.style.cursor = "pointer";
      updateHud(hoveredBook);
    } else {
      hoveredBook = null;
      document.body.style.cursor = "";
      updateHud(null);
    }
  }

  window.addEventListener("pointermove", (e) => {
    pointerX = e.clientX;
    pointerY = e.clientY;
    pointerInside = true;
    lastPointerMoveMs = performance.now();
    updateRaycast(e.clientX, e.clientY);
  });

  window.addEventListener("pointerleave", () => {
    pointerInside = false;
    hoveredBook = null;
    document.body.style.cursor = "";
    updateHud(null);
  });

  window.addEventListener("blur", () => {
    pointerInside = false;
    hoveredBook = null;
    document.body.style.cursor = "";
    updateHud(null);
  });

  window.addEventListener("click", (e) => {
    if (!activeHero) return;
    if (e.target.closest(".hero-nav, .hero-links, dialog")) return;
    updateRaycast(e.clientX, e.clientY);
    if (hoveredBook) {
      onSelectMovie(hoveredBook.item.movie.movie_id);
    }
  });

  window.addEventListener("resize", () => {
    camera.fov = computeFov();
    camera.aspect = Math.max(1, window.innerWidth) / Math.max(1, window.innerHeight);
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(Math.max(1, window.innerWidth), Math.max(1, window.innerHeight));
  });

  function projectMeshCenter(book) {
    projVec.set(0, 0.1, 0);
    book.mesh.localToWorld(projVec);
    projVec.project(camera);
    return {
      sx: (projVec.x * 0.5 + 0.5) * window.innerWidth,
      sy: (-projVec.y * 0.5 + 0.5) * window.innerHeight,
    };
  }

  let prevMs = performance.now();
  const startMs = prevMs;

  function animate(nowMs) {
    requestAnimationFrame(animate);
    if (!activeHero) {
      prevMs = nowMs;
      return;
    }

    const dt = Math.min(0.05, Math.max(0.001, (nowMs - prevMs) / 1000));
    prevMs = nowMs;
    const elapsed = (nowMs - startMs) / 1000;

    let waveX = pointerX;
    let waveY = pointerY;
    let waveActive = pointerInside;

    if (coarsePointer || nowMs - lastPointerMoveMs > 3500) {
      if (books.length >= 30) {
        const p29 = projectMeshCenter(books[29]);
        const p1 = projectMeshCenter(books[1]);
        const u = (Math.sin(elapsed * 0.45) + 1) / 2;
        waveX = p29.sx + (p1.sx - p29.sx) * u;
        waveY = p29.sy + (p1.sy - p29.sy) * u;
        waveActive = true;
      }
    }

    const spread = Math.max(window.innerWidth, window.innerHeight) * 0.085;
    const spreadSq = spread * spread;
    const stepDt = dt / SUB_STEPS;

    for (let i = 0; i < books.length; i += 1) {
      const b = books[i];
      const introGate = 0.25 + (32 - i) * 0.035;
      let targetY = -3.0;
      let targetZ = 0.0;

      if (elapsed > introGate) {
        let influence = 0;
        if (waveActive) {
          const { sx, sy } = projectMeshCenter(b);
          const dx = sx - waveX;
          const dy = (sy - waveY) * 0.55;
          influence = Math.exp(-(dx * dx + dy * dy) / spreadSq);
        }
        targetY = 0.78 * influence;
        targetZ = targetY * 0.35;
      }

      for (let s = 0; s < SUB_STEPS; s += 1) {
        b.vy += ((targetY - b.y) * K - b.vy * C) * stepDt;
        b.y += b.vy * stepDt;
        b.vz += ((targetZ - b.z) * K - b.vz * C) * stepDt;
        b.z += b.vz * stepDt;
      }

      b.mesh.position.y = b.y;
      b.mesh.position.z = b.z;
      b.mesh.rotation.x = -b.vy * 0.012;
    }

    renderer.render(scene, camera);
  }

  requestAnimationFrame(animate);

  return {
    setHeroActive(val) {
      activeHero = Boolean(val);
      if (!activeHero) {
        document.body.style.cursor = "";
        updateHud(null);
      }
    },
    async refreshScores(userId) {
      try {
        const refreshed = await loadPostersMetadata(userId);
        const bySlot = new Map((refreshed.items || []).map((it) => [it.slot, it]));
        books.forEach((b) => {
          const updated = bySlot.get(b.index);
          if (updated) {
            b.item = updated;
            b.mesh.userData.item = updated;
          }
        });
        if (hoveredBook) updateHud(hoveredBook);
      } catch (err) {
        console.warn("Could not refresh hero scores:", err);
      }
    },
  };
}
