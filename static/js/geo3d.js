import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

export class GeoPriceMap3D {
  constructor(container, onHover) {
    this.container = container;
    this.onHover = onHover;
    this.pickables = [];
    this.raycaster = new THREE.Raycaster();
    this.pointer = new THREE.Vector2();

    try {
      this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    } catch (e) {
      container.innerHTML = '<div style="display:grid;place-items:center;height:100%;color:var(--text-muted)">WebGL unavailable.</div>';
      return;
    }

    const w = container.clientWidth || 640;
    const h = container.clientHeight || 420;
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(45, w / h, 0.1, 200);
    this.camera.position.set(4.5, 4.0, 5.2);
    this.renderer.setSize(w, h);
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    container.prepend(this.renderer.domElement);

    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.scene.add(new THREE.AmbientLight(0xffffff, 0.9));
    this.scene.add(new THREE.GridHelper(7, 14, 0x334155, 0x1e293b));

    this.group = new THREE.Group();
    this.scene.add(this.group);

    this.renderer.domElement.addEventListener('pointermove', (e) => {
      const rect = this.renderer.domElement.getBoundingClientRect();
      this.pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      this.pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      this.raycaster.setFromCamera(this.pointer, this.camera);
      const hits = this.raycaster.intersectObjects(this.pickables, false);
      if (hits.length > 0) this.onHover(hits[0].object.userData.label);
    });

    this.animate();
  }

  renderHomes(items) {
    if (!this.renderer) return;
    const c = new THREE.Color();
    (items || []).slice(0, 700).forEach((h) => {
      const t = Math.min(h.price / 1500000, 1);
      c.setHSL(0.45 - t * 0.4, 0.85, 0.55);
      const mesh = new THREE.Mesh(
        new THREE.BoxGeometry(0.07, Math.max(0.08, h.xyz[1]), 0.07),
        new THREE.MeshBasicMaterial({ color: c })
      );
      mesh.position.set(h.xyz[0], Math.max(0.08, h.xyz[1]) / 2, h.xyz[2]);
      mesh.userData = { label: `$${h.price.toLocaleString()} · ${h.sqft} sqft · Grade ${h.grade} · ${h.beds} bd` };
      this.group.add(mesh);
      this.pickables.push(mesh);
    });
  }

  animate() {
    if (!this.renderer) return;
    requestAnimationFrame(() => this.animate());
    this.controls.update();
    this.renderer.render(this.scene, this.camera);
  }
}
