(function () {
  const canvas = document.getElementById("bg-canvas");
  const prefersReducedMotion =
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  let renderer = null;
  let scene = null;
  let camera = null;
  let group = null;
  let meshes = [];
  let animId = null;
  let pointerX = 0;
  let pointerY = 0;
  let baseSpeed = 0.45;
  let fixingBoost = 1;
  let pulseUntil = 0;
  let webglAvailable = false;

  function makeGeometry(shape) {
    if (typeof THREE === "undefined") return null;
    switch (shape) {
      case "hexagon":
        return new THREE.CylinderGeometry(0.9, 0.9, 0.35, 6);
      case "cube":
        return new THREE.BoxGeometry(1.15, 1.15, 1.15);
      case "ring":
        return new THREE.TorusGeometry(0.8, 0.24, 12, 32);
      case "octahedron":
        return new THREE.OctahedronGeometry(0.95);
      case "tetrahedron":
        return new THREE.TetrahedronGeometry(1.0);
      case "node":
        return new THREE.DodecahedronGeometry(0.85);
      case "cylinder":
        return new THREE.CylinderGeometry(0.75, 0.75, 1.1, 16);
      default:
        return new THREE.IcosahedronGeometry(0.95, 0);
    }
  }

  function rebuildMeshes(cfg) {
    if (!webglAvailable || !group) return;
    while (group.children.length > 0) {
      const child = group.children[0];
      group.remove(child);
      if (child.geometry) child.geometry.dispose();
      if (child.material) child.material.dispose();
    }
    meshes = [];

    const isMobile = window.innerWidth < 768;
    const count = isMobile ? 8 : 16;
    baseSpeed = cfg.speed || 0.45;

    for (let i = 0; i < count; i++) {
      const geo = makeGeometry(cfg.shape);
      const color = i % 2 === 0 ? cfg.color1 : cfg.color2;
      const mat = new THREE.MeshStandardMaterial({
        color,
        wireframe: i % 3 === 0,
        transparent: true,
        opacity: i % 3 === 0 ? 0.36 : 0.22,
        roughness: 0.35,
        metalness: 0.45,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(
        (Math.random() - 0.5) * 18,
        (Math.random() - 0.5) * 11,
        (Math.random() - 0.5) * 8 - 2
      );
      const s = 0.45 + Math.random() * 0.75;
      mesh.scale.set(s, s, s);
      mesh.userData = {
        rx: (Math.random() - 0.5) * 0.8,
        ry: (Math.random() - 0.5) * 0.8,
        floatOffset: Math.random() * Math.PI * 2,
        baseY: mesh.position.y,
      };
      group.add(mesh);
      meshes.push(mesh);
    }
  }

  function init() {
    if (!canvas || typeof THREE === "undefined") {
      document.body.classList.add("no-webgl");
      return;
    }
    try {
      renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.setSize(window.innerWidth, window.innerHeight);

      scene = new THREE.Scene();
      camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 100);
      camera.position.z = 11;

      const ambient = new THREE.AmbientLight(0xffffff, 0.75);
      const dir = new THREE.DirectionalLight(0xffffff, 1.1);
      dir.position.set(5, 8, 6);
      scene.add(ambient, dir);

      group = new THREE.Group();
      scene.add(group);
      webglAvailable = true;

      const defaultTheme = window.LANGUAGE_THEMES?.auto?.scene || {
        shape: "icosahedron",
        color1: 0x38bdf8,
        color2: 0x818cf8,
        speed: 0.45,
      };
      rebuildMeshes(defaultTheme);
      renderLoop();
    } catch {
      webglAvailable = false;
      document.body.classList.add("no-webgl");
    }
  }

  let lastTime = performance.now();
  function renderLoop(now = performance.now()) {
    if (!webglAvailable) return;
    if (document.hidden) {
      animId = null;
      return;
    }
    const dt = Math.min((now - lastTime) / 1000, 0.05);
    lastTime = now;

    const pulseActive = now < pulseUntil;
    const speedMult = baseSpeed * fixingBoost * (pulseActive ? 2.4 : 1);

    group.rotation.y += (pointerX * 0.35 - group.rotation.y) * 0.04;
    group.rotation.x += (-pointerY * 0.25 - group.rotation.x) * 0.04;

    const t = now * 0.001;
    for (const m of meshes) {
      m.rotation.x += m.userData.rx * dt * speedMult;
      m.rotation.y += m.userData.ry * dt * speedMult;
      m.position.y = m.userData.baseY + Math.sin(t * 0.9 + m.userData.floatOffset) * 0.35;
    }

    renderer.render(scene, camera);
    if (!prefersReducedMotion) {
      animId = requestAnimationFrame(renderLoop);
    }
  }

  window.addEventListener("pointermove", (e) => {
    pointerX = (e.clientX / window.innerWidth) * 2 - 1;
    pointerY = (e.clientY / window.innerHeight) * 2 - 1;
  });

  window.addEventListener("resize", () => {
    if (!webglAvailable) return;
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });

  document.addEventListener("visibilitychange", () => {
    if (!webglAvailable) return;
    if (!document.hidden && !prefersReducedMotion && animId === null) {
      lastTime = performance.now();
      renderLoop();
    }
  });

  window.SceneController = {
    isWebGLActive: () => webglAvailable,
    setTheme(sceneCfg) {
      if (!webglAvailable || !sceneCfg) return;
      rebuildMeshes(sceneCfg);
      if (prefersReducedMotion) {
        renderer.render(scene, camera);
      }
    },
    setFixing(isFixing) {
      fixingBoost = isFixing ? 2.8 : 1;
    },
    triggerSuccess() {
      pulseUntil = performance.now() + 900;
    },
  };

  init();
})();
