import {
  Suspense,
  useCallback,
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
  type MutableRefObject,
} from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { ContactShadows, Environment, Lightformer } from '@react-three/drei';
import * as THREE from 'three';

/* ---------- Theme: read existing CSS tokens (fallbacks mirror the same token values) ---------- */
const TOKENS = {
  alabaster: ['--color-alabaster', '#fbfbf9'],
  white: ['--color-pure-white', '#ffffff'],
  hairlineStrong: ['--color-hairline-strong', '#c9c6c1'],
  espresso: ['--color-espresso', '#18181b'],
  slate: ['--color-warm-slate', '#52525b'],
  terracotta: ['--color-burnt-terracotta', '#d94e34'],
  tint: ['--color-terracotta-tint', '#ffede9'],
  sand: ['--color-soft-sand', '#f3efea'],
  sage: ['--color-sage-green', '#15803d'],
} as const;
type Palette = Record<keyof typeof TOKENS, string>;

function readPalette(): Palette {
  const css = getComputedStyle(document.documentElement);
  return Object.fromEntries(
    Object.entries(TOKENS).map(([key, [name, fallback]]) => [key, css.getPropertyValue(name).trim() || fallback]),
  ) as Palette;
}

/* ---------- Venue layout ---------- */
const TIERS = [
  { ri: 1.75, ro: 2.5, h: 0.22, per: 4, color: 'white' },
  { ri: 2.6, ro: 3.35, h: 0.42, per: 5, color: 'sand' },
  { ri: 3.45, ro: 4.2, h: 0.62, per: 6, color: 'hairlineStrong' },
] as const;

const AISLE = 0.2; // radians between quadrants
const SEAT_GAP = 0.03; // radians between seat segments
const BEVEL = 0.02;
const BEVEL_T = 0.025;
const HOVER_PLANE_Y = 0.4;
const HOVER_MAX_R = 4.7;

type Seat = { a: number; x: number; z: number; c: number };
type Field = { x: number; z: number; s: number };

/** Annular sector with beveled edges, bottom at y=0, extruded up to `height`. */
function sectorGeometry(ri: number, ro: number, arc: number, height: number) {
  const shape = new THREE.Shape();
  shape.absarc(0, 0, ro, 0, arc, false);
  shape.absarc(0, 0, ri, arc, 0, true);
  shape.closePath();
  const g = new THREE.ExtrudeGeometry(shape, {
    depth: height - 2 * BEVEL_T,
    bevelEnabled: true,
    bevelThickness: BEVEL_T,
    bevelSize: BEVEL,
    bevelOffset: -BEVEL,
    bevelSegments: 2,
    curveSegments: 12,
    steps: 1,
  });
  g.translate(0, 0, BEVEL_T);
  g.rotateX(-Math.PI / 2); // extrusion axis -> up
  return g;
}

/* ---------- Seating tier (one InstancedMesh per tier) ---------- */
function Tier({ index, p, field, reduced }: {
  index: number; p: Palette; field: MutableRefObject<Field>; reduced: boolean;
}) {
  const cfg = TIERS[index];
  const mesh = useRef<THREE.InstancedMesh>(null);

  const { geometry, seats } = useMemo(() => {
    const quad = Math.PI / 2;
    const arc = (quad - AISLE - SEAT_GAP * (cfg.per - 1)) / cfg.per;
    const rm = (cfg.ri + cfg.ro) / 2;
    const list: Seat[] = [];
    for (let q = 0; q < 4; q++) {
      for (let i = 0; i < cfg.per; i++) {
        const a = q * quad + AISLE / 2 + i * (arc + SEAT_GAP);
        const c = a + arc / 2;
        list.push({ a, c, x: rm * Math.cos(c), z: -rm * Math.sin(c) });
      }
    }
    return { geometry: sectorGeometry(cfg.ri, cfg.ro, arc, cfg.h), seats: list };
  }, [cfg]);

  useEffect(() => () => geometry.dispose(), [geometry]);

  const base = useMemo(() => new THREE.Color(p[cfg.color]), [p, cfg]);
  const hot = useMemo(() => new THREE.Color(p.terracotta), [p]);
  const dummy = useMemo(() => new THREE.Object3D(), []);
  const tmp = useMemo(() => new THREE.Color(), []);

  const apply = useCallback((t: number) => {
    const m = mesh.current;
    if (!m) return;
    const { x: hx, z: hz, s } = field.current;
    for (let i = 0; i < seats.length; i++) {
      const seat = seats[i];
      const dx = seat.x - hx;
      const dz = seat.z - hz;
      const d2 = dx * dx + dz * dz;
      const infl = s * Math.exp(-d2 / 1.6);
      const idle = reduced ? 0 : Math.sin(t * 0.9 - seat.c * 3 + cfg.ro) * 0.012;
      const ripple = reduced ? 0 : 0.05 * Math.sin(t * 3.2 - Math.sqrt(d2) * 4);
      dummy.position.set(0, infl * (0.16 + ripple) + idle, 0);
      dummy.rotation.set(0, seat.a, 0);
      dummy.updateMatrix();
      m.setMatrixAt(i, dummy.matrix);
      tmp.copy(base).lerp(hot, Math.min(1, infl * 1.1) * 0.8);
      m.setColorAt(i, tmp);
    }
    m.instanceMatrix.needsUpdate = true;
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
  }, [seats, field, reduced, cfg, dummy, tmp, base, hot]);

  useLayoutEffect(() => { apply(0); }, [apply]);
  useFrame(({ clock }) => { if (!reduced) apply(clock.elapsedTime); });

  return (
    <instancedMesh ref={mesh} args={[geometry, undefined, seats.length]} frustumCulled={false}>
      <meshPhysicalMaterial roughness={0.5} metalness={0.05} clearcoat={0.35} clearcoatRoughness={0.4} />
    </instancedMesh>
  );
}

/* ---------- Plinth, floor, metallic rim, aisle markers ---------- */
function Base({ p }: { p: Palette }) {
  return (
    <group>
      <mesh position={[0, -0.07, 0]}>
        <cylinderGeometry args={[4.62, 4.7, 0.14, 96]} />
        <meshStandardMaterial color={p.espresso} roughness={0.4} metalness={0.6} />
      </mesh>
      <mesh position={[0, 0.015, 0]}>
        <cylinderGeometry args={[4.5, 4.5, 0.03, 96]} />
        <meshStandardMaterial color={p.sand} roughness={0.85} />
      </mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[4.64, 0.045, 16, 128]} />
        <meshStandardMaterial color={p.hairlineStrong} roughness={0.25} metalness={0.9} />
      </mesh>
      {[0, 1, 2, 3].map((k) => {
        const a = (k * Math.PI) / 2;
        return (
          <mesh key={k} position={[4.35 * Math.cos(a), 0.04, -4.35 * Math.sin(a)]} rotation={[0, a, 0]}>
            <boxGeometry args={[0.3, 0.02, 0.09]} />
            <meshStandardMaterial color={p.sage} emissive={p.sage} emissiveIntensity={0.4} roughness={0.5} />
          </mesh>
        );
      })}
    </group>
  );
}

/* ---------- Glowing stage ---------- */
function Stage({ p, reduced }: { p: Palette; reduced: boolean }) {
  const glow = useRef<THREE.MeshStandardMaterial>(null);
  const beam = useRef<THREE.MeshBasicMaterial>(null);
  const light = useRef<THREE.PointLight>(null);

  useFrame(({ clock }) => {
    if (reduced) return;
    const pulse = 0.5 + 0.5 * Math.sin(clock.elapsedTime * 1.6);
    if (glow.current) glow.current.emissiveIntensity = 0.6 + pulse * 0.6;
    if (beam.current) beam.current.opacity = 0.05 + pulse * 0.04;
    if (light.current) light.current.intensity = 8 + pulse * 4;
  });

  return (
    <group>
      <mesh position={[0, 0.08, 0]}>
        <cylinderGeometry args={[1.2, 1.25, 0.16, 64]} />
        <meshStandardMaterial color={p.espresso} roughness={0.32} metalness={0.75} />
      </mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 0.16, 0]}>
        <torusGeometry args={[1.22, 0.03, 16, 96]} />
        <meshStandardMaterial color={p.hairlineStrong} roughness={0.25} metalness={0.9} />
      </mesh>
      <mesh position={[0, 0.17, 0]}>
        <cylinderGeometry args={[1.02, 1.02, 0.02, 64]} />
        <meshStandardMaterial ref={glow} color={p.terracotta} emissive={p.terracotta} emissiveIntensity={1} roughness={0.35} metalness={0.2} />
      </mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 0.185, 0]}>
        <torusGeometry args={[0.62, 0.012, 12, 80]} />
        <meshStandardMaterial color={p.tint} emissive={p.tint} emissiveIntensity={0.8} />
      </mesh>
      <mesh position={[0, 0.19, 0]}>
        <cylinderGeometry args={[0.18, 0.18, 0.02, 40]} />
        <meshStandardMaterial color={p.tint} emissive={p.tint} emissiveIntensity={0.9} />
      </mesh>
      {/* Soft light column up to the halo */}
      <mesh position={[0, 1.08, 0]}>
        <cylinderGeometry args={[1.55, 1.0, 1.8, 64, 1, true]} />
        <meshBasicMaterial ref={beam} color={p.terracotta} transparent opacity={0.07} side={THREE.DoubleSide} depthWrite={false} />
      </mesh>
      <pointLight ref={light} color={p.terracotta} intensity={10} distance={7} decay={2} position={[0, 0.9, 0]} />
    </group>
  );
}

/* ---------- Frosted-glass acoustic halo ---------- */
function Halo({ p, reduced }: { p: Palette; reduced: boolean }) {
  const group = useRef<THREE.Group>(null);
  useFrame(({ clock }, dt) => {
    const g = group.current;
    if (!g || reduced) return;
    g.rotation.y += dt * 0.12;
    g.position.y = 2.05 + Math.sin(clock.elapsedTime * 0.8) * 0.04;
  });
  return (
    <group ref={group} position={[0, 2.05, 0]}>
      <mesh rotation={[Math.PI / 2, 0, 0]} scale={[1, 1, 0.35]}>
        <torusGeometry args={[1.75, 0.2, 24, 128]} />
        <meshPhysicalMaterial
          color={p.white}
          transparent
          opacity={0.5}
          roughness={0.45}
          metalness={0}
          clearcoat={1}
          clearcoatRoughness={0.2}
          depthWrite={false}
        />
      </mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[1.56, 0.012, 12, 128]} />
        <meshStandardMaterial color={p.terracotta} emissive={p.terracotta} emissiveIntensity={0.9} />
      </mesh>
      {Array.from({ length: 12 }, (_, k) => {
        const a = (k * Math.PI * 2) / 12;
        return (
          <mesh key={k} position={[1.75 * Math.cos(a), 0, -1.75 * Math.sin(a)]} rotation={[0, a, 0]}>
            <boxGeometry args={[0.46, 0.16, 0.03]} />
            <meshStandardMaterial color={p.hairlineStrong} roughness={0.35} metalness={0.7} />
          </mesh>
        );
      })}
    </group>
  );
}

/* ---------- Scene ---------- */
function Venue({ p, reduced }: { p: Palette; reduced: boolean }) {
  const { gl, size } = useThree();
  const tilt = useRef<THREE.Group>(null);
  const spin = useRef<THREE.Group>(null);
  const field = useRef<Field>({ x: 0, z: 0, s: 0 });
  const input = useRef({ wx: 0, wy: 0, nx: 0, ny: 0, inside: false, scroll: 0 });

  const tools = useMemo(() => ({
    ray: new THREE.Raycaster(),
    ndc: new THREE.Vector2(),
    inv: new THREE.Matrix4(),
    local: new THREE.Ray(),
    plane: new THREE.Plane(new THREE.Vector3(0, 1, 0), -HOVER_PLANE_Y),
    hit: new THREE.Vector3(),
  }), []);

  useEffect(() => {
    if (reduced) return;
    const el = gl.domElement;
    const inp = input.current;
    const onMove = (e: PointerEvent) => {
      inp.wx = (e.clientX / window.innerWidth) * 2 - 1;
      inp.wy = (e.clientY / window.innerHeight) * 2 - 1;
      const r = el.getBoundingClientRect();
      inp.nx = ((e.clientX - r.left) / r.width) * 2 - 1;
      inp.ny = -((e.clientY - r.top) / r.height) * 2 + 1;
      inp.inside = inp.nx >= -1 && inp.nx <= 1 && inp.ny >= -1 && inp.ny <= 1;
    };
    const onScroll = () => {
      const r = el.getBoundingClientRect();
      inp.scroll = THREE.MathUtils.clamp(-r.top / Math.max(r.height, 1), 0, 1);
    };
    const onLeave = () => { inp.inside = false; };
    window.addEventListener('pointermove', onMove, { passive: true });
    window.addEventListener('scroll', onScroll, { passive: true });
    document.documentElement.addEventListener('pointerleave', onLeave);
    onScroll();
    return () => {
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('scroll', onScroll);
      document.documentElement.removeEventListener('pointerleave', onLeave);
    };
  }, [gl, reduced]);

  useFrame(({ camera }, dt) => {
    if (reduced) return;
    const inp = input.current;
    const t = tilt.current;
    const s = spin.current;
    if (!t || !s) return;

    // Pointer parallax tilt + gentle continuous rotation
    t.rotation.y = THREE.MathUtils.damp(t.rotation.y, -0.12 + inp.wx * 0.28, 4, dt);
    t.rotation.x = THREE.MathUtils.damp(t.rotation.x, 0.04 + inp.wy * 0.1, 4, dt);
    s.rotation.y += dt * 0.07;

    // Scroll-linked camera depth
    camera.position.z = THREE.MathUtils.damp(camera.position.z, 11.6 - inp.scroll * 2.4, 3, dt);
    camera.position.y = THREE.MathUtils.damp(camera.position.y, 5.0 - inp.scroll * 1.5, 3, dt);
    camera.lookAt(0, 0.7, 0);
    camera.updateMatrixWorld();

    // Pointer -> seat plane (in the rotating venue's local space)
    const f = field.current;
    let target = 0;
    if (inp.inside) {
      s.updateWorldMatrix(true, false);
      tools.ndc.set(inp.nx, inp.ny);
      tools.ray.setFromCamera(tools.ndc, camera);
      tools.inv.copy(s.matrixWorld).invert();
      tools.local.copy(tools.ray.ray).applyMatrix4(tools.inv);
      if (tools.local.intersectPlane(tools.plane, tools.hit) && Math.hypot(tools.hit.x, tools.hit.z) < HOVER_MAX_R) {
        f.x = THREE.MathUtils.damp(f.x, tools.hit.x, 10, dt);
        f.z = THREE.MathUtils.damp(f.z, tools.hit.z, 10, dt);
        target = 1;
      }
    }
    f.s = THREE.MathUtils.damp(f.s, target, 6, dt);
  });

  const fit = Math.min(1, size.width / size.height / 1.5) * 0.9;

  return (
    <>
      <ambientLight color={p.alabaster} intensity={0.55} />
      <directionalLight color={p.white} intensity={0.9} position={[3, 6, 5]} />
      <Environment resolution={128} environmentIntensity={0.8}>
        <Lightformer form="rect" intensity={2.2} color={p.white} position={[0, 4, 4]} scale={[9, 3, 1]} />
        <Lightformer form="rect" intensity={1.2} color={p.tint} position={[-5, 1, 2]} rotation-y={Math.PI / 2} scale={[6, 3, 1]} />
        <Lightformer form="ring" intensity={2} color={p.terracotta} position={[4, 2, -4]} scale={4} />
        <Lightformer form="rect" intensity={1} color={p.alabaster} position={[0, -3, 3]} scale={[8, 1.5, 1]} />
      </Environment>

      <group scale={fit} position={[0, -0.35, 0]}>
        <group ref={tilt} rotation={[0.04, -0.12, 0]}>
          <group ref={spin}>
            <Base p={p} />
            <group position={[0, 0.03, 0]}>
              <Stage p={p} reduced={reduced} />
              {TIERS.map((_, i) => (
                <Tier key={i} index={i} p={p} field={field} reduced={reduced} />
              ))}
              <Halo p={p} reduced={reduced} />
            </group>
          </group>
        </group>
        <ContactShadows position={[0, -0.16, 0]} opacity={0.3} scale={12} blur={2.6} far={2} resolution={256} color={p.espresso} />
      </group>
    </>
  );
}

/* ---------- Public component ---------- */
export default function VenueStage3D() {
  const wrap = useRef<HTMLDivElement>(null);
  const [visible, setVisible] = useState(true);
  const palette = useMemo(readPalette, []);
  const reduced = useMemo(() => window.matchMedia('(prefers-reduced-motion: reduce)').matches, []);

  useEffect(() => {
    const node = wrap.current;
    if (!node || !('IntersectionObserver' in window)) return;
    const io = new IntersectionObserver(([entry]) => setVisible(entry.isIntersecting));
    io.observe(node);
    return () => io.disconnect();
  }, []);

  return (
    <div ref={wrap} className="event-hero-3d" aria-hidden="true">
      <Canvas
        flat
        dpr={[1, 2]}
        frameloop={reduced ? 'demand' : visible ? 'always' : 'never'}
        camera={{ position: [0, 5, 11.6], fov: 30 }}
        gl={{ alpha: true, antialias: true, powerPreference: 'high-performance' }}
        onCreated={({ camera }) => camera.lookAt(0, 0.7, 0)}
      >
        <Suspense fallback={null}>
          <Venue p={palette} reduced={reduced} />
        </Suspense>
      </Canvas>
    </div>
  );
}