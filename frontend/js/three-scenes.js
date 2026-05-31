/* ═══════════════════════════════════════════════════════════════════
   Three.js 3D Scenes for FraudGuard AI
   - Hero globe with particle network
   - Login shield
   - Floating particles background
   ═══════════════════════════════════════════════════════════════════ */

// ── Hero Globe Scene ────────────────────────────────────────────────
function initHeroGlobe(containerId) {
  const container = document.getElementById(containerId);
  if (!container || !window.THREE) return;

  const width = container.clientWidth;
  const height = container.clientHeight;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, width / height, 0.1, 1000);
  camera.position.z = 4.5;

  const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.appendChild(renderer.domElement);

  // Wireframe globe
  const globeGeo = new THREE.IcosahedronGeometry(1.8, 3);
  const globeMat = new THREE.MeshBasicMaterial({
    color: 0x3b82f6,
    wireframe: true,
    transparent: true,
    opacity: 0.12,
  });
  const globe = new THREE.Mesh(globeGeo, globeMat);
  scene.add(globe);

  // Inner solid globe with glow
  const innerGeo = new THREE.IcosahedronGeometry(1.75, 4);
  const innerMat = new THREE.MeshBasicMaterial({
    color: 0x8b5cf6,
    wireframe: true,
    transparent: true,
    opacity: 0.04,
  });
  const innerGlobe = new THREE.Mesh(innerGeo, innerMat);
  scene.add(innerGlobe);

  // Orbiting ring
  const ringGeo = new THREE.TorusGeometry(2.3, 0.015, 16, 100);
  const ringMat = new THREE.MeshBasicMaterial({
    color: 0x06b6d4,
    transparent: true,
    opacity: 0.25,
  });
  const ring = new THREE.Mesh(ringGeo, ringMat);
  ring.rotation.x = Math.PI / 2.5;
  scene.add(ring);

  // Second ring
  const ring2 = new THREE.Mesh(
    new THREE.TorusGeometry(2.6, 0.01, 16, 100),
    new THREE.MeshBasicMaterial({ color: 0x3b82f6, transparent: true, opacity: 0.15 })
  );
  ring2.rotation.x = Math.PI / 1.8;
  ring2.rotation.y = Math.PI / 4;
  scene.add(ring2);

  // Data points on globe surface
  const dotGeo = new THREE.SphereGeometry(0.025, 8, 8);
  const dots = [];
  for (let i = 0; i < 60; i++) {
    const phi = Math.acos(-1 + (2 * i) / 60);
    const theta = Math.sqrt(60 * Math.PI) * phi;
    const dotMat = new THREE.MeshBasicMaterial({
      color: Math.random() > 0.85 ? 0xef4444 : 0x10b981,
      transparent: true,
      opacity: 0.6 + Math.random() * 0.4,
    });
    const dot = new THREE.Mesh(dotGeo, dotMat);
    dot.position.setFromSphericalCoords(1.82, phi, theta);
    dot.userData = { baseOpacity: dot.material.opacity, phase: Math.random() * Math.PI * 2 };
    scene.add(dot);
    dots.push(dot);
  }

  // Particle field around globe
  const particleCount = 200;
  const positions = new Float32Array(particleCount * 3);
  const colors = new Float32Array(particleCount * 3);
  for (let i = 0; i < particleCount; i++) {
    positions[i * 3] = (Math.random() - 0.5) * 10;
    positions[i * 3 + 1] = (Math.random() - 0.5) * 10;
    positions[i * 3 + 2] = (Math.random() - 0.5) * 8;
    const c = new THREE.Color().setHSL(0.6 + Math.random() * 0.15, 0.8, 0.6);
    colors[i * 3] = c.r;
    colors[i * 3 + 1] = c.g;
    colors[i * 3 + 2] = c.b;
  }
  const particleGeo = new THREE.BufferGeometry();
  particleGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  particleGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  const particleMat = new THREE.PointsMaterial({
    size: 0.02,
    vertexColors: true,
    transparent: true,
    opacity: 0.5,
    blending: THREE.AdditiveBlending,
  });
  const particles = new THREE.Points(particleGeo, particleMat);
  scene.add(particles);

  // Connection lines between nearby dots
  const lineMat = new THREE.LineBasicMaterial({ color: 0x3b82f6, transparent: true, opacity: 0.06 });
  for (let i = 0; i < dots.length; i++) {
    for (let j = i + 1; j < dots.length; j++) {
      if (dots[i].position.distanceTo(dots[j].position) < 1.2) {
        const lineGeo = new THREE.BufferGeometry().setFromPoints([dots[i].position, dots[j].position]);
        scene.add(new THREE.Line(lineGeo, lineMat));
      }
    }
  }

  // Mouse interaction
  let mouseX = 0, mouseY = 0;
  container.addEventListener('mousemove', (e) => {
    const rect = container.getBoundingClientRect();
    mouseX = ((e.clientX - rect.left) / width - 0.5) * 2;
    mouseY = ((e.clientY - rect.top) / height - 0.5) * 2;
  });

  // Animation
  let time = 0;
  function animate() {
    requestAnimationFrame(animate);
    time += 0.005;

    globe.rotation.y += 0.002;
    globe.rotation.x = Math.sin(time) * 0.1;
    innerGlobe.rotation.y -= 0.001;
    innerGlobe.rotation.z += 0.0005;
    ring.rotation.z += 0.003;
    ring2.rotation.z -= 0.002;
    particles.rotation.y += 0.0005;

    // Pulsing dots
    dots.forEach((dot, i) => {
      const pulse = Math.sin(time * 3 + dot.userData.phase) * 0.3 + 0.7;
      dot.material.opacity = dot.userData.baseOpacity * pulse;
      dot.scale.setScalar(0.8 + pulse * 0.4);
    });

    // Subtle mouse follow
    camera.position.x += (mouseX * 0.3 - camera.position.x) * 0.02;
    camera.position.y += (-mouseY * 0.3 - camera.position.y) * 0.02;
    camera.lookAt(scene.position);

    renderer.render(scene, camera);
  }
  animate();

  // Resize
  window.addEventListener('resize', () => {
    const w = container.clientWidth;
    const h = container.clientHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  });
}


// ── Login Shield Scene ──────────────────────────────────────────────
function initLoginShield(containerId) {
  const container = document.getElementById(containerId);
  if (!container || !window.THREE) return;

  const width = container.clientWidth;
  const height = container.clientHeight;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(50, width / height, 0.1, 100);
  camera.position.z = 5;

  const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.appendChild(renderer.domElement);

  // Shield shape from SVG path (approximated with geometry)
  const shieldShape = new THREE.Shape();
  shieldShape.moveTo(0, 1.4);
  shieldShape.bezierCurveTo(0.6, 1.2, 1.0, 0.9, 1.0, 0.3);
  shieldShape.lineTo(1.0, -0.2);
  shieldShape.bezierCurveTo(0.9, -1.0, 0.5, -1.3, 0, -1.6);
  shieldShape.bezierCurveTo(-0.5, -1.3, -0.9, -1.0, -1.0, -0.2);
  shieldShape.lineTo(-1.0, 0.3);
  shieldShape.bezierCurveTo(-1.0, 0.9, -0.6, 1.2, 0, 1.4);

  const extrudeSettings = { depth: 0.15, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 3 };
  const shieldGeo = new THREE.ExtrudeGeometry(shieldShape, extrudeSettings);
  shieldGeo.center();

  // Wireframe shield
  const wireShield = new THREE.Mesh(shieldGeo, new THREE.MeshBasicMaterial({
    color: 0x3b82f6, wireframe: true, transparent: true, opacity: 0.25
  }));
  wireShield.scale.set(1.2, 1.2, 1.2);
  scene.add(wireShield);

  // Solid inner shield
  const solidShield = new THREE.Mesh(shieldGeo, new THREE.MeshBasicMaterial({
    color: 0x8b5cf6, transparent: true, opacity: 0.06
  }));
  solidShield.scale.set(1.15, 1.15, 1.15);
  scene.add(solidShield);

  // Particles
  const pCount = 80;
  const pPositions = new Float32Array(pCount * 3);
  for (let i = 0; i < pCount; i++) {
    pPositions[i * 3] = (Math.random() - 0.5) * 6;
    pPositions[i * 3 + 1] = (Math.random() - 0.5) * 6;
    pPositions[i * 3 + 2] = (Math.random() - 0.5) * 4;
  }
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute('position', new THREE.BufferAttribute(pPositions, 3));
  const pMat = new THREE.PointsMaterial({
    size: 0.03, color: 0x3b82f6, transparent: true, opacity: 0.4,
    blending: THREE.AdditiveBlending
  });
  scene.add(new THREE.Points(pGeo, pMat));

  let time = 0;
  function animate() {
    requestAnimationFrame(animate);
    time += 0.008;
    wireShield.rotation.y = Math.sin(time) * 0.4;
    wireShield.rotation.x = Math.cos(time * 0.7) * 0.15;
    solidShield.rotation.y = Math.sin(time) * 0.4;
    solidShield.rotation.x = Math.cos(time * 0.7) * 0.15;
    renderer.render(scene, camera);
  }
  animate();

  window.addEventListener('resize', () => {
    const w = container.clientWidth;
    const h = container.clientHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  });
}


// ── Floating Particle Background ────────────────────────────────────
function initParticleBackground(containerId) {
  const container = document.getElementById(containerId);
  if (!container || !window.THREE) return;

  const width = container.clientWidth;
  const height = container.clientHeight;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000);
  camera.position.z = 5;

  const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.appendChild(renderer.domElement);

  const particleCount = 120;
  const positions = new Float32Array(particleCount * 3);
  const velocities = [];
  for (let i = 0; i < particleCount; i++) {
    positions[i * 3] = (Math.random() - 0.5) * 12;
    positions[i * 3 + 1] = (Math.random() - 0.5) * 8;
    positions[i * 3 + 2] = (Math.random() - 0.5) * 6;
    velocities.push({
      x: (Math.random() - 0.5) * 0.005,
      y: (Math.random() - 0.5) * 0.005,
      z: (Math.random() - 0.5) * 0.003,
    });
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  const mat = new THREE.PointsMaterial({
    size: 0.03, color: 0x3b82f6, transparent: true, opacity: 0.35,
    blending: THREE.AdditiveBlending,
  });
  const points = new THREE.Points(geo, mat);
  scene.add(points);

  function animate() {
    requestAnimationFrame(animate);
    const pos = geo.attributes.position.array;
    for (let i = 0; i < particleCount; i++) {
      pos[i * 3] += velocities[i].x;
      pos[i * 3 + 1] += velocities[i].y;
      pos[i * 3 + 2] += velocities[i].z;
      if (Math.abs(pos[i * 3]) > 6) velocities[i].x *= -1;
      if (Math.abs(pos[i * 3 + 1]) > 4) velocities[i].y *= -1;
      if (Math.abs(pos[i * 3 + 2]) > 3) velocities[i].z *= -1;
    }
    geo.attributes.position.needsUpdate = true;
    points.rotation.y += 0.0003;
    renderer.render(scene, camera);
  }
  animate();

  window.addEventListener('resize', () => {
    const w = container.clientWidth;
    const h = container.clientHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  });
}


// ── 3D Risk Visualizer (for predict results) ────────────────────────
function initRiskVisualizer(containerId, riskScore) {
  const container = document.getElementById(containerId);
  if (!container || !window.THREE) return;

  // Clear previous
  container.innerHTML = '';

  const width = container.clientWidth;
  const height = container.clientHeight;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(50, width / height, 0.1, 100);
  camera.position.z = 4;

  const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.appendChild(renderer.domElement);

  // Risk determines color and shape behavior
  const riskNorm = riskScore / 100;
  const hue = (1 - riskNorm) * 0.35; // green to red
  const color = new THREE.Color().setHSL(hue, 0.8, 0.5);
  const dangerColor = new THREE.Color(0xef4444);
  const safeColor = new THREE.Color(0x10b981);

  // Central orb
  const orbGeo = new THREE.SphereGeometry(0.6, 32, 32);
  const orbMat = new THREE.MeshBasicMaterial({
    color: color, transparent: true, opacity: 0.15, wireframe: false
  });
  const orb = new THREE.Mesh(orbGeo, orbMat);
  scene.add(orb);

  // Wireframe overlay
  const wireOrb = new THREE.Mesh(
    new THREE.IcosahedronGeometry(0.65, 2),
    new THREE.MeshBasicMaterial({ color: color, wireframe: true, transparent: true, opacity: 0.3 })
  );
  scene.add(wireOrb);

  // Orbiting particles - more chaotic with higher risk
  const orbitCount = Math.floor(30 + riskNorm * 40);
  const orbitParticles = [];
  for (let i = 0; i < orbitCount; i++) {
    const pGeo = new THREE.SphereGeometry(0.02 + Math.random() * 0.02, 8, 8);
    const pColor = riskNorm > 0.7 ? dangerColor : safeColor;
    const pMat = new THREE.MeshBasicMaterial({ color: pColor, transparent: true, opacity: 0.6 });
    const p = new THREE.Mesh(pGeo, pMat);
    const radius = 1.0 + Math.random() * 1.2;
    const speed = (0.005 + Math.random() * 0.01) * (riskNorm > 0.5 ? 2 : 1);
    const offset = Math.random() * Math.PI * 2;
    const tilt = (Math.random() - 0.5) * Math.PI;
    p.userData = { radius, speed, offset, tilt };
    scene.add(p);
    orbitParticles.push(p);
  }

  let time = 0;
  function animate() {
    requestAnimationFrame(animate);
    time += 0.01;

    wireOrb.rotation.x += 0.005;
    wireOrb.rotation.y += 0.008;

    // Pulse orb
    const pulse = 1 + Math.sin(time * 3) * 0.05 * (1 + riskNorm);
    orb.scale.setScalar(pulse);

    // Orbiting particles
    orbitParticles.forEach(p => {
      const { radius, speed, offset, tilt } = p.userData;
      const angle = time * speed * 60 + offset;
      p.position.x = Math.cos(angle) * radius;
      p.position.y = Math.sin(angle) * radius * Math.cos(tilt);
      p.position.z = Math.sin(angle) * radius * Math.sin(tilt) * 0.5;
    });

    renderer.render(scene, camera);
  }
  animate();
}
