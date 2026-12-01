import * as THREE from 'three';
import * as CANNON from 'cannon-es';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import './style.css';

type TierId = 'Super Legendary' | 'Legendary' | 'Epic' | 'Rare' | 'Uncommon' | 'Common';
type TierSpec = { id: TierId; chance: number; color: string; label: string };
type Prize = { name: string; kind: string; symbol: string; tier: TierId; color: string; model?: string; image: string };
type PullPhase = 'idle' | 'press' | 'turn' | 'drop' | 'roll' | 'suspense' | 'open' | 'reveal';

const ZODIAC_TIERS: TierSpec[] = [
  { id: 'Legendary', chance: 2, color: '#ffd929', label: 'Legendary' },
  { id: 'Epic', chance: 5, color: '#bd5cff', label: 'Epic' },
  { id: 'Rare', chance: 13, color: '#55a7ff', label: 'Rare' },
  { id: 'Uncommon', chance: 25, color: '#39e88c', label: 'Uncommon' },
  { id: 'Common', chance: 55, color: '#8994a5', label: 'Common' },
];

const PARALLEL_TIERS: TierSpec[] = [
  { id: 'Super Legendary', chance: 0.8, color: '#ff5ea8', label: 'SUPER LEGENDARY' },
  { id: 'Legendary', chance: 1.2, color: '#ffd929', label: 'Legendary' },
  { id: 'Epic', chance: 5, color: '#bd5cff', label: 'Epic' },
  { id: 'Rare', chance: 13, color: '#55a7ff', label: 'Rare' },
  { id: 'Uncommon', chance: 25, color: '#39e88c', label: 'Uncommon' },
  { id: 'Common', chance: 55, color: '#8994a5', label: 'Common' },
];

const ZODIAC_PRIZES: Prize[] = [
  { name: 'Dragon', kind: 'Year of the Dragon', symbol: '🐉', tier: 'Legendary', color: '#ffd929', image: '/images/12-zodiac/5. ปีมะโรง (Dragon).png' },
  { name: 'Tiger', kind: 'Year of the Tiger', symbol: '🐅', tier: 'Epic', color: '#bd5cff', image: '/images/12-zodiac/3. ปีขาล (Tiger).png' },
  { name: 'Horse', kind: 'Year of the Horse', symbol: '🐎', tier: 'Epic', color: '#bd5cff', image: '/images/12-zodiac/7. ปีมะเมีย (Horse).png' },
  { name: 'Rooster', kind: 'Year of the Rooster', symbol: '🐓', tier: 'Rare', color: '#55a7ff', image: '/images/12-zodiac/10. ปีระกา (Rooster).png' },
  { name: 'Monkey', kind: 'Year of the Monkey', symbol: '🐒', tier: 'Rare', color: '#55a7ff', image: '/images/12-zodiac/9. ปีวอก (Monkey).png' },
  { name: 'Pig', kind: 'Year of the Pig', symbol: '🐖', tier: 'Rare', color: '#55a7ff', image: '/images/12-zodiac/12. ปีกุน (Pig).png' },
  { name: 'Snake', kind: 'Year of the Snake', symbol: '🐍', tier: 'Uncommon', color: '#39e88c', image: '/images/12-zodiac/6. ปีมะเส็ง (Snake).png' },
  { name: 'Goat', kind: 'Year of the Goat', symbol: '🐐', tier: 'Uncommon', color: '#39e88c', image: '/images/12-zodiac/8. ปีมะแม (Goat).png' },
  { name: 'Dog', kind: 'Year of the Dog', symbol: '🐕', tier: 'Uncommon', color: '#39e88c', image: '/images/12-zodiac/11. ปีจอ (Dog).png' },
  { name: 'Rabbit', kind: 'Year of the Rabbit', symbol: '🐇', tier: 'Common', color: '#8994a5', image: '/images/12-zodiac/4. ปีเถาะ (Rabbit).png' },
  { name: 'Rat', kind: 'Year of the Rat', symbol: '🐀', tier: 'Common', color: '#8994a5', image: '/images/12-zodiac/1. ปีชวด (Rat).png' },
  { name: 'Ox', kind: 'Year of the Ox', symbol: '🐂', tier: 'Common', color: '#8994a5', image: '/images/12-zodiac/2. ปีฉลู (Ox).png' },
];

const PARALLEL_PRIZES: Prize[] = [
  { name: '46. Parallel World SL1', kind: '21 Parallel · Secret', symbol: '✦', tier: 'Super Legendary', color: '#ff5ea8', image: '/images/21-parallel/MintingRareSet21.png' },
  { name: '47. Parallel World20', kind: '21 Parallel · Set 20', symbol: '★', tier: 'Legendary', color: '#ffd929', image: '/images/21-parallel/MintingRareSet20.png' },
  { name: '48. Parallel World19', kind: '21 Parallel · Set 19', symbol: '✧', tier: 'Epic', color: '#bd5cff', image: '/images/21-parallel/MintingRareSet19.png' },
  { name: '49. Parallel World18', kind: '21 Parallel · Set 18', symbol: '✧', tier: 'Epic', color: '#bd5cff', image: '/images/21-parallel/MintingRareSet18.png' },
  { name: '50. Parallel World17', kind: '21 Parallel · Set 17', symbol: '◇', tier: 'Rare', color: '#55a7ff', image: '/images/21-parallel/MintingRareSet17.png' },
  { name: '51. Parallel World16', kind: '21 Parallel · Set 16', symbol: '◇', tier: 'Rare', color: '#55a7ff', image: '/images/21-parallel/MintingRareSet16.png' },
  { name: '52. Parallel World15', kind: '21 Parallel · Set 15', symbol: '◇', tier: 'Rare', color: '#55a7ff', image: '/images/21-parallel/MintingRareSet15.png' },
  { name: '53. Parallel World14', kind: '21 Parallel · Set 14', symbol: '◇', tier: 'Rare', color: '#55a7ff', image: '/images/21-parallel/MintingRareSet14.png' },
  { name: '54. Parallel World13', kind: '21 Parallel · Set 13', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/21-parallel/MintingRareSet13.png' },
  { name: '55. Parallel World12', kind: '21 Parallel · Set 12', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/21-parallel/MintingRareSet12.png' },
  { name: '56. Parallel World11', kind: '21 Parallel · Set 11', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/21-parallel/MintingRareSet11.png' },
  { name: '57. Parallel World10', kind: '21 Parallel · Set 10', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/21-parallel/MintingRareSet10.png' },
  { name: '58. Parallel World09', kind: '21 Parallel · Set 09', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/21-parallel/MintingRareSet09.png' },
  { name: '59. Parallel World08', kind: '21 Parallel · Set 08', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/21-parallel/MintingRareSet08.png' },
  { name: '60. Parallel World07', kind: '21 Parallel · Set 07', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/21-parallel/MintingRareSet07.png' },
  { name: '61. Parallel World06', kind: '21 Parallel · Set 06', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/21-parallel/MintingRareSet06.png' },
  { name: '62. Parallel World05', kind: '21 Parallel · Set 05', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/21-parallel/MintingRareSet05.png' },
  { name: '63. Parallel World04', kind: '21 Parallel · Set 04', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/21-parallel/MintingRareSet04.png' },
  { name: '64. Parallel World03', kind: '21 Parallel · Set 03', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/21-parallel/MintingRareSet03.png' },
  { name: '65. Parallel World02', kind: '21 Parallel · Set 02', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/21-parallel/MintingRareSet02.png' },
  { name: '66. Parallel World01', kind: '21 Parallel · Set 01', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/21-parallel/MintingRareSet01.png' },
];

const KINGDOM_PRIZES: Prize[] = [
  { name: '13. Flash13', kind: '13 Kingdom · Flash13', symbol: '✦', tier: 'Legendary', color: '#ffd929', image: '/images/13-kingdom/Flash13.jpg' },
  { name: '14. Flash12', kind: '13 Kingdom · Flash12', symbol: '✧', tier: 'Epic', color: '#bd5cff', image: '/images/13-kingdom/Flash12.jpg' },
  { name: '15. Flash11', kind: '13 Kingdom · Flash11', symbol: '✧', tier: 'Epic', color: '#bd5cff', image: '/images/13-kingdom/Flash11.jpg' },
  { name: '16. Flash10', kind: '13 Kingdom · Flash10', symbol: '◇', tier: 'Rare', color: '#55a7ff', image: '/images/13-kingdom/Flash10.jpg' },
  { name: '17. Flash09', kind: '13 Kingdom · Flash09', symbol: '◇', tier: 'Rare', color: '#55a7ff', image: '/images/13-kingdom/Flash09.jpg' },
  { name: '18. Flash08', kind: '13 Kingdom · Flash08', symbol: '◇', tier: 'Rare', color: '#55a7ff', image: '/images/13-kingdom/Flash08.jpg' },
  { name: '19. Flash07', kind: '13 Kingdom · Flash07', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/13-kingdom/Flash07.jpg' },
  { name: '20. Flash06', kind: '13 Kingdom · Flash06', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/13-kingdom/Flash06.jpg' },
  { name: '21. Flash05', kind: '13 Kingdom · Flash05', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/13-kingdom/Flash05.jpg' },
  { name: '22. Flash04', kind: '13 Kingdom · Flash04', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/13-kingdom/Flash04.jpg' },
  { name: '23. Flash03', kind: '13 Kingdom · Flash03', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/13-kingdom/Flash03.jpg' },
  { name: '24. Flash02', kind: '13 Kingdom · Flash02', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/13-kingdom/Flash02.jpg' },
  { name: '25. Flash01', kind: '13 Kingdom · Flash01', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/13-kingdom/Flash01.jpg' },
];

const COSMIC_PRIZES: Prize[] = [
  { name: '26. Mature Solar System', kind: '20 Cosmic · Set 26', symbol: '★', tier: 'Legendary', color: '#ffd929', image: '/images/20-cosmic/5.png' },
  { name: '27. River of Stars', kind: '20 Cosmic · Set 27', symbol: '✧', tier: 'Epic', color: '#bd5cff', image: '/images/20-cosmic/19.png' },
  { name: '28. Globular Cluster', kind: '20 Cosmic · Set 28', symbol: '✧', tier: 'Epic', color: '#bd5cff', image: '/images/20-cosmic/11.png' },
  { name: '29. Galactic Cataclysm', kind: '20 Cosmic · Set 29', symbol: '◇', tier: 'Rare', color: '#55a7ff', image: '/images/20-cosmic/17.png' },
  { name: '30. Rainbow Galaxy', kind: '20 Cosmic · Set 30', symbol: '◇', tier: 'Rare', color: '#55a7ff', image: '/images/20-cosmic/16.png' },
  { name: '31. Hand of the Cosmos', kind: '20 Cosmic · Set 31', symbol: '◇', tier: 'Rare', color: '#55a7ff', image: '/images/20-cosmic/15.png' },
  { name: '32. Pillars of Creation', kind: '20 Cosmic · Set 32', symbol: '◇', tier: 'Rare', color: '#55a7ff', image: '/images/20-cosmic/14.png' },
  { name: '33. Galactic Geode', kind: '20 Cosmic · Set 33', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/20-cosmic/13.png' },
  { name: '34. Cosmic Egg', kind: '20 Cosmic · Set 34', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/20-cosmic/12.png' },
  { name: '35. Aura Rainbow Bridge', kind: '20 Cosmic · Set 35', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/20-cosmic/18.png' },
  { name: '36. Wormhole', kind: '20 Cosmic · Set 36', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/20-cosmic/10.png' },
  { name: '37. Dark Nebula', kind: '20 Cosmic · Set 37', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/20-cosmic/9.png' },
  { name: '38. Stellar Wind Bubble', kind: '20 Cosmic · Set 38', symbol: '◈', tier: 'Uncommon', color: '#39e88c', image: '/images/20-cosmic/8.png' },
  { name: '39. Galactic Collision', kind: '20 Cosmic · Set 39', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/20-cosmic/7.png' },
  { name: '40. Supernova Remnant', kind: '20 Cosmic · Set 40', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/20-cosmic/6.png' },
  { name: '41. Cosmic Beacon', kind: '20 Cosmic · Set 41', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/20-cosmic/20.png' },
  { name: '42. Protoplanetary Disk', kind: '20 Cosmic · Set 42', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/20-cosmic/4.png' },
  { name: '43. Stellar Nursery', kind: '20 Cosmic · Set 43', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/20-cosmic/3.png' },
  { name: '44. Spiral Galaxy', kind: '20 Cosmic · Set 44', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/20-cosmic/2.png' },
  { name: '45. Supernova', kind: '20 Cosmic · Set 45', symbol: '•', tier: 'Common', color: '#8994a5', image: '/images/20-cosmic/1.png' },
];

function getActiveTiers(): TierSpec[] {
  return isRocketMachine ? PARALLEL_TIERS : ZODIAC_TIERS;
}
function getActivePrizes(): Prize[] {
  if (isRocketMachine) return PARALLEL_PRIZES;
  if (activeMachineId === 'lantern') return KINGDOM_PRIZES;
  if (activeMachineId === 'crystal') return COSMIC_PRIZES;
  return ZODIAC_PRIZES;
}
const TIERS = ZODIAC_TIERS;

const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const canvas = document.querySelector<HTMLCanvasElement>('#scene')!;
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.65));
renderer.setSize(window.innerWidth, window.innerHeight, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.92;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2('#0a2021', 0.026);
// Reflections give the lacquer, brass and capsule shells a coherent studio environment.
const environmentGenerator = new THREE.PMREMGenerator(renderer);
const reflectionRoom = new RoomEnvironment();
scene.environment = environmentGenerator.fromScene(reflectionRoom, 0.04).texture;
reflectionRoom.dispose();
environmentGenerator.dispose();
const camera = new THREE.PerspectiveCamera(35, window.innerWidth / window.innerHeight, 0.1, 60);
const idleCameraPosition = new THREE.Vector3(0.15, 2.35, 12.4);
const idleLookAt = new THREE.Vector3(0.05, 1.82, 0);
function syncIdleCamera(isRocket = isRocketMachine) {
  idleCameraPosition.set(0.15, isRocket ? 2.50 : 2.35, isRocket ? 11.8 : 12.2);
  idleLookAt.set(0.05, isRocket ? 2.28 : 1.92, 0);
  if (phase === 'idle') {
    camera.position.copy(idleCameraPosition);
    camera.lookAt(idleLookAt);
  }
}
camera.position.copy(idleCameraPosition);
camera.lookAt(idleLookAt);

scene.add(new THREE.HemisphereLight('#d1c4a6', '#102628', 1.15));
const keyLight = new THREE.DirectionalLight('#ffe3b8', 2.65);
keyLight.position.set(-4.8, 7.6, 5.2);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(1024, 1024);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 24;
keyLight.shadow.camera.left = -5.6;
keyLight.shadow.camera.right = 5.6;
keyLight.shadow.camera.top = 7.2;
keyLight.shadow.camera.bottom = -2.4;
keyLight.shadow.bias = -0.0008;
scene.add(keyLight);
const fillLight = new THREE.PointLight('#8dcbb0', 9, 15, 2);
fillLight.position.set(3.5, 2.3, 3.1);
scene.add(fillLight);
const pinkLight = new THREE.PointLight('#ffb16a', 8, 12, 2);
pinkLight.position.set(-3.5, 1.7, -1.8);
scene.add(pinkLight);
const revealLight = new THREE.PointLight('#ffe5a1', 0, 8, 1.6);
revealLight.position.set(0.25, -0.15, 3.0);
scene.add(revealLight);

function makeRadialTexture(core: string, rim: string) {
  const source = document.createElement('canvas');
  source.width = source.height = 128;
  const context = source.getContext('2d')!;
  const gradient = context.createRadialGradient(64, 64, 1, 64, 64, 64);
  gradient.addColorStop(0, core);
  gradient.addColorStop(0.12, 'rgba(255,231,185,.74)');
  gradient.addColorStop(0.38, rim);
  gradient.addColorStop(1, 'rgba(255,170,80,0)');
  context.fillStyle = gradient;
  context.fillRect(0, 0, 128, 128);
  const texture = new THREE.CanvasTexture(source);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

const auraTexture = makeRadialTexture('rgba(255,255,255,.8)', 'rgba(238,153,70,.3)');
function makeGroundTexture(stops: [number, string][]) {
  const source = document.createElement('canvas'); source.width = source.height = 128;
  const ctx = source.getContext('2d')!;
  const gradient = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  stops.forEach(([offset, color]) => gradient.addColorStop(offset, color));
  ctx.fillStyle = gradient; ctx.fillRect(0, 0, 128, 128);
  const texture = new THREE.CanvasTexture(source); texture.colorSpace = THREE.SRGBColorSpace; return texture;
}
const shadowTexture = makeGroundTexture([[0, 'rgba(0,0,0,.9)'], [.38, 'rgba(0,0,0,.58)'], [1, 'rgba(0,0,0,0)']]);
const groundGlowTexture = makeGroundTexture([[0, 'rgba(255,225,153,.8)'], [.2, 'rgba(255,162,67,.4)'], [1, 'rgba(255,130,40,0)']]);
const makeAura = (color: string, opacity: number, size: number) => {
  const material = new THREE.SpriteMaterial({ map: auraTexture, color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
  const sprite = new THREE.Sprite(material);
  sprite.scale.set(size, size, 1);
  return sprite;
};
const machineAura = makeAura('#edaa62', 0.16, 4.6);
machineAura.position.set(0, 1.2, -1.05);
scene.add(machineAura);
const globeAura = makeAura('#91cbbb', 0.13, 3.0);
globeAura.position.set(0, 2.1, -0.8);
scene.add(globeAura);
const capsuleAura = makeAura('#ffe2a0', 0, 1.4);
const contactShadow = new THREE.Mesh(
  new THREE.PlaneGeometry(3.3, 2.25),
  new THREE.MeshBasicMaterial({ map: shadowTexture, transparent: true, opacity: 0.68, depthWrite: false, toneMapped: false }),
);
contactShadow.rotation.x = -Math.PI / 2;
contactShadow.position.set(0, 0.025, 0.05);
contactShadow.renderOrder = -1;
scene.add(contactShadow);
const capsuleShadow = new THREE.Mesh(new THREE.PlaneGeometry(0.65, 0.5), new THREE.MeshBasicMaterial({map: shadowTexture, transparent:true, opacity:0, depthWrite:false, toneMapped:false}));
capsuleShadow.rotation.x = -Math.PI / 2; capsuleShadow.position.y = 0.03; scene.add(capsuleShadow);
const floorGlow = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 2.4), new THREE.MeshBasicMaterial({map: groundGlowTexture, transparent:true, opacity:0, blending:THREE.AdditiveBlending, depthWrite:false, toneMapped:false}));
floorGlow.rotation.x = -Math.PI / 2; floorGlow.position.set(0,0.035,1.75); scene.add(floorGlow);

const mat = (color: string, roughness = 0.38, metalness = 0, extra: THREE.MeshStandardMaterialParameters = {}) =>
  new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra });
const gold = mat('#d3a85d', 0.24, 0.83);
const darkGold = mat('#65472d', 0.32, 0.77);
const enamel = mat('#a94331', 0.3, 0.45);
const cream = mat('#ead5ae', 0.3, 0.18);
const deepTeal = mat('#123b39', 0.26, 0.54);
const glass = new THREE.MeshPhysicalMaterial({ color: '#d8ebe0', metalness: 0.12, roughness: 0.08, transmission: 0.48, transparent: true, opacity: 0.3, thickness: 0.18, ior: 1.18, clearcoat: 1, side: THREE.DoubleSide, depthWrite: false });

const machine = new THREE.Group();
machine.position.set(-0.02, 0, 0);
scene.add(machine);

function addMesh<T extends THREE.BufferGeometry>(geometry: T, material: THREE.Material, parent: THREE.Object3D, position: [number, number, number], scale?: [number, number, number]) {
  const mesh = new THREE.Mesh(geometry, material);
  mesh.position.set(...position);
  if (scale) mesh.scale.set(...scale);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

function capsuleGroup(radius: number, topColor: string, lowerColor: string) {
  const group = new THREE.Group();
  const top = addMesh(new THREE.SphereGeometry(radius, 28, 18, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: topColor, roughness: 0.18, metalness: 0.14, clearcoat: 1, clearcoatRoughness: 0.08 }), group, [0, radius * 0.24, 0]);
  const bottom = addMesh(new THREE.SphereGeometry(radius, 28, 18, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: lowerColor, roughness: 0.21, metalness: 0.16, clearcoat: 0.8 }), group, [0, -radius * 0.24, 0]);
  const seam = addMesh(new THREE.TorusGeometry(radius * 0.985, radius * 0.045, 8, 40), gold, group, [0, 0, 0]);
  seam.rotation.x = Math.PI / 2;
  const inner = addMesh(new THREE.SphereGeometry(radius * 0.1, 12, 8), mat('#fff2cf', 0.15, 0, { emissive: '#f5d796', emissiveIntensity: 0.3 }), group, [0, 0, radius * 0.75]);
  inner.visible = false;
  group.userData = { top, bottom, seam, inner, radius };
  return group;
}

// Brass plinth, lacquered body, dial, and glass globe.
addMesh(new THREE.CylinderGeometry(1.13, 1.22, 0.24, 64, 1), gold, machine, [0, -0.83, 0]);
addMesh(new THREE.CylinderGeometry(1.2, 1.06, 0.2, 64, 1), darkGold, machine, [0, -0.99, 0]);
addMesh(new THREE.CylinderGeometry(1.02, 1.09, 1.52, 64, 1), enamel, machine, [0, -0.06, 0]);
addMesh(new THREE.CylinderGeometry(1.055, 1.12, 0.11, 64), cream, machine, [0, 0.66, 0]);
addMesh(new THREE.CylinderGeometry(1.01, 1.06, 0.085, 64), gold, machine, [0, 0.71, 0]);
addMesh(new THREE.TorusGeometry(1.08, 0.033, 10, 64), gold, machine, [0, 0.44, 0]);
const domeCenter = 1.91;
const domeRadius = 1.18;
const globe = addMesh(new THREE.SphereGeometry(domeRadius, 64, 40, 0, Math.PI * 2, 0, Math.PI / 2), glass, machine, [0, domeCenter, 0]);
globe.scale.y = 1.04;
addMesh(new THREE.TorusGeometry(domeRadius * 0.99, 0.055, 12, 64), gold, machine, [0, domeCenter + 0.025, 0]);
addMesh(new THREE.SphereGeometry(0.08, 20, 16), gold, machine, [0, domeCenter + domeRadius + 0.02, 0]);

// Small capsules inside the globe.
const capsuleColors = ['#d71922', '#008e79', '#f4a51e', '#7436b4', '#ee4778', '#096dc4', '#e34d1e'];
for (let i = 0; i < 17; i++) {
  const r = 0.17 + Math.random() * 0.035;
  const ball = capsuleGroup(r, capsuleColors[i % capsuleColors.length], i % 2 ? '#ead5ae' : '#f0be78');
  const angle = i * 2.399;
  const distance = 0.18 + (i % 4) * 0.19;
  ball.position.set(Math.cos(angle) * distance, 1.08 + (i % 4) * 0.3, Math.sin(angle) * distance * 0.72);
  ball.rotation.z = (i % 3) * 0.13;
  machine.add(ball);
}

// The front panel, glass prize window, and dispenser mouth.
addMesh(new THREE.BoxGeometry(0.76, 0.35, 0.11), deepTeal, machine, [0, 0.22, 0.99]);
const dial = addMesh(new THREE.CylinderGeometry(0.27, 0.27, 0.15, 48), darkGold, machine, [0.55, -0.18, 0.9]);
dial.rotation.x = Math.PI / 2;
const dialFace = addMesh(new THREE.CylinderGeometry(0.18, 0.18, 0.16, 48), gold, machine, [0.55, -0.18, 0.995]);
dialFace.rotation.x = Math.PI / 2;
const leverPivot = new THREE.Group();
leverPivot.position.set(0.55, -0.18, 1.03);
machine.add(leverPivot);
const leverArm = addMesh(new THREE.CylinderGeometry(0.045, 0.045, 0.66, 18), gold, leverPivot, [0.28, 0, 0.02]);
leverArm.rotation.z = Math.PI / 2;
addMesh(new THREE.SphereGeometry(0.12, 22, 18), cream, leverPivot, [0.61, 0, 0.02]);
addMesh(new THREE.BoxGeometry(0.58, 0.58, 0.18), darkGold, machine, [0, -0.53, 0.98]);
addMesh(new THREE.BoxGeometry(0.45, 0.41, 0.07), mat('#071617', 0.18, 0, { emissive: '#071617' }), machine, [0, -0.52, 1.085]);
const chuteLight = new THREE.PointLight('#ffd48b', 0.5, 2.7, 2);
chuteLight.position.set(0, -0.4, 1.35);
machine.add(chuteLight);

// Circular lacquer display platform and distant moon.
const floor = addMesh(new THREE.CircleGeometry(4.2, 96), mat('#0c2927', 0.36, 0.32), scene, [0, -1.16, -0.2]);
floor.rotation.x = -Math.PI / 2;
const platform = addMesh(new THREE.CylinderGeometry(2.5, 2.7, 0.11, 96), deepTeal, scene, [0, -1.06, 0]);
const platformRing = addMesh(new THREE.TorusGeometry(2.58, 0.021, 8, 96), gold, scene, [0, -1.0, 0]);
platformRing.rotation.x = Math.PI / 2;
function createMetallicCrescentMoon() {
  const moonGroup = new THREE.Group();
  moonGroup.position.set(4.15, 3.85, -6.2);

  // Brushed steel plate texture with panel seams and rivets.
  const texCanvas = document.createElement('canvas');
  texCanvas.width = texCanvas.height = 256;
  const ctx = texCanvas.getContext('2d')!;
  const grad = ctx.createLinearGradient(0, 0, 256, 256);
  grad.addColorStop(0, '#c6cfd8');
  grad.addColorStop(0.55, '#a2acb7');
  grad.addColorStop(1, '#798390');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 256, 256);
  ctx.strokeStyle = 'rgba(255,255,255,0.12)';
  for (let i = 0; i < 160; i++) {
    ctx.beginPath();
    const y = (i * 19) % 256;
    ctx.moveTo((i * 43) % 256, y);
    ctx.lineTo(((i * 43) % 256) + 28, y + (i % 3) - 1);
    ctx.stroke();
  }
  ctx.strokeStyle = 'rgba(32,38,46,0.58)';
  ctx.lineWidth = 2;
  for (let s = 32; s < 256; s += 56) {
    ctx.beginPath(); ctx.moveTo(0, s); ctx.lineTo(256, s); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(s, 0); ctx.lineTo(s, 256); ctx.stroke();
    ctx.fillStyle = 'rgba(42,48,56,0.72)';
    for (let r = 10; r < 256; r += 22) {
      ctx.beginPath(); ctx.arc(r, s - 6, 1.8, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(s + 6, r, 1.8, 0, Math.PI * 2); ctx.fill();
    }
  }
  const plateTex = new THREE.CanvasTexture(texCanvas);
  plateTex.wrapS = plateTex.wrapT = THREE.RepeatWrapping;
  plateTex.repeat.set(1.6, 1.6);
  plateTex.colorSpace = THREE.SRGBColorSpace;

  const steelMat = mat('#d6dee8', 0.34, 0.78, { map: plateTex, bumpMap: plateTex, bumpScale: 0.03, emissive: '#3e3722', emissiveIntensity: 0.24 });
  const craterMat = mat('#3e4652', 0.48, 0.72, { emissive: '#1e1b12', emissiveIntensity: 0.14 });

  // Analytic outer/inner circle intersection keeps crescent tips crisp and symmetric.
  const rOut = 0.92;
  const rIn = 0.72;
  const offset = 0.42;
  const xi = (offset * offset + rOut * rOut - rIn * rIn) / (2 * offset);
  const yi = Math.sqrt(Math.max(0.01, rOut * rOut - xi * xi));
  const aOut = Math.atan2(yi, xi);
  const aIn = Math.atan2(yi, xi - offset);
  const crescentShape = new THREE.Shape();
  crescentShape.absarc(0, 0, rOut, aOut, Math.PI * 2 - aOut, false);
  crescentShape.absarc(offset, 0, rIn, -aIn + Math.PI * 2, aIn, true);
  crescentShape.closePath();

  const bodyGroup = new THREE.Group();
  bodyGroup.rotation.set(0.14, -0.26, 0.46);
  const crescentGeo = new THREE.ExtrudeGeometry(crescentShape, {
    depth: 0.04,
    bevelEnabled: true,
    bevelThickness: 0.17,
    bevelSize: 0.05,
    bevelSegments: 10,
    curveSegments: 52,
  });
  crescentGeo.translate(0, 0, -0.02);
  addMesh(crescentGeo, steelMat, bodyGroup, [0, 0, 0]);

  // 3D crater rims and dark recessed bowls placed strictly along the crescent midline.
  const craters: [number, number][] = [
    [1.82, 0.045],
    [2.22, 0.082],
    [2.60, 0.125],
    [3.02, 0.088],
    [3.42, 0.135],
    [3.88, 0.078],
    [4.26, 0.102],
    [4.58, 0.048],
  ];
  craters.forEach(([theta, desiredRadius]) => {
    const sinT = Math.sin(theta);
    const rInner = offset * Math.cos(theta) + Math.sqrt(Math.max(0.01, rIn * rIn - (offset * sinT) ** 2));
    const rMid = (rOut + rInner) * 0.5;
    const radius = Math.min(desiredRadius, (rOut - rInner) * 0.36);
    const cx = rMid * Math.cos(theta);
    const cy = rMid * sinT;
    const bezel = addMesh(new THREE.TorusGeometry(radius, radius * 0.22, 10, 24), steelMat, bodyGroup, [cx, cy, 0.188]);
    bezel.scale.z = 0.65;
    addMesh(new THREE.CircleGeometry(radius * 0.88, 22), craterMat, bodyGroup, [cx, cy, 0.182]);
  });

  // Yellow lunar halo and inner corona centered behind the solid crescent belly.
  const outerMoonAura = makeAura('#ffd24a', 0.48, 5.8);
  outerMoonAura.material.fog = false;
  outerMoonAura.position.set(-0.34, -0.05, -0.28);
  const innerMoonAura = makeAura('#fff09a', 0.56, 3.5);
  innerMoonAura.material.fog = false;
  innerMoonAura.position.set(-0.34, -0.05, -0.18);
  moonGroup.add(outerMoonAura, innerMoonAura, bodyGroup);
  moonGroup.userData = { outerMoonAura, innerMoonAura, bodyGroup };
  scene.add(moonGroup);
  return moonGroup;
}
const moon = createMetallicCrescentMoon();
const moonGlow = new THREE.PointLight('#ffd85c', 24, 13, 2);
moonGlow.position.copy(moon.position).add(new THREE.Vector3(0, 0, 1.4));
scene.add(moonGlow);

// A deep star field covers both idle framing and the tracked space launch trajectory.
const starPositions: number[] = [];
for (let i = 0; i < 750; i++) starPositions.push(THREE.MathUtils.lerp(-25, 65, Math.random()), THREE.MathUtils.lerp(-6, 45, Math.random()), THREE.MathUtils.lerp(-42, 18, Math.random()));
const starGeometry = new THREE.BufferGeometry();
starGeometry.setAttribute('position', new THREE.Float32BufferAttribute(starPositions, 3));
const stars = new THREE.Points(starGeometry, new THREE.PointsMaterial({ color: '#f4deb2', size: 0.042, transparent: true, opacity: 0.85, sizeAttenuation: true }));
scene.add(stars);

// Load the Blender-authored glTF asset; the procedural scene remains as a network fallback.
let modelRoot: THREE.Group | undefined;
let originalModelRoot: THREE.Group | undefined;
let machineNode: THREE.Object3D | undefined;
let dropCapsuleRoot: THREE.Object3D | undefined;
let mixer: THREE.AnimationMixer | undefined;
let pullAction: THREE.AnimationAction | undefined;
let modelRewards: THREE.Object3D[] = [];
let modelReady = false;
let variantReady = false;
let originalMixer: THREE.AnimationMixer | undefined;
let originalPullAction: THREE.AnimationAction | undefined;
let originalRewards: THREE.Object3D[] = [];
let activeVariantRoot: THREE.Group | undefined;
let rocketLaunchRoot: THREE.Group | undefined;
let rocketFlamePivot: THREE.Group | undefined;
let rocketSourceMeshes: THREE.Object3D[] = [];
let rocketSourceFlames: THREE.Object3D[] = [];
let isRocketMachine = false;
let isCosmicMachine = false;
let isKingdomMachine = false;
let variantRequest = 0;
let activeMachineId = 'sakura';
const cosmicCardBurst = document.querySelector<HTMLElement>('#cosmic-card-burst')!;
let cosmicRoot: THREE.Group | undefined;
let cosmicPlanetBody: THREE.Mesh | undefined;
let cosmicGalaxyDisk: THREE.Group | undefined;
let cosmicMeteor: THREE.Group | undefined;
let cosmicMeteorFlame: THREE.Group | undefined;
let cosmicMeteorLight: THREE.PointLight | undefined;
let cosmicShockwave: THREE.Mesh | undefined;
let cosmicShockwaveElapsed = 0;
let cosmicShockwaveActive = false;

function ensureCosmicScene() {
  if (cosmicRoot) return cosmicRoot;
  cosmicRoot = new THREE.Group();
  cosmicRoot.position.set(0.08, 2.08, 0);

  // Equirectangular Milky Way planet texture: deep cosmic navy with luminous spiral bands & nebula clouds.
  const texCanvas = document.createElement('canvas');
  texCanvas.width = 512;
  texCanvas.height = 256;
  const ctx = texCanvas.getContext('2d')!;
  const bg = ctx.createLinearGradient(0, 0, 0, 256);
  bg.addColorStop(0, '#070c22');
  bg.addColorStop(0.5, '#111a48');
  bg.addColorStop(1, '#070c22');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, 512, 256);

  // Milky Way luminous diagonal bands wrapping smoothly around the sphere.
  for (let b = 0; b < 5; b++) {
    ctx.save();
    ctx.beginPath();
    for (let x = 0; x <= 512; x += 8) {
      const wave = 128 + Math.sin((x / 512) * Math.PI * 2 + b * 0.9) * 34 + (b - 2) * 14;
      if (x === 0) ctx.moveTo(x, wave);
      else ctx.lineTo(x, wave);
    }
    ctx.lineWidth = 28 - b * 3;
    ctx.strokeStyle = b % 2 === 0 ? 'rgba(130, 178, 255, 0.24)' : 'rgba(205, 138, 255, 0.20)';
    ctx.filter = 'blur(8px)';
    ctx.stroke();
    ctx.restore();
  }
  ctx.filter = 'none';
  const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  for (let i = 0; i < 650; i++) {
    const x = hash(i + 1) * 512;
    const spread = (hash(i + 701) - 0.5) * 96 + (hash(i + 1409) - 0.5) * 64;
    const bandY = 128 + Math.sin((x / 512) * Math.PI * 2) * 32 + spread;
    const size = hash(i + 2111) > 0.9 ? 1.8 : 0.9;
    ctx.fillStyle = i % 5 === 0 ? 'rgba(255, 232, 182, 0.9)' : i % 3 === 0 ? 'rgba(148, 214, 255, 0.85)' : 'rgba(255, 255, 255, 0.72)';
    ctx.beginPath();
    ctx.arc(x, THREE.MathUtils.clamp(bandY, 8, 248), size, 0, Math.PI * 2);
    ctx.fill();
  }
  const planetTex = new THREE.CanvasTexture(texCanvas);
  planetTex.wrapS = THREE.RepeatWrapping;
  planetTex.colorSpace = THREE.SRGBColorSpace;

  cosmicPlanetBody = addMesh(
    new THREE.SphereGeometry(1.16, 64, 48),
    mat('#cadcff', 0.34, 0.14, { map: planetTex, emissiveMap: planetTex, emissive: '#94b8ff', emissiveIntensity: 0.72 }),
    cosmicRoot,
    [0, 0, 0],
  );
  addMesh(
    new THREE.SphereGeometry(1.24, 48, 32),
    new THREE.MeshBasicMaterial({ color: '#78b4ff', transparent: true, opacity: 0.2, blending: THREE.AdditiveBlending, side: THREE.BackSide, depthWrite: false }),
    cosmicRoot,
    [0, 0, 0],
  );

  const planetHaloOuter = makeAura('#729bff', 0.44, 5.4);
  planetHaloOuter.material.fog = false;
  planetHaloOuter.position.set(0, 0, -0.35);
  const planetHaloCore = makeAura('#ffdca8', 0.26, 3.2);
  planetHaloCore.material.fog = false;
  planetHaloCore.position.set(0, 0, -0.2);
  cosmicRoot.add(planetHaloOuter, planetHaloCore);

  // Tilted swirling Milky Way spiral disk (star arms + nebula band + orbiting moonlets).
  cosmicGalaxyDisk = new THREE.Group();
  cosmicGalaxyDisk.rotation.set(0.36, 0.12, -0.26);
  const armCount = 1200;
  const armPos = new Float32Array(armCount * 3);
  const armCol = new Float32Array(armCount * 3);
  const cInner = new THREE.Color('#fff0cc');
  const cMid = new THREE.Color('#7cd0ff');
  const cOuter = new THREE.Color('#c582ff');
  for (let i = 0; i < armCount; i++) {
    const t = Math.random();
    const radius = 1.42 + t * 2.15;
    const armAngle = (i % 3) * ((Math.PI * 2) / 3);
    const spiral = armAngle + radius * 1.65 + (Math.random() - 0.5) * (0.48 + t * 0.42);
    armPos[i * 3] = Math.cos(spiral) * radius;
    armPos[i * 3 + 1] = (Math.random() - 0.5) * (0.14 * (1 - t * 0.55));
    armPos[i * 3 + 2] = Math.sin(spiral) * radius;
    const col = cInner.clone().lerp(t < 0.5 ? cMid : cOuter, t);
    armCol[i * 3] = col.r;
    armCol[i * 3 + 1] = col.g;
    armCol[i * 3 + 2] = col.b;
  }
  const armGeo = new THREE.BufferGeometry();
  armGeo.setAttribute('position', new THREE.BufferAttribute(armPos, 3));
  armGeo.setAttribute('color', new THREE.BufferAttribute(armCol, 3));
  const armPoints = new THREE.Points(armGeo, new THREE.PointsMaterial({ size: 0.056, vertexColors: true, transparent: true, opacity: 0.94, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  cosmicGalaxyDisk.add(armPoints);

  const ringMesh = new THREE.Mesh(
    new THREE.RingGeometry(1.38, 3.3, 64),
    new THREE.MeshBasicMaterial({ map: groundGlowTexture, color: '#8ab8ff', transparent: true, opacity: 0.24, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false }),
  );
  ringMesh.rotation.x = Math.PI / 2;
  cosmicGalaxyDisk.add(ringMesh);

  for (let m = 0; m < 6; m++) {
    const angle = (m / 6) * Math.PI * 2;
    const dist = 1.65 + (m % 3) * 0.48;
    addMesh(
      new THREE.DodecahedronGeometry(0.055 + (m % 2) * 0.03, 0),
      mat(m % 2 === 0 ? '#7e8fb8' : '#b89ad9', 0.55, 0.3, { emissive: '#202b4d', emissiveIntensity: 0.35 }),
      cosmicGalaxyDisk,
      [Math.cos(angle) * dist, ((m % 3) - 1) * 0.06, Math.sin(angle) * dist],
    );
  }
  cosmicRoot.add(cosmicGalaxyDisk);

  // Giant fiery meteor & expanding impact shockwave ring (lives directly in scene so plunge direction stays world-locked).
  cosmicMeteor = new THREE.Group();
  cosmicMeteor.visible = false;
  const rockGeo = new THREE.IcosahedronGeometry(0.54, 2);
  const posAttr = rockGeo.attributes.position as THREE.BufferAttribute;
  const v = new THREE.Vector3();
  for (let i = 0; i < posAttr.count; i++) {
    v.fromBufferAttribute(posAttr, i);
    const n = 1 + 0.16 * Math.sin(v.x * 7.2 + v.y * 5.4) * Math.cos(v.z * 6.8);
    v.multiplyScalar(n);
    posAttr.setXYZ(i, v.x, v.y, v.z);
  }
  rockGeo.computeVertexNormals();
  addMesh(rockGeo, mat('#2d1e1b', 0.72, 0.2, { emissive: '#ff4f14', emissiveIntensity: 0.9 }), cosmicMeteor, [0, 0, 0]);

  // Smooth elliptical teardrop flame plume texture (fades to 0 at nose, tail tip, and edges).
  const flameCanvas = document.createElement('canvas');
  flameCanvas.width = 128;
  flameCanvas.height = 256;
  const fCtx = flameCanvas.getContext('2d')!;
  fCtx.clearRect(0, 0, 128, 256);
  const tailGrad = fCtx.createLinearGradient(0, 256, 0, 0);
  tailGrad.addColorStop(0.0, 'rgba(255, 245, 210, 0)');
  tailGrad.addColorStop(0.14, 'rgba(255, 246, 200, 0.92)');
  tailGrad.addColorStop(0.32, 'rgba(255, 178, 58, 0.86)');
  tailGrad.addColorStop(0.60, 'rgba(255, 86, 20, 0.48)');
  tailGrad.addColorStop(0.84, 'rgba(165, 28, 8, 0.14)');
  tailGrad.addColorStop(1.0, 'rgba(60, 5, 0, 0)');
  fCtx.fillStyle = tailGrad;
  fCtx.fillRect(0, 0, 128, 256);
  for (let i = 0; i < 48; i++) {
    const sx = 24 + ((i * 29) % 80);
    const sy = 26 + ((i * 47) % 190);
    const rx = 5 + (i % 8);
    const ry = 24 + (i % 30);
    const streak = fCtx.createRadialGradient(sx, sy, 1, sx, sy, ry);
    streak.addColorStop(0, i % 3 === 0 ? 'rgba(255, 244, 188, 0.5)' : 'rgba(255, 118, 36, 0.36)');
    streak.addColorStop(1, 'rgba(255, 80, 10, 0)');
    fCtx.save();
    fCtx.translate(sx, sy);
    fCtx.scale(rx / ry, 1);
    fCtx.fillStyle = streak;
    fCtx.beginPath();
    fCtx.arc(0, 0, ry, 0, Math.PI * 2);
    fCtx.fill();
    fCtx.restore();
  }
  const cosmicFlameTexture = new THREE.CanvasTexture(flameCanvas);
  cosmicFlameTexture.wrapS = THREE.RepeatWrapping;
  cosmicFlameTexture.wrapT = THREE.ClampToEdgeWrapping;
  cosmicFlameTexture.colorSpace = THREE.SRGBColorSpace;

  // Tapered teardrop bow-shock Lathe profile wrapping cleanly behind the meteor rock (no flat edges).
  const plumePts = [
    new THREE.Vector2(0.02, -0.55),
    new THREE.Vector2(0.40, -0.42),
    new THREE.Vector2(0.62, -0.08),
    new THREE.Vector2(0.56, 0.55),
    new THREE.Vector2(0.36, 1.85),
    new THREE.Vector2(0.16, 3.2),
    new THREE.Vector2(0.02, 4.4),
  ];
  cosmicMeteorFlame = new THREE.Group();
  const outerLathe = new THREE.Mesh(
    new THREE.LatheGeometry(plumePts, 36),
    new THREE.MeshBasicMaterial({ map: cosmicFlameTexture, color: '#ff6a1a', transparent: true, opacity: 0.44, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthWrite: false, fog: false }),
  );
  const innerLathe = new THREE.Mesh(
    new THREE.LatheGeometry(plumePts.map(p => new THREE.Vector2(p.x * 0.72, p.y * 0.74)), 28),
    new THREE.MeshBasicMaterial({ map: cosmicFlameTexture, color: '#ffd984', transparent: true, opacity: 0.54, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthWrite: false, fog: false }),
  );
  cosmicMeteorFlame.add(outerLathe, innerLathe);

  // Staggered billowing fireball aura sprites along the wake (always smooth circular glow).
  const wakeGlows: [number, string, number, number][] = [
    [0.05, '#ffe8a8', 0.82, 2.3],
    [0.65, '#ff9838', 0.68, 1.9],
    [1.45, '#ff5e1a', 0.50, 1.45],
    [2.35, '#d63210', 0.34, 1.05],
  ];
  wakeGlows.forEach(([yOff, col, op, sz]) => {
    const sp = makeAura(col, op, sz);
    sp.material.fog = false;
    sp.position.set(0, yOff, 0);
    cosmicMeteorFlame!.add(sp);
  });

  const emberCount = 46;
  const emberPos = new Float32Array(emberCount * 3);
  for (let e = 0; e < emberCount; e++) {
    const a = e * 2.399;
    const h = 0.25 + (e / emberCount) * 4.9;
    const spread = 0.14 + (e / emberCount) * 0.65;
    emberPos[e * 3] = Math.cos(a) * spread;
    emberPos[e * 3 + 1] = h;
    emberPos[e * 3 + 2] = Math.sin(a) * spread;
  }
  const emberGeo = new THREE.BufferGeometry();
  emberGeo.setAttribute('position', new THREE.BufferAttribute(emberPos, 3));
  cosmicMeteorFlame.add(new THREE.Points(emberGeo, new THREE.PointsMaterial({ color: '#ffd37c', size: 0.095, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })));

  const bowShock = makeAura('#fff4cc', 0.86, 2.1);
  bowShock.material.fog = false;
  const meteorGlowSprite = makeAura('#ff7e29', 0.72, 3.6);
  meteorGlowSprite.material.fog = false;
  cosmicMeteorLight = new THREE.PointLight('#ff7e29', 22, 13, 1.8);
  cosmicMeteor.add(cosmicMeteorFlame, bowShock, meteorGlowSprite, cosmicMeteorLight);
  scene.add(cosmicMeteor);

  cosmicShockwave = new THREE.Mesh(
    new THREE.TorusGeometry(0.55, 0.06, 12, 56),
    new THREE.MeshBasicMaterial({ color: '#8ac6ff', transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }),
  );
  cosmicShockwave.visible = false;
  scene.add(cosmicShockwave);

  return cosmicRoot;
}

let kingdomRoot: THREE.Group | undefined;
let kingdomTierRings: THREE.Mesh[] = [];
let kingdomCoreBeam: THREE.Mesh | undefined;
let kingdomCrown: THREE.Mesh | undefined;
let kingdomHaloGroup: THREE.Group | undefined;
let kingdomBeaconLight: THREE.PointLight | undefined;
let kingdomTargetFloor = 13;
let kingdomLastLitFloor = 0;
let kingdomCrownColor = '#ffd929';

function resetKingdomSpire() {
  kingdomLastLitFloor = 0;
  kingdomTierRings.forEach((tierMesh, idx) => {
    const m = tierMesh.material as THREE.MeshStandardMaterial;
    const isTop = idx >= 10;
    const isMid = idx >= 5 && idx < 10;
    m.emissive.set(isTop ? '#2a6898' : isMid ? '#584118' : '#261c10');
    m.emissiveIntensity = isTop ? 0.34 : isMid ? 0.22 : 0.14;
  });
  if (kingdomCoreBeam) {
    kingdomCoreBeam.scale.set(1, 0.06, 1);
    (kingdomCoreBeam.material as THREE.MeshBasicMaterial).opacity = 0.22;
  }
  if (kingdomCrown) {
    (kingdomCrown.material as THREE.MeshStandardMaterial).emissive.set('#ffba42');
    (kingdomCrown.material as THREE.MeshStandardMaterial).emissiveIntensity = 0.45;
    kingdomCrown.scale.setScalar(1);
  }
  if (kingdomBeaconLight) {
    kingdomBeaconLight.intensity = 5;
    kingdomBeaconLight.position.set(0, 1.4, 0.8);
  }
}

function ensureKingdomScene() {
  if (kingdomRoot) return kingdomRoot;
  kingdomRoot = new THREE.Group();
  kingdomRoot.position.set(0.05, 0.28, 0);
  kingdomTierRings = [];

  // Carved basalt stone & engraved gold rune texture for realistic monolith masonry.
  const stoneCanvas = document.createElement('canvas');
  stoneCanvas.width = stoneCanvas.height = 256;
  const sCtx = stoneCanvas.getContext('2d')!;
  sCtx.fillStyle = '#8b959e';
  sCtx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 420; i++) {
    const px = (i * 73) % 256;
    const py = (i * 139) % 256;
    sCtx.fillStyle = i % 2 === 0 ? 'rgba(255,255,255,0.08)' : 'rgba(12,18,24,0.14)';
    sCtx.fillRect(px, py, 2 + (i % 5), 1 + (i % 3));
  }
  sCtx.strokeStyle = 'rgba(18,24,30,0.45)';
  sCtx.lineWidth = 2;
  for (let y = 32; y < 256; y += 64) {
    sCtx.beginPath(); sCtx.moveTo(0, y); sCtx.lineTo(256, y); sCtx.stroke();
    for (let x = ((y / 64) % 2) * 32; x < 256; x += 64) {
      sCtx.beginPath(); sCtx.moveTo(x, y); sCtx.lineTo(x, y + 64); sCtx.stroke();
    }
  }
  sCtx.strokeStyle = 'rgba(235,194,108,0.34)';
  sCtx.lineWidth = 1.5;
  for (let x = 20; x < 256; x += 44) {
    sCtx.strokeRect(x, 96, 16, 48);
  }
  const stoneTex = new THREE.CanvasTexture(stoneCanvas);
  stoneTex.wrapS = stoneTex.wrapT = THREE.RepeatWrapping;
  stoneTex.repeat.set(2, 1);
  stoneTex.colorSpace = THREE.SRGBColorSpace;

  // Sanctuary courtyard stone mandala floor catching directional cast shadows.
  const floorCanvas = document.createElement('canvas');
  floorCanvas.width = floorCanvas.height = 256;
  const flCtx = floorCanvas.getContext('2d')!;
  const flGrad = flCtx.createRadialGradient(128, 128, 18, 128, 128, 128);
  flGrad.addColorStop(0, '#2a343d');
  flGrad.addColorStop(0.55, '#1b242c');
  flGrad.addColorStop(1, '#0c1218');
  flCtx.fillStyle = flGrad;
  flCtx.fillRect(0, 0, 256, 256);
  flCtx.strokeStyle = 'rgba(218,179,102,0.28)';
  flCtx.lineWidth = 2;
  [44, 76, 108].forEach(r => { flCtx.beginPath(); flCtx.arc(128, 128, r, 0, Math.PI * 2); flCtx.stroke(); });
  for (let a = 0; a < 8; a++) {
    const ang = (a / 8) * Math.PI * 2;
    flCtx.beginPath();
    flCtx.moveTo(128 + Math.cos(ang) * 44, 128 + Math.sin(ang) * 44);
    flCtx.lineTo(128 + Math.cos(ang) * 116, 128 + Math.sin(ang) * 116);
    flCtx.stroke();
  }
  const courtyardTex = new THREE.CanvasTexture(floorCanvas);
  courtyardTex.colorSpace = THREE.SRGBColorSpace;
  addMesh(
    new THREE.CylinderGeometry(4.9, 5.1, 0.16, 48),
    mat('#263038', 0.78, 0.18, { map: courtyardTex, bumpMap: stoneTex, bumpScale: 0.02 }),
    kingdomRoot,
    [0, -0.08, 0],
  );

  // Perimeter ancient temple columns, architraves & flickering warm torchlight braziers.
  const pillarMat = mat('#2c3640', 0.74, 0.2, { map: stoneTex, bumpMap: stoneTex, bumpScale: 0.03 });
  const pillarSpecs: [number, number, number, boolean][] = [
    [-3.15, -1.45, 2.55, true],
    [-2.05, -2.85, 3.05, false],
    [-0.75, -3.55, 3.35, false],
    [0.75, -3.55, 3.35, false],
    [2.05, -2.85, 3.05, false],
    [3.15, -1.45, 2.55, true],
  ];
  pillarSpecs.forEach(([px, pz, h, hasTorch]) => {
    addMesh(new THREE.CylinderGeometry(0.24, 0.29, h, 8), pillarMat, kingdomRoot!, [px, h * 0.5, pz]);
    addMesh(new THREE.BoxGeometry(0.68, 0.18, 0.68), pillarMat, kingdomRoot!, [px, h + 0.08, pz]);
    if (hasTorch) {
      addMesh(new THREE.CylinderGeometry(0.22, 0.12, 0.16, 8), darkGold, kingdomRoot!, [px, h + 0.24, pz]);
      const torchFlame = makeAura('#ffad4c', 0.85, 1.35);
      torchFlame.material.fog = false;
      torchFlame.position.set(px, h + 0.42, pz);
      const torchLight = new THREE.PointLight('#ff9d3b', 9, 8.5, 2);
      torchLight.position.set(px, h + 0.55, pz + 0.35);
      kingdomRoot!.add(torchFlame, torchLight);
    }
  });
  addMesh(new THREE.BoxGeometry(2.1, 0.24, 0.54), pillarMat, kingdomRoot, [0, 3.52, -3.55]);

  // Floating golden sanctuary dust motes.
  const moteCount = 56;
  const motePos = new Float32Array(moteCount * 3);
  for (let m = 0; m < moteCount; m++) {
    const a = m * 2.399;
    const rad = 1.2 + (m % 9) * 0.34;
    motePos[m * 3] = Math.cos(a) * rad;
    motePos[m * 3 + 1] = 0.45 + ((m * 0.23) % 3.6);
    motePos[m * 3 + 2] = Math.sin(a) * rad * 0.85 - 0.5;
  }
  const moteGeo = new THREE.BufferGeometry();
  moteGeo.setAttribute('position', new THREE.BufferAttribute(motePos, 3));
  kingdomRoot.add(new THREE.Points(moteGeo, new THREE.PointsMaterial({ color: '#ffd984', size: 0.048, transparent: true, opacity: 0.72, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })));

  // 8-sided imperial obsidian altar plinth with inlaid brass trim.
  addMesh(new THREE.CylinderGeometry(1.52, 1.72, 0.22, 8), mat('#1b262e', 0.52, 0.5, { map: stoneTex, bumpMap: stoneTex, bumpScale: 0.025 }), kingdomRoot, [0, 0.11, 0]);
  addMesh(new THREE.CylinderGeometry(1.18, 1.36, 0.18, 8), mat('#24333d', 0.44, 0.56, { map: stoneTex, bumpMap: stoneTex, bumpScale: 0.02 }), kingdomRoot, [0, 0.30, 0]);
  const altarTrim = addMesh(new THREE.TorusGeometry(1.38, 0.028, 10, 8), gold, kingdomRoot, [0, 0.23, 0]);
  altarTrim.rotation.x = Math.PI / 2;
  altarTrim.rotation.z = Math.PI / 8;

  const baseAura = makeAura('#f0b85a', 0.42, 4.4);
  baseAura.material.fog = false;
  baseAura.position.set(0, 0.55, -0.35);
  kingdomRoot.add(baseAura);

  // 13 stacked octagonal monolith civilization tiers (carved basalt -> gilded marble -> sapphire crystal).
  for (let i = 0; i < 13; i++) {
    const progress = i / 12;
    const radius = lerp(0.84, 0.24, Math.pow(progress, 0.85));
    const height = 0.21;
    const y = 0.52 + i * 0.245;
    const baseColor = i >= 10 ? '#6cd4ff' : i >= 5 ? '#a38b62' : '#404e58';
    const tierMat = mat(baseColor, i >= 10 ? 0.18 : 0.52, i >= 10 ? 0.38 : 0.62, {
      map: i < 10 ? stoneTex : undefined,
      bumpMap: stoneTex,
      bumpScale: i >= 10 ? 0.012 : 0.032,
      emissive: i >= 10 ? '#2a6898' : i >= 5 ? '#584118' : '#261c10',
      emissiveIntensity: i >= 10 ? 0.34 : i >= 5 ? 0.22 : 0.14,
    });
    const ringMesh = addMesh(new THREE.CylinderGeometry(radius * 0.92, radius, height, 8), tierMat, kingdomRoot, [0, y, 0]);
    ringMesh.rotation.y = (i % 2) * (Math.PI / 8);
    kingdomTierRings.push(ringMesh);
    if (i === 4 || i === 9 || i === 12) {
      const collar = addMesh(new THREE.TorusGeometry(radius * 1.03, 0.018, 8, 24), gold, kingdomRoot, [0, y + 0.11, 0]);
      collar.rotation.x = Math.PI / 2;
    }
  }

  // Central rising golden light conduit core inside the 13-tier monolith.
  const beamGeo = new THREE.CylinderGeometry(0.11, 0.18, 3.25, 16, 1, true);
  beamGeo.translate(0, 1.625, 0);
  kingdomCoreBeam = new THREE.Mesh(
    beamGeo,
    new THREE.MeshBasicMaterial({ color: '#ffe69a', transparent: true, opacity: 0.22, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthWrite: false, fog: false }),
  );
  kingdomCoreBeam.position.set(0, 0.44, 0);
  kingdomCoreBeam.scale.set(1, 0.06, 1);
  kingdomRoot.add(kingdomCoreBeam);

  // Royal Crystal Crown Apex floating at Floor 13.
  kingdomCrown = addMesh(
    new THREE.OctahedronGeometry(0.28, 0),
    mat('#ffe69a', 0.12, 0.45, { emissive: '#ffba42', emissiveIntensity: 0.45 }),
    kingdomRoot,
    [0, 3.92, 0],
    [0.85, 1.35, 0.85],
  );
  const crownAura = makeAura('#ffd970', 0.56, 2.4);
  crownAura.material.fog = false;
  crownAura.position.set(0, 3.92, -0.1);
  kingdomRoot.add(crownAura);

  // Floating runic halos & orbiting guardian crystals around the monolith spire.
  kingdomHaloGroup = new THREE.Group();
  [1.35, 2.45].forEach((hy, idx) => {
    const halo = addMesh(new THREE.TorusGeometry(1.18 - idx * 0.34, 0.018, 8, 48), gold, kingdomHaloGroup!, [0, hy, 0]);
    halo.rotation.x = Math.PI / 2 + (idx === 0 ? 0.14 : -0.18);
    for (let s = 0; s < 3; s++) {
      const ang = (s / 3) * Math.PI * 2 + idx;
      const r = 1.25 - idx * 0.34;
      addMesh(
        new THREE.OctahedronGeometry(0.065, 0),
        mat('#8ce4ff', 0.15, 0.3, { emissive: '#3898d8', emissiveIntensity: 0.6 }),
        kingdomHaloGroup!,
        [Math.cos(ang) * r, hy, Math.sin(ang) * r],
        [0.8, 1.4, 0.8],
      );
    }
  });
  kingdomRoot.add(kingdomHaloGroup);

  kingdomBeaconLight = new THREE.PointLight('#ffd27a', 5, 11, 1.8);
  kingdomBeaconLight.position.set(0, 1.4, 0.8);
  kingdomRoot.add(kingdomBeaconLight);
  resetKingdomSpire();
  return kingdomRoot;
}
const capsuleWorld = new CANNON.World({ gravity: new CANNON.Vec3(0, -7, 0) });
capsuleWorld.defaultContactMaterial.friction = 0.32;
capsuleWorld.defaultContactMaterial.restitution = 0.15;
const globeFloor = new CANNON.Body({ mass: 0, shape: new CANNON.Plane(), position: new CANNON.Vec3(0, 1.82, 0) });
globeFloor.quaternion.setFromEuler(-Math.PI / 2, 0, 0);
capsuleWorld.addBody(globeFloor);
const simulatedCapsules: { body: CANNON.Body; visual: THREE.Group }[] = [];
let capsuleAccumulator = 0;
function setupCapsulePhysics(orbit: THREE.Object3D) {
  const pieces = [...orbit.children];
  for (let i = 1; i <= 16; i++) {
    const id = String(i).padStart(2, '0');
    const parts = pieces.filter(part => part.name.startsWith(`Inner_capsule_${id}_|`) || part.name === `Inner_capsule_band_${id}`);
    if (parts.length !== 3) continue;
    const center = parts[0]!.position.clone();
    const visual = new THREE.Group();
    visual.position.copy(center);
    orbit.add(visual);
    for (const part of parts) { orbit.remove(part); part.position.sub(center); visual.add(part); }
    const body = new CANNON.Body({ mass: 0.12, shape: new CANNON.Sphere(0.18), position: new CANNON.Vec3(center.x, center.y, center.z), linearDamping: 0.2, angularDamping: 0.35 });
    capsuleWorld.addBody(body);
    simulatedCapsules.push({ body, visual });
  }
}
function updateCapsulePhysics(delta: number, settle = false) {
  if (!simulatedCapsules.length || (reducedMotion && !settle)) return;
  capsuleAccumulator = Math.min(capsuleAccumulator + delta, 0.1);
  const step = 1 / 120;
  while (capsuleAccumulator >= step) {
    capsuleWorld.step(step);
    for (const { body } of simulatedCapsules) {
      // Ellipsoid approximates the inside of the taller dome, allowing for ball radius.
      const x = body.position.x, z = body.position.z;
      const height = Math.max(0, body.position.y - 1.82);
      const radialRadius = 0.94, verticalRadius = 1.13;
      const distance = Math.sqrt((x*x + z*z) / (radialRadius*radialRadius) + height*height / (verticalRadius*verticalRadius));
      if (distance > 1) {
        body.position.x = x / distance; body.position.z = z / distance;
        body.position.y = 1.82 + height / distance;
        const normal = new CANNON.Vec3(x / (radialRadius*radialRadius), height / (verticalRadius*verticalRadius), z / (radialRadius*radialRadius));
        normal.normalize();
        const outward = body.velocity.dot(normal);
        if (outward > 0) body.velocity.vadd(normal.scale(-1.15 * outward), body.velocity);
      }
    }
    capsuleAccumulator -= step;
  }
  for (const { body, visual } of simulatedCapsules) {
    visual.position.set(body.position.x, body.position.y, body.position.z);
    visual.quaternion.set(body.quaternion.x, body.quaternion.y, body.quaternion.z, body.quaternion.w);
  }
}
function stirCapsules() {
  if (reducedMotion) return;
  simulatedCapsules.forEach(({ body }) => {
    body.wakeUp();
    body.applyImpulse(new CANNON.Vec3((Math.random() - 0.5) * 0.16, 0.09 + Math.random() * 0.12, (Math.random() - 0.5) * 0.16));
  });
}
type ActiveRewardViewer = { render: () => void; dispose: () => void };
const activeRewardViewers: ActiveRewardViewer[] = [];
new GLTFLoader().load('/models/capsule-club.glb?v=17', ({ scene: gltfScene, animations }) => {
  originalModelRoot = gltfScene;
  modelRoot = gltfScene;
  machineNode = gltfScene.getObjectByName('Machine_Root');
  dropCapsuleRoot = gltfScene.getObjectByName('DropCapsule_Root');
  if (dropCapsuleRoot) {
    dropCapsuleRoot.visible = false;
    dropCapsuleRoot.add(capsuleAura);
    capsuleAura.position.set(0, 0, 0.03);
  }
  machineNode?.scale.set(-1.08, 1.08, 1.08);
  machineNode?.traverse(object => {
    if (!(object instanceof THREE.Mesh)) return;
    const materials = Array.isArray(object.material) ? object.material : [object.material];
    for (const material of materials) {
      if (material instanceof THREE.MeshStandardMaterial) {
        material.envMapIntensity = material.metalness > 0.4 ? 1.5 : 0.8;
        material.needsUpdate = true;
      }
    }
  });
  gltfScene.children.forEach(object => {
    if (/^(Display plinth \||Stage floor|Moon |Moon halo|Sakura branch|Sakura bloom|Lantern )/.test(object.name)) object.visible = false;
  });
  scene.add(gltfScene);
  mixer = new THREE.AnimationMixer(gltfScene);
  const orbit = gltfScene.getObjectByName('Capsule_Orbit');
  if (orbit) {
    setupCapsulePhysics(orbit);
    for (let i = 0; i < 360; i++) updateCapsulePhysics(1 / 120, true);
  }
  const pullTracks = animations.filter(clip => clip.name.includes('Gacha Pull')).flatMap(clip => clip.tracks);
  const pullClip = pullTracks.length ? new THREE.AnimationClip('Gacha Pull', -1, pullTracks) : animations[0]?.clone();
  if (pullClip) {
    pullAction = mixer.clipAction(pullClip);
    pullAction.setLoop(THREE.LoopOnce, 1);
    pullAction.clampWhenFinished = true;
  }
  modelRewards = ['Reward_N_Fox', 'Reward_R_Lantern', 'Reward_SR_Crystal', 'Reward_SSR_Crane', 'Reward_UR_MoonGuardian']
    .map(name => gltfScene.getObjectByName(name)).filter((item): item is THREE.Object3D => Boolean(item));
  modelRewards.forEach(reward => { reward.visible = false; });
  machine.visible = false;
  floor.visible = false;
  platform.visible = false;
  platformRing.visible = false;
  moon.visible = false;
  moonGlow.visible = false;
  stars.visible = false;
  modelReady = true;
  originalMixer = mixer;
  originalPullAction = pullAction;
  originalRewards = modelRewards;
}, undefined, error => console.error('Blender GLB failed to load; using procedural fallback.', error));

const machineVariants: Record<string, { file: string; label: string; scene: string }> = {
  rocket: { file: '01-rocket-modern.glb', label: '21 Parallel World', scene: 'space' },
  lantern: { file: '02-sakura-lantern.glb', label: '13KingDom', scene: 'dark' },
  crystal: { file: '03-nebula-crystal.glb', label: '20 Cosmic', scene: 'dark' },
};
document.querySelectorAll<HTMLButtonElement>('.machine-option').forEach(button => {
  button.addEventListener('click', () => {
    const id = button.dataset.machine;
    if (!id || id === activeMachineId || phase !== 'idle') return;
    activeMachineId = id;
    document.querySelectorAll<HTMLButtonElement>('.machine-option').forEach(option => {
      const selected = option === button;
      option.classList.toggle('is-active', selected);
      option.setAttribute('aria-pressed', String(selected));
    });
    const title = document.querySelector<HTMLElement>('#stage-title');
    const subtitle = document.querySelector<HTMLElement>('#stage-subtitle');
    const kicker = document.querySelector<HTMLElement>('#stage-kicker');
    if (id === 'sakura') {
      variantRequest++;
      variantReady = false;
      machineYaw = 0;
      machinePitch = 0;
      activeVariantRoot?.removeFromParent();
      activeVariantRoot = undefined;
      if (originalModelRoot) originalModelRoot.visible = true;
      rocketLaunchRoot?.removeFromParent();
      rocketLaunchRoot = undefined;
      rocketFlamePivot = undefined;
      rocketSourceMeshes = [];
      rocketSourceFlames = [];
      isRocketMachine = false;
      isCosmicMachine = false;
      isKingdomMachine = false;
      if (cosmicMeteor) cosmicMeteor.visible = false;
      if (cosmicShockwave) cosmicShockwave.visible = false;
      cosmicCardBurst.innerHTML = '';
      syncIdleCamera(false);
      renderRarityPanel();
      renderCatalog();
      renderCollection();
      modelRoot = originalModelRoot;
      machineNode = originalModelRoot?.getObjectByName('Machine_Root');
      if (machineNode) machineNode.rotation.set(0, 0, 0);
      dropCapsuleRoot = originalModelRoot?.getObjectByName('DropCapsule_Root');
      mixer = originalMixer;
      pullAction = originalPullAction;
      modelRewards = originalRewards;
      modelReady = Boolean(originalModelRoot);
      foregroundCapsule.visible = !modelReady;
      stars.visible = moon.visible = moonGlow.visible = false;
      document.body.dataset.scene = 'sakura';
      if (kicker) kicker.textContent = '12 ZODIAC · CAPSULE SERIES';
      if (title) title.innerHTML = 'คืนนี้จะได้<br /><em>อะไรในแคปซูล?</em>';
      if (subtitle) subtitle.textContent = '12 Zodiac · สุ่มสัตว์มงคลประจำปีเกิด';
      return;
    }
    const variant = machineVariants[id];
    if (!variant) return;
    const request = ++variantRequest;
    isRocketMachine = id === 'rocket';
    isCosmicMachine = id === 'crystal';
    isKingdomMachine = id === 'lantern';
    variantReady = false;
    machineYaw = 0;
    machinePitch = 0;
    if (cosmicMeteor) cosmicMeteor.visible = false;
    if (cosmicShockwave) cosmicShockwave.visible = false;
    cosmicCardBurst.innerHTML = '';
    resetKingdomSpire();
    syncIdleCamera(isRocketMachine);
    renderRarityPanel();
    renderCatalog();
    renderCollection();
    if (originalModelRoot) originalModelRoot.visible = false;
    activeVariantRoot?.removeFromParent();
    pullAction?.stop();
    mixer?.stopAllAction();
    mixer = undefined;
    pullAction = undefined;
    modelReady = false;
    foregroundCapsule.visible = false;
    dropCapsuleRoot = undefined;
    modelRewards.forEach(reward => { reward.visible = false; });
    stars.visible = variant.scene === 'space' || isCosmicMachine || isKingdomMachine;
    moon.visible = moonGlow.visible = variant.scene === 'space';
    document.body.dataset.scene = isCosmicMachine ? 'cosmic' : isKingdomMachine ? 'kingdom' : variant.scene;
    if (kicker) kicker.textContent = id === 'rocket'
      ? '21 PARALLEL WORLD · SPACE SERIES'
      : id === 'lantern' ? '13 KINGDOM · SERIES 03' : '20 COSMIC · SERIES 04';
    if (title) title.innerHTML = `<em>${variant.label}</em>`;
    if (subtitle) subtitle.textContent = id === 'rocket'
      ? '21 Parallel World · กดสุ่มเพื่อจุดไอพ่นทะยานสู่อวกาศ'
      : id === 'lantern'
        ? '13 Kingdom · แท่งศิลาไต่ระดับอารยธรรม 13 ชั้น'
        : '20 Cosmic · สุ่มสะสมปรากฏการณ์ห้วงอวกาศทั้ง 20 แบบ';
    if (isCosmicMachine || isKingdomMachine) {
      const proceduralScene = isCosmicMachine ? ensureCosmicScene() : ensureKingdomScene();
      activeVariantRoot = proceduralScene;
      modelRoot = proceduralScene;
      machineNode = proceduralScene;
      variantReady = true;
      scene.add(proceduralScene);
      return;
    }
    new GLTFLoader().load(`/models/concepts/${variant.file}?v=11`, gltf => {
      if (request !== variantRequest || activeMachineId !== id) return;
      activeVariantRoot = gltf.scene;
      modelRoot = gltf.scene;
      machineNode = gltf.scene;
      variantReady = true;
      scene.add(gltf.scene);
      if (id === 'rocket') {
        gltf.scene.updateMatrixWorld(true);
        rocketSourceMeshes = [];
        rocketSourceFlames = [];
        rocketLaunchRoot?.removeFromParent();
        rocketLaunchRoot = new THREE.Group();
        rocketLaunchRoot.name = 'Rocket launch animation';
        rocketFlamePivot = new THREE.Group();
        rocketFlamePivot.name = 'Rocket exhaust flame pivot';
        rocketLaunchRoot.add(rocketFlamePivot);

        const flameEntries: { copy: THREE.Object3D; source: THREE.Object3D }[] = [];
        gltf.scene.traverse(object => {
          const isVehicle = object.name.startsWith('Vehicle_|_') || object.name.startsWith('Vehicle |');
          const isAstronaut = object.name.startsWith('Astronaut_|_') || object.name.startsWith('Astronaut |');
          if (!isVehicle && !isAstronaut) return;
          const isFlame = object.name.startsWith('Vehicle_|_flame') || object.name.startsWith('Vehicle | flame');
          const copy = object.clone(true);
          object.updateWorldMatrix(true, false);
          object.matrixWorld.decompose(copy.position, copy.quaternion, copy.scale);
          rocketLaunchRoot!.add(copy);
          if (isFlame) {
            rocketSourceFlames.push(object);
            object.visible = false;
            flameEntries.push({ copy, source: object });
          } else {
            rocketSourceMeshes.push(object);
            object.visible = true;
          }
        });

        if (flameEntries.length > 0) {
          const firstFlame = flameEntries[0]!.source;
          firstFlame.updateWorldMatrix(true, false);
          const nozzleWorld = new THREE.Vector3(-1.56, 0, 0).applyMatrix4(firstFlame.matrixWorld);
          const nozzleQuat = new THREE.Quaternion();
          firstFlame.getWorldQuaternion(nozzleQuat);
          rocketFlamePivot.position.copy(nozzleWorld);
          rocketFlamePivot.quaternion.copy(nozzleQuat);
          rocketLaunchRoot.updateMatrixWorld(true);
          flameEntries.forEach(({ copy }) => {
            rocketFlamePivot!.attach(copy);
          });
          rocketFlamePivot.visible = false;
        }

        scene.add(rocketLaunchRoot);
        rocketLaunchRoot.visible = false;
      }
    }, undefined, error => {
      if (request !== variantRequest) return;
      console.error(`Failed to load ${variant.file}`, error);
      status('โหลดตู้ไม่สำเร็จ');
    });
  });
});

let machineDragging = false;
let previousPointer = new THREE.Vector2();
let machineYaw = 0;
let machinePitch = 0;
canvas.addEventListener('pointerdown', event => {
  if ((!modelReady && !variantReady) || !machineNode || phase !== 'idle') return;
  machineDragging = true;
  previousPointer.set(event.clientX, event.clientY);
  canvas.setPointerCapture(event.pointerId);
});
canvas.addEventListener('pointermove', event => {
  if (!machineDragging || !machineNode) return;
  machineYaw += (event.clientX - previousPointer.x) * 0.008;
  machinePitch = 0;
  machineNode.rotation.y = machineYaw;
  machineNode.rotation.x = machinePitch;
  previousPointer.set(event.clientX, event.clientY);
});
const stopMachineDrag = () => { machineDragging = false; };
canvas.addEventListener('pointerup', stopMachineDrag);
canvas.addEventListener('pointercancel', stopMachineDrag);

const foregroundCapsule = capsuleGroup(0.34, '#c4513e', '#eac47e');
foregroundCapsule.visible = false;
foregroundCapsule.position.set(0.14, -0.74, 1.55);
scene.add(foregroundCapsule);
const capsuleCardPreview = document.querySelector<HTMLElement>('#capsule-card-preview')!;
const capsuleCardImage = capsuleCardPreview.querySelector<HTMLImageElement>('img')!;

function loadCapsuleCard(prize: Prize) {
  capsuleCardPreview.style.setProperty('--card-color', prize.color);
  capsuleCardImage.src = prize.image;
  capsuleCardImage.alt = prize.name;
}

function updateCapsuleCardPreview(progress: number) {
  if (isRocketMachine || isCosmicMachine || isKingdomMachine || !currentResults.length) {
    capsuleCardPreview.style.visibility = 'hidden';
    capsuleCardPreview.style.opacity = '0';
    return;
  }
  const rootPosition = modelReady && dropCapsuleRoot
    ? dropCapsuleRoot.getWorldPosition(new THREE.Vector3())
    : foregroundCapsule.position.clone();
  const towardCamera = camera.position.clone().sub(rootPosition).normalize();
  const center = rootPosition.addScaledVector(camera.up, 0.2 + progress * 0.48).addScaledVector(towardCamera, 0.32 + progress * 0.18);
  const screen = center.project(camera);
  capsuleCardPreview.style.left = `${(screen.x * 0.5 + 0.5) * window.innerWidth}px`;
  capsuleCardPreview.style.top = `${(-screen.y * 0.5 + 0.5) * window.innerHeight}px`;
  capsuleCardPreview.style.transform = `translate(-50%, -50%) scale(${0.18 + smooth(progress) * 0.82})`;
  capsuleCardPreview.style.opacity = String(smooth(progress));
  capsuleCardPreview.style.visibility = progress > 0.015 ? 'visible' : 'hidden';
}

const particleCount = 76;
const particlePositions = new Float32Array(particleCount * 3);
const particleVelocity: THREE.Vector3[] = [];
let burstElapsed = 0;
let burstActive = false;
let openingEffectsPlayed = false;
const particleGeometry = new THREE.BufferGeometry();
particleGeometry.setAttribute('position', new THREE.BufferAttribute(particlePositions, 3));
const particles = new THREE.Points(particleGeometry, new THREE.PointsMaterial({ color: '#f5d18c', size: 0.075, transparent: true, opacity: 0, sizeAttenuation: true }));
particles.position.set(0.14, -0.25, 1.7);
scene.add(particles);

function resize() {
  renderer.setSize(window.innerWidth, window.innerHeight, false);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, window.innerWidth < 700 ? 1.25 : 1.65));
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.fov = window.innerWidth < 700 ? 48 : 34;
  camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);

// Audio begins after the first user gesture to comply with browser autoplay rules.
let audioContext: AudioContext | undefined;
let masterGain: GainNode | undefined;
let muted = false;
let ambientStarted = false;
const backgroundMusic = new Audio('/audio/music/moonlit-shop-loop.ogg');
backgroundMusic.loop = true;
backgroundMusic.preload = 'auto';
backgroundMusic.volume = 0.2;
const audioAssets = {
  press: new Audio('/audio/sfx/ui-click.ogg'),
  turn: new Audio('/audio/sfx/capsule-rattle.ogg'),
  drop: new Audio('/audio/sfx/capsule-drop.ogg'),
  roll: new Audio('/audio/sfx/capsule-roll.ogg'),
  open: new Audio('/audio/sfx/capsule-open.ogg'),
  reveal: new Audio('/audio/sfx/card-reveal.ogg'),
  tier: new Audio('/audio/sfx/reward-chime.ogg'),
  rocketIgnition: new Audio('/audio/sfx/rocket-ignition.ogg?v=1'),
  rocketLaunch: new Audio('/audio/sfx/rocket-launch.ogg?v=1'),
  rocketExplosion: new Audio('/audio/sfx/rocket-explosion.ogg?v=1'),
  kingdomIgnite: new Audio('/audio/sfx/kingdom-ignite.ogg?v=1'),
  kingdomClimb: new Audio('/audio/sfx/kingdom-climb.ogg?v=1'),
  kingdomBurst: new Audio('/audio/sfx/kingdom-burst.ogg?v=1'),
};
Object.values(audioAssets).forEach(sound => { sound.preload = 'auto'; });
function stopRocketSfx() {
  (['rocketIgnition', 'rocketLaunch', 'kingdomIgnite', 'kingdomClimb'] as const).forEach(cue => {
    audioAssets[cue].pause();
    audioAssets[cue].currentTime = 0;
  });
}
function playAssetCue(cue: keyof typeof audioAssets, volume = 0.45) {
  if (muted) return;
  const sound = audioAssets[cue];
  sound.pause();
  sound.currentTime = 0;
  sound.volume = volume;
  void sound.play().catch(() => undefined);
}
function ensureAudio() {
  if (!audioContext) {
    audioContext = new AudioContext();
    masterGain = audioContext.createGain();
    masterGain.gain.value = muted ? 0 : 0.55;
    masterGain.connect(audioContext.destination);
  }
  if (audioContext.state === 'suspended') void audioContext.resume();
  if (!muted && backgroundMusic.paused) void backgroundMusic.play().catch(() => undefined);
  if (!ambientStarted) {
    ambientStarted = true;
    const drone = audioContext.createOscillator();
    const droneGain = audioContext.createGain();
    drone.type = 'sine';
    drone.frequency.value = 110;
    droneGain.gain.value = 0.023;
    drone.connect(droneGain).connect(masterGain!);
    drone.start();
    const over = audioContext.createOscillator();
    const overGain = audioContext.createGain();
    over.type = 'triangle';
    over.frequency.value = 164.81;
    overGain.gain.value = 0.012;
    over.connect(overGain).connect(masterGain!);
    over.start();
  }
}
function note(frequency: number, duration: number, wave: OscillatorType = 'sine', volume = 0.12, delay = 0) {
  if (!audioContext || !masterGain || muted) return;
  const start = audioContext.currentTime + delay;
  const oscillator = audioContext.createOscillator();
  const gain = audioContext.createGain();
  oscillator.type = wave;
  oscillator.frequency.setValueAtTime(frequency, start);
  gain.gain.setValueAtTime(0.0001, start);
  gain.gain.exponentialRampToValueAtTime(volume, start + 0.018);
  gain.gain.exponentialRampToValueAtTime(0.0001, start + duration);
  oscillator.connect(gain).connect(masterGain);
  oscillator.start(start);
  oscillator.stop(start + duration + 0.04);
}
function noise(duration: number, volume: number, frequency: number, delay = 0) {
  if (!audioContext || !masterGain || muted) return;
  const length = Math.floor(audioContext.sampleRate * duration);
  const buffer = audioContext.createBuffer(1, length, audioContext.sampleRate);
  const data = buffer.getChannelData(0);
  for (let i = 0; i < length; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / length);
  const source = audioContext.createBufferSource();
  source.buffer = buffer;
  const filter = audioContext.createBiquadFilter();
  filter.type = 'lowpass';
  filter.frequency.value = frequency;
  const gain = audioContext.createGain();
  const start = audioContext.currentTime + delay;
  gain.gain.setValueAtTime(volume, start);
  gain.gain.exponentialRampToValueAtTime(0.0001, start + duration);
  source.connect(filter).connect(gain).connect(masterGain);
  source.start(start);
}
function playCue(cue: 'press' | 'turn' | 'drop' | 'roll' | 'suspense' | 'open' | 'tier', tier?: TierId) {
  if (muted) return;
  if ((isRocketMachine || isCosmicMachine || isKingdomMachine) && cue !== 'tier') {
    if (cue === 'press') {
      playAssetCue('press', 0.25);
      if (isKingdomMachine) {
        playAssetCue('kingdomIgnite', 0.84);
        note(130.81, 0.85, 'triangle', 0.075);
      } else {
        playAssetCue('rocketIgnition', isCosmicMachine ? 0.45 : 0.72);
        if (isCosmicMachine) playAssetCue('rocketLaunch', 0.7);
        note(isCosmicMachine ? 160 : 85, 0.45, 'sawtooth', 0.055);
        noise(0.55, 0.09, isCosmicMachine ? 640 : 460, 0.02);
      }
    } else if (cue === 'turn') {
      if (isKingdomMachine) playAssetCue('kingdomClimb', 0.68);
      else if (!isCosmicMachine) playAssetCue('rocketLaunch', 0.78);
      note(isKingdomMachine ? 261.63 : isCosmicMachine ? 92 : 110, 0.65, 'triangle', 0.045);
      noise(1.0, 0.05, 620, 0.05);
    } else if (cue === 'drop') {
      note(isKingdomMachine ? 329.63 : isCosmicMachine ? 120 : 145, 0.75, 'triangle', 0.04);
      noise(0.65, 0.05, 1100);
    } else if (cue === 'roll') {
      noise(0.55, 0.045, 1900);
    } else if (cue === 'suspense') {
      [220, 293.66, 392, 523.25].forEach((hz, i) => note(hz, 0.42, 'triangle', 0.045, i * 0.1));
    } else if (cue === 'open') {
      stopRocketSfx();
      if (isKingdomMachine) {
        playAssetCue('kingdomBurst', 0.88);
        playAssetCue('open', 0.45);
      } else {
        playAssetCue('rocketExplosion', isCosmicMachine ? 0.92 : 0.88);
      }
      noise(0.95, 0.12, 1800, 0.02);
      note(isKingdomMachine ? 523.25 : isCosmicMachine ? 55 : 68, 0.9, isKingdomMachine ? 'triangle' : 'sawtooth', 0.1);
      note(isKingdomMachine ? 1046.5 : 136, 0.75, 'sine', 0.07, 0.04);
    }
    return;
  }
  if (cue === 'press') { playAssetCue('press', 0.3); note(245, 0.09, 'square', 0.045); noise(0.12, 0.08, 520, 0.02); }
  if (cue === 'turn') { playAssetCue('turn', 0.42); note(190, 0.44, 'sawtooth', 0.045); note(285, 0.24, 'triangle', 0.055, 0.12); noise(0.32, 0.045, 800, 0.08); }
  if (cue === 'drop') { playAssetCue('drop', 0.36); note(540, 0.11, 'sine', 0.06); note(370, 0.15, 'sine', 0.05, 0.12); note(260, 0.2, 'sine', 0.07, 0.25); }
  if (cue === 'roll') { playAssetCue('roll', 0.38); noise(0.3, 0.035, 1800); note(660, 0.18, 'triangle', 0.04, 0.06); }
  if (cue === 'suspense') { [392, 440, 523.25, 587.33].forEach((hz, i) => note(hz, 0.72, 'sine', 0.052, i * 0.34)); note(130.81, 1.9, 'triangle', 0.04); }
  if (cue === 'open') {
    playAssetCue('open', 0.48);
    noise(0.16, 0.09, 440, 0.01);
    noise(0.58, 0.1, 3200, 0.08);
    note(196, 0.4, 'triangle', 0.08, 0.03);
    note(783.99, 0.65, 'sine', 0.12, 0.08);
    note(1046.5, 0.9, 'sine', 0.08, 0.2);
    note(1567.98, 0.75, 'sine', 0.045, 0.32);
  }
  if (cue === 'tier' && tier) {
    const isTop = tier === 'Super Legendary' || tier === 'Legendary' || tier === 'Epic';
    const isPeak = tier === 'Super Legendary' || tier === 'Legendary';
    playAssetCue(isTop ? 'tier' : 'reveal', isPeak ? 0.62 : 0.42);
    const chord: Record<TierId, number[]> = {
      'Super Legendary': [659.25, 830.61, 987.77, 1318.5, 1661.22],
      Legendary: [659.25, 783.99, 987.77, 1318.5],
      Epic: [587.33, 739.99, 880],
      Rare: [523.25, 659.25, 783.99],
      Uncommon: [523.25, 659.25],
      Common: [440],
    };
    const baseVolume = tier === 'Common' ? 0.07 : tier === 'Uncommon' ? 0.065 : 0.08;
    chord[tier].forEach((hz, i) => note(hz, 0.85 + i * 0.13, i === 0 ? 'sine' : 'triangle', baseVolume, i * 0.045));
    if (isTop) note(196, 1.1, 'sine', 0.07);
    if (isPeak) { note(1567.98, 0.95, 'sine', 0.055, 0.18); noise(0.8, 0.05, 4200, 0.05); }
  }
}

let phase: PullPhase = 'idle';
let phaseElapsed = 0;
let currentResults: Prize[] = [];
let phaseDuration = 0;
const collectionsByMachine: Record<string, Prize[]> = { sakura: [], rocket: [], lantern: [], crystal: [] };
function getActiveCollection(): Prize[] {
  return collectionsByMachine[activeMachineId] ?? (collectionsByMachine[activeMachineId] = []);
}
let time = 0;
const pullOneButton = document.querySelector<HTMLButtonElement>('#pull-one')!;
const pullTenButton = document.querySelector<HTMLButtonElement>('#pull-ten')!;
const soundToggle = document.querySelector<HTMLButtonElement>('#sound-toggle')!;
const dockStatus = document.querySelector<HTMLElement>('#dock-status')!;
const sceneFlash = document.querySelector<HTMLElement>('#scene-flash')!;
const revealOverlay = document.querySelector<HTMLElement>('#reveal-overlay')!;
const resultCards = document.querySelector<HTMLElement>('#reveal-cards')!;
const prizeList = document.querySelector<HTMLElement>('#prize-list')!;

function chooseTier(): TierId {
  const tiers = getActiveTiers();
  const roll = Math.random() * 100;
  let sum = 0;
  for (const tier of tiers) { sum += tier.chance; if (roll < sum) return tier.id; }
  return 'Common';
}
function choosePrize(): Prize {
  const tier = chooseTier();
  const pool = getActivePrizes();
  const choices = pool.filter(prize => prize.tier === tier);
  return choices[Math.floor(Math.random() * choices.length)] ?? pool[0]!;
}
function status(text: string) { dockStatus.textContent = text; }
function lerp(a: number, b: number, t: number) { return a + (b - a) * THREE.MathUtils.clamp(t, 0, 1); }
function smooth(t: number) { const x = THREE.MathUtils.clamp(t, 0, 1); return x * x * (3 - 2 * x); }

function playPull(count: number) {
  if (phase !== 'idle' && phase !== 'reveal') return;
  ensureAudio();
  currentResults = Array.from({ length: count }, choosePrize);
  loadCapsuleCard(currentResults[0]!);
  phase = 'press';
  phaseElapsed = 0;
  phaseDuration = isRocketMachine
    ? (reducedMotion ? 2.0 : 3.5)
    : isCosmicMachine
      ? (reducedMotion ? 1.5 : 2.65)
      : isKingdomMachine
        ? (reducedMotion ? 1.5 : 2.95)
        : (reducedMotion ? 2.55 : (count === 1 ? 5.15 : 4.1));
  burstActive = false;
  openingEffectsPlayed = false;
  burstElapsed = 0;
  particleVelocity.length = 0;
  particlePositions.fill(0);
  particleGeometry.attributes.position.needsUpdate = true;
  const capsuleColor = capsuleColors[Math.floor(Math.random() * capsuleColors.length)]!;
  const topShell = dropCapsuleRoot?.getObjectByName('Capsule_Top_Shell');
  if (topShell instanceof THREE.Mesh && topShell.material instanceof THREE.MeshStandardMaterial) topShell.material.color.set(capsuleColor);
  const fallbackTop = foregroundCapsule.userData.top as THREE.Mesh;
  if (fallbackTop.material instanceof THREE.MeshStandardMaterial) fallbackTop.material.color.set(capsuleColor);
  machineYaw = 0;
  machinePitch = 0;
  if (machineNode) machineNode.rotation.set(0, 0, 0);
  const pullColor = currentResults[0]?.color ?? '#e7b66e';
  machineAura.material.color.set(pullColor);
  globeAura.material.color.set(pullColor);
  capsuleAura.material.color.set(pullColor);
  capsuleAura.material.opacity = modelReady ? 0.08 : 0;
  if (modelReady) {
    if (dropCapsuleRoot) dropCapsuleRoot.visible = true;
    const selected = modelRewards.find(reward => reward.name === currentResults[0]?.model);
    modelRewards.forEach(reward => { reward.visible = reward === selected; });
    if (pullAction) {
      pullAction.reset();
      pullAction.setEffectiveTimeScale(reducedMotion ? 1.9 : 1);
      pullAction.play();
    }
    phaseDuration = reducedMotion ? 2.7 : 5.0;
  }
  if (isRocketMachine && rocketLaunchRoot) {
    rocketSourceMeshes.forEach(object => { object.visible = false; });
    rocketSourceFlames.forEach(object => { object.visible = false; });
    rocketLaunchRoot.position.set(0, 0, 0);
    rocketLaunchRoot.rotation.set(0, 0, 0);
    rocketLaunchRoot.scale.setScalar(1);
    rocketLaunchRoot.visible = true;
    if (rocketFlamePivot) {
      rocketFlamePivot.visible = true;
      rocketFlamePivot.scale.set(0.02, 0.2, 0.2);
    }
  }
  if (isCosmicMachine && cosmicMeteor) {
    cosmicMeteor.visible = true;
    cosmicMeteor.position.set(9.5, 7.8, 3.4);
    cosmicMeteor.rotation.set(0, 0, 0);
    cosmicMeteor.scale.setScalar(1);
    cosmicCardBurst.innerHTML = '';
    cosmicShockwaveActive = false;
    if (cosmicShockwave) cosmicShockwave.visible = false;
  }
  if (isKingdomMachine) {
    resetKingdomSpire();
    const tiers = getActiveTiers();
    const best = currentResults.reduce((top, item) => tiers.findIndex(t => t.id === item.tier) < tiers.findIndex(t => t.id === top.tier) ? item : top, currentResults[0]!);
    kingdomTargetFloor = 13;
    kingdomCrownColor = best.color;
  }
  foregroundCapsule.visible = false;
  const data = foregroundCapsule.userData as { top: THREE.Mesh; bottom: THREE.Mesh; seam: THREE.Mesh; inner: THREE.Mesh; radius: number };
  data.top.position.y = data.radius * 0.24;
  data.bottom.position.y = -data.radius * 0.24;
  data.top.rotation.z = 0;
  data.bottom.rotation.z = 0;
  data.inner.visible = false;
  foregroundCapsule.position.set(0.14, -0.28, 1.9);
  foregroundCapsule.rotation.set(0.1, 0.2, 0);
  particles.material.opacity = 0;
  revealLight.intensity = 0;
  document.body.classList.add('is-pulling');
  pullOneButton.disabled = pullTenButton.disabled = true;
  pullOneButton.setAttribute('aria-busy', 'true');
  status(isRocketMachine ? 'กำลังจุดไอพ่น…' : isCosmicMachine ? 'อุกกาบาตยักษ์กำลังพุ่งเข้าชน…' : isKingdomMachine ? 'จุดพลังศิลาฐานอารยธรรม…' : (count === 1 ? 'กำลังหมุนตู้…' : 'กำลังเปิดชุดแคปซูล…'));
  playCue('press');
  stirCapsules();
}

function clearPull() {
  stopRocketSfx();
  document.body.classList.remove('is-pulling');
  pullOneButton.disabled = pullTenButton.disabled = false;
  pullOneButton.removeAttribute('aria-busy');
  phase = 'idle';
  phaseElapsed = 0;
  foregroundCapsule.visible = false;
  capsuleCardPreview.style.visibility = 'hidden';
  capsuleCardPreview.style.opacity = '0';
  if (rocketLaunchRoot) {
    rocketLaunchRoot.visible = false;
    rocketLaunchRoot.position.set(0, 0, 0);
    rocketLaunchRoot.rotation.set(0, 0, 0);
    rocketLaunchRoot.scale.setScalar(1);
  }
  if (rocketFlamePivot) {
    rocketFlamePivot.visible = false;
    rocketFlamePivot.scale.setScalar(1);
  }
  if (isRocketMachine) {
    rocketSourceMeshes.forEach(object => { object.visible = true; });
    rocketSourceFlames.forEach(object => { object.visible = false; });
  }
  if (cosmicMeteor) cosmicMeteor.visible = false;
  if (cosmicShockwave) cosmicShockwave.visible = false;
  cosmicShockwaveActive = false;
  cosmicCardBurst.innerHTML = '';
  if (cosmicPlanetBody) (cosmicPlanetBody.material as THREE.MeshStandardMaterial).emissiveIntensity = 0.72;
  if (cosmicRoot) cosmicRoot.position.set(0.08, 2.08, 0);
  if (isKingdomMachine) resetKingdomSpire();
  if (dropCapsuleRoot) dropCapsuleRoot.visible = false;
  capsuleAura.material.opacity = 0;
  capsuleAura.scale.set(1.4, 1.4, 1);
  machineAura.material.color.set('#edaa62');
  machineAura.material.opacity = 0.16;
  globeAura.material.color.set('#91cbbb');
  globeAura.material.opacity = 0.13;
  burstActive = false;
  particles.material.opacity = 0;
  pullAction?.stop();
  modelRewards.forEach(reward => { reward.visible = false; });
  leverPivot.rotation.z = 0;
  camera.position.copy(idleCameraPosition);
  camera.lookAt(idleLookAt);
  machine.position.set(-0.02, 0, 0);
  revealLight.intensity = 0;
  capsuleShadow.material.opacity = 0;
  floorGlow.material.opacity = 0;
  particles.material.opacity = 0;
  status('พร้อมหมุน');
}

function createRewardCard(prize: Prize, index: number) {
  const card = document.createElement('article');
  card.className = 'reward-card';
  card.style.setProperty('--tier', prize.color);
  // Ten-pull results should read as a paced sequence, not a single wall of cards.
  card.style.setProperty('--delay', `${index * (currentResults.length > 1 ? 175 : 100)}ms`);
  card.innerHTML = `<div class="reward-art"><img src="${prize.image}" alt="${prize.name}" loading="lazy" /><span class="reward-symbol" aria-hidden="true">${prize.symbol}</span></div><h3>${prize.name}</h3><p>${prize.tier}</p>`;
  return card;
}

function mountRewardViewer(card: HTMLElement, prize: Prize) {
  if (!prize.model) return;
  const source = modelRoot?.getObjectByName(prize.model);
  const art = card.querySelector<HTMLElement>('.reward-art');
  if (!source || !art) return;
  source.updateWorldMatrix(true, true);
  const item = source.clone(true);
  item.visible = true;
  item.position.set(0, 0, 0);
  item.quaternion.copy(source.getWorldQuaternion(new THREE.Quaternion()));
  item.scale.set(1, 1, 1);

  const previewScene = new THREE.Scene();
  const pivot = new THREE.Group();
  const normalized = new THREE.Group();
  normalized.add(item);
  pivot.add(normalized);
  previewScene.add(pivot);
  previewScene.add(new THREE.HemisphereLight('#fff2d9', '#263a40', 2.2));
  const key = new THREE.DirectionalLight('#ffe3b3', 3.2);
  key.position.set(-3, 4, 5);
  previewScene.add(key);
  const fill = new THREE.PointLight(prize.color, 7, 8, 2);
  fill.position.set(2, 1.5, 3);
  previewScene.add(fill);
  previewScene.updateMatrixWorld(true);
  const bounds = new THREE.Box3().setFromObject(item);
  const size = bounds.getSize(new THREE.Vector3());
  const center = bounds.getCenter(new THREE.Vector3());
  const scale = 1.22 / Math.max(size.x, size.y, size.z, 0.01);
  normalized.scale.setScalar(scale);
  normalized.position.copy(center).multiplyScalar(-scale);

  const canvas = document.createElement('canvas');
  canvas.setAttribute('aria-label', `${prize.name} หมุนลากเพื่อดูโมเดลสามมิติ`);
  canvas.setAttribute('role', 'img');
  art.replaceChildren(canvas);
  art.classList.add('is-interactive');
  card.classList.add('has-3d-viewer');
  const tip = document.createElement('span');
  tip.className = 'viewer-tip';
  tip.textContent = 'ลากเพื่อหมุนดู 3D';
  art.append(tip);

  const viewerRenderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'low-power' });
  viewerRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.3));
  viewerRenderer.outputColorSpace = THREE.SRGBColorSpace;
  viewerRenderer.toneMapping = THREE.ACESFilmicToneMapping;
  viewerRenderer.setClearColor(0x000000, 0);
  const viewerCamera = new THREE.PerspectiveCamera(32, 1, 0.1, 20);
  viewerCamera.position.set(0, 0, 3.4);
  viewerCamera.lookAt(0, 0, 0);
  let dragging = false;
  let lastX = 0;
  let lastY = 0;
  let previousWidth = 0;
  let previousHeight = 0;
  const down = (event: PointerEvent) => {
    dragging = true;
    lastX = event.clientX;
    lastY = event.clientY;
    art.classList.add('is-grabbing');
    canvas.setPointerCapture(event.pointerId);
  };
  const move = (event: PointerEvent) => {
    if (!dragging) return;
    pivot.rotation.y += (event.clientX - lastX) * 0.012;
    pivot.rotation.x = THREE.MathUtils.clamp(pivot.rotation.x + (event.clientY - lastY) * 0.009, -0.75, 0.75);
    lastX = event.clientX;
    lastY = event.clientY;
  };
  const up = () => { dragging = false; art.classList.remove('is-grabbing'); };
  canvas.addEventListener('pointerdown', down);
  canvas.addEventListener('pointermove', move);
  canvas.addEventListener('pointerup', up);
  canvas.addEventListener('pointercancel', up);
  const viewer: ActiveRewardViewer = {
    render: () => {
      const width = Math.max(1, canvas.clientWidth);
      const height = Math.max(1, canvas.clientHeight);
      if (width !== previousWidth || height !== previousHeight) {
        previousWidth = width;
        previousHeight = height;
        viewerRenderer.setSize(width, height, false);
        viewerCamera.aspect = width / height;
        viewerCamera.updateProjectionMatrix();
      }
      if (!dragging) pivot.rotation.y += 0.003;
      viewerRenderer.render(previewScene, viewerCamera);
    },
    dispose: () => {
      canvas.removeEventListener('pointerdown', down);
      canvas.removeEventListener('pointermove', move);
      canvas.removeEventListener('pointerup', up);
      canvas.removeEventListener('pointercancel', up);
      viewerRenderer.dispose();
    },
  };
  activeRewardViewers.push(viewer);
}

function renderCollection() {
  const activeCollection = getActiveCollection();
  document.querySelector('#collection-count')!.textContent = String(activeCollection.length).padStart(2, '0');
  document.querySelector('#rail-count')!.textContent = `${activeCollection.length} ชิ้น`;
  prizeList.innerHTML = '';
  if (!activeCollection.length) {
    prizeList.innerHTML = '<div class="empty-prizes"><span>✧</span><p>รางวัลชิ้นแรก<br />รอคุณอยู่</p></div>';
    return;
  }
  const grouped = new Map<string, { prize: Prize; count: number }>();
  activeCollection.forEach(prize => {
    const existing = grouped.get(prize.name);
    if (existing) existing.count += 1;
    else grouped.set(prize.name, { prize, count: 1 });
  });
  grouped.forEach(({ prize, count }) => {
    const item = document.createElement('article');
    item.className = 'prize-mini';
    item.style.setProperty('--card-glow', prize.color);
    const art = document.createElement('span');
    art.className = 'prize-mini-art';
    const image = document.createElement('img');
    image.src = prize.image;
    image.alt = '';
    image.loading = 'lazy';
    art.append(image);
    const details = document.createElement('span');
    details.className = 'prize-mini-details';
    const name = document.createElement('strong');
    name.className = 'prize-mini-name';
    name.textContent = prize.name;
    const meta = document.createElement('span');
    meta.className = 'prize-mini-meta';
    const tier = document.createElement('span');
    tier.className = 'prize-mini-tier';
    tier.textContent = prize.tier;
    meta.append(tier);
    if (count > 1) {
      const quantity = document.createElement('span');
      quantity.className = 'prize-mini-quantity';
      quantity.textContent = `×${count}`;
      meta.append(quantity);
    }
    details.append(name, meta);
    item.append(art, details);
    prizeList.append(item);
  });
}

function addToCollection(prizes: Prize[]) {
  const current = getActiveCollection();
  collectionsByMachine[activeMachineId] = [...prizes, ...current].slice(0, 30);
  renderCollection();
}

function showReveal() {
  const activeTiers = getActiveTiers();
  const tierRank = (id: TierId) => activeTiers.findIndex(t => t.id === id);
  const topPrize = currentResults.reduce((best, prize) => tierRank(prize.tier) < tierRank(best.tier) ? prize : best, currentResults[0]!);
  resultCards.innerHTML = '';
  const featuredIndex = currentResults.indexOf(topPrize);
  currentResults.slice(0, 10).forEach((prize, i) => {
    const card = createRewardCard(prize, i);
    resultCards.append(card);
    if (i === featuredIndex) mountRewardViewer(card, prize);
  });
  document.querySelector<HTMLElement>('#reveal-title')!.textContent = currentResults.length === 1 ? topPrize.name : `คุณได้รับ ${currentResults.length} ชิ้น`;
  document.querySelector<HTMLElement>('#reveal-eyebrow')!.textContent = `${topPrize.tier} · ${activeTiers.find(t => t.id === topPrize.tier)?.label.toUpperCase() ?? ''}`;
  revealOverlay.style.setProperty('--reveal-color', topPrize.color);
  capsuleCardPreview.style.visibility = 'hidden';
  capsuleCardPreview.style.opacity = '0';
  revealOverlay.classList.toggle('single-result', currentResults.length === 1);
  revealOverlay.classList.toggle('ten-results', currentResults.length > 1);
  revealOverlay.classList.add('is-visible');
  revealOverlay.setAttribute('aria-hidden', 'false');
  document.body.classList.add('has-reveal');
  addToCollection(currentResults);
  phase = 'reveal';
  status(`${topPrize.tier} · ${TIERS.find(t => t.id === topPrize.tier)?.label}`);
  playCue('tier', topPrize.tier);
}

function playOpeningEffects() {
  if (openingEffectsPlayed) return;
  openingEffectsPlayed = true;
  const prizeColor = isKingdomMachine ? kingdomCrownColor : (currentResults[0]?.color ?? '#ffe5a1');
  const effectPosition = isRocketMachine && rocketLaunchRoot
    ? rocketLaunchRoot.position.clone().add(new THREE.Vector3(0.18, 2.38, 0))
    : isCosmicMachine
      ? new THREE.Vector3(0.08, 2.08, 0.95)
      : isKingdomMachine && kingdomRoot
        ? new THREE.Vector3(0.05, 4.18, 0.25)
        : dropCapsuleRoot && modelReady && dropCapsuleRoot.visible ? dropCapsuleRoot.getWorldPosition(new THREE.Vector3()) : foregroundCapsule.position.clone();
  if (isRocketMachine && rocketLaunchRoot) rocketLaunchRoot.visible = false;
  if (isCosmicMachine && cosmicMeteor) cosmicMeteor.visible = false;
  const flashPoint = effectPosition.clone().project(camera);
  sceneFlash.style.setProperty('--flash-x', `${(flashPoint.x * 0.5 + 0.5) * 100}%`);
  sceneFlash.style.setProperty('--flash-y', `${(-flashPoint.y * 0.5 + 0.5) * 100}%`);
  sceneFlash.style.setProperty('--flash-color', prizeColor);
  capsuleAura.material.color.set(prizeColor);
  capsuleAura.material.opacity = modelReady ? 0.86 : 0;
  capsuleAura.scale.set(2.05, 2.05, 1);
  machineAura.material.color.set(prizeColor);
  machineAura.material.opacity = 0.48;
  globeAura.material.color.set(prizeColor);
  globeAura.material.opacity = 0.56;
  revealLight.color.set(prizeColor);
  revealLight.intensity = currentResults[0]?.tier === 'Legendary' ? 5 : currentResults[0]?.tier === 'Epic' ? 4 : currentResults[0]?.tier === 'Rare' ? 3 : 2.5;
  if (dropCapsuleRoot && modelReady && dropCapsuleRoot.visible || isRocketMachine && rocketLaunchRoot || isCosmicMachine && cosmicRoot || isKingdomMachine && kingdomRoot) {
    particles.position.copy(effectPosition);
    revealLight.position.copy(particles.position).add(new THREE.Vector3(0, 0.25, 0.5));
  }
  if (isCosmicMachine && cosmicShockwave) {
    cosmicShockwave.position.copy(effectPosition);
    cosmicShockwave.scale.setScalar(1);
    cosmicShockwave.rotation.set(0.55, -0.25, 0.2);
    (cosmicShockwave.material as THREE.MeshBasicMaterial).color.set(prizeColor);
    (cosmicShockwave.material as THREE.MeshBasicMaterial).opacity = 0.95;
    cosmicShockwave.visible = true;
    cosmicShockwaveElapsed = 0;
    cosmicShockwaveActive = true;
    const ox = `${(flashPoint.x * 0.5 + 0.5) * 100}%`;
    const oy = `${(-flashPoint.y * 0.5 + 0.5) * 100}%`;
    const burstVectors: [number, number, number][] = [
      [-180, -135, -24], [0, -175, 4], [180, -135, 26],
      [-215, 20, -34], [215, 20, 34], [-135, 145, -18], [135, 145, 18],
    ];
    const pool = getActivePrizes();
    cosmicCardBurst.innerHTML = burstVectors.map(([bx, by, rot], idx) => {
      const sample = idx === 1 ? currentResults[0]! : pool[(idx * 3) % pool.length]!;
      return `<div class="cosmic-burst-card" style="--origin-x:${ox};--origin-y:${oy};--burst-x:${bx}px;--burst-y:${by}px;--burst-rot:${rot}deg;--burst-delay:${idx * 35}ms;--burst-color:${sample.color}"><img src="${sample.image}" alt="" /></div>`;
    }).join('');
  }
  particles.material.color.set(prizeColor);
  particles.material.opacity = 0.98;
  burstElapsed = 0;
  burstActive = true;
  floorGlow.material.opacity = 0.8;
  const particleArray = particleGeometry.attributes.position.array as Float32Array;
  particleVelocity.length = 0;
  for (let i = 0; i < particleCount; i++) {
    const angle = Math.random() * Math.PI * 2;
    const radius = 0.05 + Math.random() * 0.28;
    particleArray[i * 3] = Math.cos(angle) * radius;
    particleArray[i * 3 + 1] = (isRocketMachine || isCosmicMachine) ? (Math.random() - 0.5) * 0.45 : Math.random() * 0.3;
    particleArray[i * 3 + 2] = Math.sin(angle) * radius;
    const speed = (isRocketMachine || isCosmicMachine) ? (2.2 + Math.random() * 4.4) : (0.55 + Math.random() * 1.35);
    const vy = (isRocketMachine || isCosmicMachine) ? ((Math.random() - 0.35) * 4.6) : (1.2 + Math.random() * 2.2);
    particleVelocity.push(new THREE.Vector3(Math.cos(angle) * speed, vy, Math.sin(angle) * speed * ((isRocketMachine || isCosmicMachine) ? 1.0 : 0.72)));
  }
  particleGeometry.attributes.position.needsUpdate = true;

  sceneFlash.classList.remove('play');
  void sceneFlash.offsetWidth;
  sceneFlash.classList.add('play');
  playCue('open');
}

function finishPull() {
  if (pullAction && phaseElapsed < phaseDuration - 0.2) {
    pullAction.time = pullAction.getClip().duration;
    mixer?.update(0);
    pullAction.paused = true;
  }
  phase = 'open';
  foregroundCapsule.visible = !modelReady && !isRocketMachine && !isCosmicMachine && !isKingdomMachine;
  if (isRocketMachine && rocketLaunchRoot) rocketLaunchRoot.visible = false;
  if (isCosmicMachine && cosmicMeteor) cosmicMeteor.visible = false;
  const data = foregroundCapsule.userData as { top: THREE.Mesh; bottom: THREE.Mesh; seam: THREE.Mesh; inner: THREE.Mesh; radius: number };
  data.top.position.y = data.radius * 0.75;
  data.bottom.position.y = -data.radius * 0.75;
  data.top.rotation.z = -0.3;
  data.bottom.rotation.z = 0.24;
  data.inner.visible = true;
  data.inner.material = new THREE.MeshStandardMaterial({ color: currentResults[0]?.color ?? '#ffe8b1', emissive: currentResults[0]?.color ?? '#ffe8b1', emissiveIntensity: 2.7, roughness: 0.18 });
  playOpeningEffects();
  updateCapsuleCardPreview(1);
  setTimeout(() => { if (phase === 'open') showReveal(); }, reducedMotion ? 350 : (isRocketMachine || isCosmicMachine || isKingdomMachine ? 950 : 2100));
}

function skipToReveal() {
  if (phase === 'idle' || phase === 'reveal' || phase === 'open') return;
  finishPull();
}

pullOneButton.addEventListener('click', () => playPull(1));
pullTenButton.addEventListener('click', () => playPull(10));
soundToggle.addEventListener('click', () => {
  muted = !muted;
  backgroundMusic.muted = muted;
  soundToggle.classList.toggle('is-muted', muted);
  soundToggle.setAttribute('aria-pressed', String(!muted));
  if (muted) Object.values(audioAssets).forEach(sound => sound.pause());
  else ensureAudio();
  if (masterGain && audioContext) masterGain.gain.setTargetAtTime(muted ? 0 : 0.55, audioContext.currentTime, 0.04);
});
function dismissReveal() {
  revealOverlay.classList.remove('is-visible');
  revealOverlay.setAttribute('aria-hidden', 'true');
  document.body.classList.remove('has-reveal');
  activeRewardViewers.splice(0).forEach(viewer => viewer.dispose());
  clearPull();
  pullOneButton.focus();
}
document.querySelector('#reveal-close')!.addEventListener('click', dismissReveal);
document.querySelector('#reveal-dismiss')!.addEventListener('click', dismissReveal);
revealOverlay.querySelector<HTMLElement>('.reveal-backdrop')!.addEventListener('click', dismissReveal);
const rarityToggle = document.querySelector<HTMLButtonElement>('#rarity-toggle')!;
const railToggle = document.querySelector<HTMLButtonElement>('#rail-toggle')!;
const collectionTrigger = document.querySelector<HTMLButtonElement>('#collection-trigger')!;
const collectionPanel = document.querySelector<HTMLElement>('#collection-panel')!;
const collectionScrim = document.querySelector<HTMLButtonElement>('#collection-scrim')!;
const collectionClose = document.querySelector<HTMLButtonElement>('#collection-close')!;
function setPanel(button: HTMLButtonElement, content: HTMLElement, expanded: boolean) {
  button.setAttribute('aria-expanded', String(expanded));
  content.hidden = !expanded;
  button.closest('aside')?.classList.toggle('is-collapsed', !expanded);
}
rarityToggle.addEventListener('click', () => setPanel(rarityToggle, document.querySelector<HTMLElement>('#rarity-content')!, rarityToggle.getAttribute('aria-expanded') !== 'true'));
railToggle.addEventListener('click', () => setPanel(railToggle, prizeList, railToggle.getAttribute('aria-expanded') !== 'true'));
function setCollectionOpen(open: boolean) {
  collectionPanel.classList.toggle('is-open', open);
  collectionPanel.setAttribute('aria-hidden', String(!open));
  collectionPanel.inert = !open;
  collectionTrigger.setAttribute('aria-expanded', String(open));
  document.body.classList.toggle('collection-open', open);
  if (open) collectionClose.focus();
  else collectionTrigger.focus();
}
collectionPanel.inert = true;
collectionPanel.setAttribute('aria-hidden', 'true');
collectionTrigger.setAttribute('aria-expanded', 'false');
collectionTrigger.addEventListener('click', () => {
  setCollectionOpen(!collectionPanel.classList.contains('is-open'));
});
collectionScrim.addEventListener('click', () => setCollectionOpen(false));
collectionClose.addEventListener('click', () => setCollectionOpen(false));
window.addEventListener('resize', () => {
  if (!collectionPanel.classList.contains('is-open')) {
    collectionPanel.setAttribute('aria-hidden', 'true');
    collectionPanel.inert = true;
  }
});
const catalog = document.querySelector<HTMLDialogElement>('#catalog')!;
const catalogList = document.querySelector<HTMLElement>('#catalog-list')!;
function selectCatalogPrize(prize: Prize) {
  catalogList.querySelectorAll<HTMLButtonElement>('button').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.name === prize.name)));
}
function renderRarityPanel() {
  const content = document.querySelector<HTMLElement>('#rarity-content');
  if (!content) return;
  const tiers = getActiveTiers();
  const rows = tiers.map(tier =>
    `<div class="rarity-row" style="--rarity:${tier.color}"><span class="rarity-orbit">✧</span><b>${tier.label}</b><span></span><small>${tier.chance.toFixed(2)}%</small></div>`
  ).join('');
  const panelTitle = activeMachineId === 'lantern'
    ? 'Drop Rates: 13 Kingdom'
    : activeMachineId === 'crystal' ? 'Drop Rates: 20 Cosmic' : 'ระดับ';
  content.innerHTML = `<p class="panel-label">${panelTitle} <span>โอกาส</span></p>${rows}<p class="odds-note">โอกาสสุ่มรวม 100% · เดโมจำลอง</p><button class="catalog-trigger" id="catalog-trigger" type="button"><span aria-hidden="true">✧</span><span>ดูไอเท็มในตู้ทั้งหมด</span><span aria-hidden="true">›</span></button>`;
  content.querySelector<HTMLButtonElement>('#catalog-trigger')?.addEventListener('click', () => {
    if (phase !== 'idle') return;
    catalog.showModal();
    selectCatalogPrize(getActivePrizes()[0]!);
  });
}
function renderCatalog() {
  const pool = getActivePrizes();
  const headerSeries = document.querySelector<HTMLElement>('.catalog-header p');
  const intro = document.querySelector<HTMLElement>('.catalog-intro');
  if (headerSeries) headerSeries.textContent = isRocketMachine
    ? '21 PARALLEL WORLD · SERIES 02'
    : activeMachineId === 'lantern'
      ? '13 KINGDOM · SERIES 03'
      : activeMachineId === 'crystal' ? '20 COSMIC · SERIES 04' : '12 ZODIAC · SERIES 01';
  if (intro) intro.textContent = isRocketMachine
    ? '21 parallel world collectibles · Drop rates are by rarity tier'
    : activeMachineId === 'lantern'
      ? '13 Kingdom collectibles · Drop rates are by rarity tier'
      : activeMachineId === 'crystal'
        ? '20 Cosmic collectibles · Drop rates are by rarity tier'
        : '12 zodiac collectibles · Drop rates are by rarity tier';
  catalogList.innerHTML = '';
  pool.forEach(prize => {
    const button = document.createElement('button');
    button.type = 'button'; button.className = 'catalog-item'; button.dataset.name = prize.name;
    button.style.setProperty('--tier', prize.color);
    button.innerHTML = `<span class="catalog-art"><img src="${prize.image}" alt="" loading="lazy"><i aria-hidden="true">✧</i></span><strong>${prize.name}</strong><small class="catalog-tier">${prize.tier}</small>`;
    button.addEventListener('click', () => selectCatalogPrize(prize));
    catalogList.append(button);
  });
}
renderRarityPanel();
renderCatalog();
document.querySelector<HTMLButtonElement>('#catalog-close')!.addEventListener('click', () => catalog.close());
catalog.addEventListener('close', () => { activeRewardViewers.splice(0).forEach(viewer => viewer.dispose()); document.querySelector<HTMLButtonElement>('#catalog-trigger')?.focus(); });
window.addEventListener('keydown', event => {
  if (event.key === 'Escape') {
    if (collectionPanel.classList.contains('is-open')) { setCollectionOpen(false); return; }
    if (catalog.open) return;
    if (phase === 'reveal') dismissReveal();
    else skipToReveal();
  }
  if (event.key === 'Enter' && phase === 'idle' && (document.activeElement === document.body || document.activeElement === canvas)) playPull(1);
});

function updateAnimation(delta: number) {
  if (phase === 'idle' || phase === 'reveal' || phase === 'open') return;
  phaseElapsed += delta;
  const t = phaseElapsed;
  const total = phaseDuration;
  const machineShake = t < 1.2 ? Math.sin(t * 24) * (1 - t / 1.2) * 0.028 : 0;
  machine.position.x = -0.02 + machineShake;
  machine.rotation.z = t < 1.15 ? Math.sin(t * 15) * (1 - t / 1.15) * 0.014 : 0;
  const turnT = smooth((t - 0.47) / 0.75);
  leverPivot.rotation.z = -turnT * 1.85;
  const dropStart = 1.14;
  const dropDuration = reducedMotion ? 0.38 : 0.86;
  const dropT = THREE.MathUtils.clamp((t - dropStart) / dropDuration, 0, 1);
  if (isRocketMachine && rocketLaunchRoot) {
    const chargeEnd = reducedMotion ? 0.28 : 0.62;
    const chargeT = smooth(t / chargeEnd);
    const explosionStart = total * 0.82;
    const rawLaunch = THREE.MathUtils.clamp((t - chargeEnd) / Math.max(0.25, explosionStart - chargeEnd), 0, 1);
    const launchT = Math.pow(rawLaunch, 1.45);

    if (rocketFlamePivot) {
      rocketFlamePivot.visible = true;
      const flicker = 1 + Math.sin(t * 72) * 0.09;
      const thrustGrow = t < chargeEnd
        ? lerp(0.08, 1.15, chargeT)
        : 1.20 + smooth(rawLaunch) * 0.30;
      const spread = t < chargeEnd ? lerp(0.28, 1.04, chargeT) : 1.02 + Math.cos(t * 54) * 0.06;
      rocketFlamePivot.scale.set(thrustGrow * flicker, spread, spread);
    }

    const shakeAmp = t < chargeEnd ? 0.026 * chargeT : 0.015 * (1 - smooth(rawLaunch));
    const rumbleX = Math.sin(t * 42) * shakeAmp;
    const rumbleY = Math.sin(t * 34) * shakeAmp * 0.65;
    rocketLaunchRoot.position.set(
      launchT * 26.0 + rumbleX,
      launchT * 17.5 + rumbleY,
      -launchT * 11.0,
    );
    rocketLaunchRoot.rotation.z = Math.sin(t * 36) * 0.014 * (1 - smooth(rawLaunch)) + smooth(rawLaunch) * 0.10;
    rocketLaunchRoot.scale.setScalar(1.0);

    // Lock camera tracking directly onto the rocket from ignition through space explosion
    const rocketCenter = rocketLaunchRoot.position.clone().add(new THREE.Vector3(0.18, 2.38, 0));
    const idleOffset = idleCameraPosition.clone().sub(idleLookAt); // (~0.10, 0.50, 11.6)
    const chaseOffset = new THREE.Vector3(-1.6, 0.75, 8.8);
    const trackEase = smooth(Math.min(1, t / (chargeEnd + 0.85)));
    const camOffset = idleOffset.clone().lerp(chaseOffset, trackEase);
    const focusStart = idleLookAt.clone().lerp(rocketCenter, smooth(t / 0.35));
    camera.position.copy(rocketCenter.clone().add(camOffset));
    camera.lookAt(focusStart);
  } else if (isCosmicMachine && cosmicRoot && cosmicMeteor) {
    const impactStart = total * 0.83;
    const raw = THREE.MathUtils.clamp(t / Math.max(0.2, impactStart), 0, 1);
    // Dramatic gacha pacing: swift entry, slow-mo hover tension above the ring, then snapping impact slam.
    const plunge = raw < 0.48
      ? lerp(0, 0.56, smooth(raw / 0.48))
      : raw < 0.82
        ? lerp(0.56, 0.72, (raw - 0.48) / 0.34)
        : lerp(0.72, 1.0, Math.pow((raw - 0.82) / 0.18, 1.8));
    const startPos = new THREE.Vector3(9.5, 7.8, 3.4);
    const impactPos = new THREE.Vector3(0.08, 2.08, 0.95);
    const dir = impactPos.clone().sub(startPos).normalize();
    if (t < impactStart) {
      cosmicMeteor.visible = true;
      cosmicMeteor.position.lerpVectors(startPos, impactPos, plunge);
      cosmicMeteor.rotation.set(0, 0, 0);
      const inSlowMo = raw >= 0.48 && raw < 0.82;
      const spinRate = inSlowMo ? 0.9 : 3.4;
      const rockMesh = cosmicMeteor.children[0];
      if (rockMesh) {
        rockMesh.rotation.x += delta * spinRate;
        rockMesh.rotation.y += delta * spinRate * 1.15;
      }
      if (cosmicMeteorFlame) {
        cosmicMeteorFlame.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().negate());
        cosmicMeteorFlame.rotateY(t * (inSlowMo ? 2.2 : 6.5));
        const pulseFlame = 1 + Math.sin(t * 78) * 0.1;
        cosmicMeteorFlame.scale.set(pulseFlame, 1.2 + plunge * 0.95, pulseFlame);
      }
      if (cosmicMeteorLight) cosmicMeteorLight.intensity = 12 + plunge * 28;
    } else {
      cosmicMeteor.visible = false;
    }
    if (cosmicPlanetBody) {
      cosmicPlanetBody.rotation.y += delta * (0.28 + plunge * 0.7);
      (cosmicPlanetBody.material as THREE.MeshStandardMaterial).emissiveIntensity = 0.72 + plunge * 0.65;
    }
    if (cosmicGalaxyDisk) cosmicGalaxyDisk.rotation.y -= delta * (0.22 + plunge * 0.6);
    const postImpactShake = t >= impactStart ? Math.sin(t * 64) * 0.12 * Math.max(0, 1 - (t - impactStart) / 0.38) : 0;
    const tremor = raw >= 0.48 && t < impactStart ? Math.sin(t * 52) * 0.024 * ((raw - 0.48) / 0.52) : 0;
    cosmicRoot.position.set(0.08 + postImpactShake + tremor, 2.08 + postImpactShake * 0.65, 0);
    const tensionZoom = smooth(Math.min(1, raw / 0.85));
    camera.position.lerpVectors(idleCameraPosition, new THREE.Vector3(0.08, 2.26, 10.4), tensionZoom);
    camera.position.x += postImpactShake;
    camera.lookAt(new THREE.Vector3(0.08, 2.08, 0));
  } else if (isKingdomMachine && kingdomRoot) {
    const burstStart = total * 0.84;
    const raw = THREE.MathUtils.clamp(t / Math.max(0.2, burstStart), 0, 1);
    // Quick base ignition (0..0.52), suspense slow-mo final floors (0.52..0.95), then apex surge.
    const climbNorm = raw < 0.52
      ? lerp(0, Math.max(0.2, (kingdomTargetFloor - 2) / kingdomTargetFloor), smooth(raw / 0.52))
      : lerp(Math.max(0.2, (kingdomTargetFloor - 2) / kingdomTargetFloor), 1.0, (raw - 0.52) / 0.48);
    const litFloat = climbNorm * kingdomTargetFloor;
    const litCount = Math.min(13, Math.max(1, Math.ceil(litFloat)));
    if (litCount > kingdomLastLitFloor && t < burstStart) {
      for (let f = kingdomLastLitFloor + 1; f <= litCount; f++) {
        const tierMesh = kingdomTierRings[f - 1];
        if (tierMesh) {
          const m = tierMesh.material as THREE.MeshStandardMaterial;
          const tierColor = f >= 13 ? '#ffd929' : f >= 11 ? '#c26cff' : f >= 9 ? '#55b8ff' : f >= 6 ? '#3ee898' : '#f0b85a';
          m.emissive.set(tierColor);
          m.emissiveIntensity = 1.65;
        }
        // Ascending crystal pentatonic chime per climbed monolith tier.
        note(261.63 * Math.pow(2, (f - 1) / 10), 0.34, 'triangle', 0.065);
      }
      kingdomLastLitFloor = litCount;
      status(`กำลังไต่ระดับอารยธรรม · ชั้น ${litCount}/13`);
    }
    const activeHeight = 0.52 + (litCount / 13) * 3.15;
    if (kingdomCoreBeam) {
      kingdomCoreBeam.scale.set(1 + Math.sin(t * 40) * 0.08, Math.max(0.08, (litFloat / 13) * 1.02), 1 + Math.sin(t * 40) * 0.08);
      (kingdomCoreBeam.material as THREE.MeshBasicMaterial).opacity = 0.35 + raw * 0.55;
    }
    if (kingdomBeaconLight) {
      kingdomBeaconLight.position.set(0, activeHeight + 0.25, 0.9);
      kingdomBeaconLight.intensity = 10 + raw * 22;
    }
    if (kingdomCrown && litCount >= 11) {
      (kingdomCrown.material as THREE.MeshStandardMaterial).emissive.set(kingdomCrownColor);
      (kingdomCrown.material as THREE.MeshStandardMaterial).emissiveIntensity = 1.1 + Math.sin(t * 28) * 0.6;
      kingdomCrown.scale.setScalar(1 + Math.max(0, (litFloat - 11) / 2) * 0.35);
      kingdomCrown.rotation.y += delta * 5.0;
    }
    if (kingdomHaloGroup) kingdomHaloGroup.rotation.y += delta * (0.9 + raw * 2.4);
    const tremble = raw > 0.55 && t < burstStart ? Math.sin(t * 48) * 0.018 * raw : 0;
    kingdomRoot.position.set(0.05 + tremble, 0.28, 0);
    const camTrackY = lerp(idleLookAt.y, Math.min(3.55, 1.35 + (litFloat / 13) * 2.0), smooth(raw));
    camera.position.lerpVectors(idleCameraPosition, new THREE.Vector3(0.08, camTrackY + 0.2, 10.6), smooth(raw));
    camera.lookAt(new THREE.Vector3(0.05, camTrackY, 0));
  } else if (!modelReady && t > dropStart) {
    foregroundCapsule.visible = true;
    const fall = 1 - Math.pow(1 - dropT, 3);
    const settleBounce = dropT > .78 ? Math.sin((dropT - .78) * 22) * .035 * (1 - dropT) : 0;
    foregroundCapsule.position.y = lerp(-0.28, -0.78, fall) + settleBounce;
    foregroundCapsule.rotation.x = 0.18 + t * 1.7;
    foregroundCapsule.rotation.z = Math.sin(t * 5) * 0.24;
    foregroundCapsule.position.z = lerp(1.9, 2.25, fall);
  }
  const rollStart = dropStart + dropDuration;
  const rollT = smooth((t - rollStart) / 0.48);
  if (t > rollStart) {
    foregroundCapsule.position.x = lerp(0.14, 0.14 + (currentResults[0]?.tier === 'Legendary' ? 0.08 : 0), rollT);
    foregroundCapsule.position.z = lerp(1.45, 1.7, rollT);
    foregroundCapsule.rotation.y += delta * 2.8;
  }
  const suspenseStart = rollStart + 0.38;
  const zoomT = smooth((t - suspenseStart) / (total - suspenseStart - 0.8));
  const tierIndex = TIERS.findIndex(tier => tier.id === currentResults[0]?.tier);
  if (!isRocketMachine && !isCosmicMachine && !isKingdomMachine) {
    const targetLook = modelReady && dropCapsuleRoot
      ? dropCapsuleRoot.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, 0.25, 0))
      : new THREE.Vector3(0.14, -0.3, 1.7);
    const focus = idleLookAt.clone().lerp(targetLook, zoomT);
    const zoomAmount = reducedMotion ? 0 : 0.64 + Math.max(0, tierIndex) * 0.012;
    const targetPosition = idleCameraPosition.clone().lerp(targetLook, zoomAmount);
    camera.position.lerpVectors(idleCameraPosition, targetPosition, zoomT);
    camera.lookAt(focus);
  }
  revealLight.intensity = Math.max(revealLight.intensity, 0) + (t > suspenseStart ? delta * (currentResults[0]?.tier === 'Legendary' ? 2 : 1) : 0);
  if (dropCapsuleRoot && modelReady) {
    const position = dropCapsuleRoot.getWorldPosition(new THREE.Vector3());
    capsuleShadow.position.set(position.x, 0.03, position.z);
    capsuleShadow.material.opacity = smooth((t - 1.6) / 0.8) * 0.6;
    floorGlow.position.set(position.x, 0.035, position.z);
  }
  const charge = smooth((t - 1.55) / Math.max(0.1, total - 2.1));
  const pulse = 0.5 + Math.sin(time * 10) * 0.5;
  floorGlow.material.opacity = charge * (0.16 + pulse * 0.10);
  machineAura.material.opacity = 0.17 + charge * 0.36;
  globeAura.material.opacity = 0.14 + charge * 0.4;
  capsuleAura.material.opacity = modelReady ? 0.08 + charge * (0.32 + pulse * 0.24) : 0;
  capsuleAura.scale.setScalar(1.15 + charge * (0.34 + pulse * 0.16));
  const cardStart = total * (reducedMotion ? 0.62 : 0.72);
  updateCapsuleCardPreview(smooth((t - cardStart) / Math.max(0.1, total - cardStart)));
  revealLight.color.set(currentResults[0]?.color ?? '#ffe5a1');
  revealLight.intensity = Math.max(revealLight.intensity, charge * (currentResults[0]?.tier === 'Legendary' ? 4 : 2.5));
  if (t >= total * 0.83) playOpeningEffects();
  if (t >= total) finishPull();
}

function animate() {
  requestAnimationFrame(animate);
  if (document.hidden) {
    clock.getDelta();
    return;
  }
  const delta = Math.min(clock.getDelta(), 0.25);
  mixer?.update(delta);
  updateCapsulePhysics(delta);
  time += delta;
  if (phase === 'idle') {
    machine.rotation.y = Math.sin(time * 0.28) * 0.035;
    machine.position.y = Math.sin(time * 0.8) * 0.012;
    if (machineNode && !reducedMotion && !machineDragging) {
      machineNode.rotation.y = machineYaw + Math.sin(time * 0.22) * 0.018;
      machineNode.rotation.x = machinePitch + Math.sin(time * 0.34) * 0.005;
    }
    machineAura.material.opacity = 0.14 + (Math.sin(time * 1.3) + 1) * 0.018;
    globeAura.material.opacity = 0.1 + (Math.sin(time * 1.7 + 1) + 1) * 0.02;
    foregroundCapsule.rotation.y += delta * 0.15;
  }
  if (moon.visible) {
    const { outerMoonAura, innerMoonAura } = moon.userData as { outerMoonAura: THREE.Sprite; innerMoonAura: THREE.Sprite };
    outerMoonAura.material.opacity = 0.50 + Math.sin(time * 1.4) * 0.08;
    innerMoonAura.material.opacity = 0.68 + Math.sin(time * 2.1 + 0.8) * 0.08;
  }
  if (cosmicRoot?.parent) {
    if (cosmicPlanetBody) cosmicPlanetBody.rotation.y += delta * 0.14;
    if (cosmicGalaxyDisk) cosmicGalaxyDisk.rotation.y -= delta * 0.2;
  }
  if (kingdomRoot?.parent) {
    if (kingdomCrown && phase === 'idle') kingdomCrown.rotation.y += delta * 0.7;
    if (kingdomHaloGroup && phase === 'idle') kingdomHaloGroup.rotation.y += delta * 0.38;
  }
  if (cosmicShockwaveActive && cosmicShockwave) {
    cosmicShockwaveElapsed += delta;
    const swProg = THREE.MathUtils.clamp(cosmicShockwaveElapsed / 1.1, 0, 1);
    cosmicShockwave.scale.setScalar(1 + swProg * 9.5);
    (cosmicShockwave.material as THREE.MeshBasicMaterial).opacity = 0.92 * (1 - smooth(swProg));
    if (swProg >= 1) {
      cosmicShockwave.visible = false;
      cosmicShockwaveActive = false;
    }
  }
  if (phase === 'press' && phaseElapsed > 0.30 && phaseElapsed - delta <= 0.30) { phase = 'turn'; playCue('turn'); if (!isKingdomMachine) status(isRocketMachine ? 'กำลังชาร์จพลังไอพ่น…' : isCosmicMachine ? 'ทะลุชั้นบรรยากาศทางช้างเผือก!' : 'กลไกกำลังทำงาน…'); }
  if (phase !== 'idle' && phaseElapsed > 0.62 && phaseElapsed - delta <= 0.62) { phase = 'drop'; playCue('drop'); if (!isKingdomMachine) status(isRocketMachine ? 'พุ่งทะยานสู่อวกาศ!' : isCosmicMachine ? 'เข้าสู่เขตแรงโน้มถ่วง!' : 'แคปซูลกำลังตกลงมา…'); }
  if (isCosmicMachine && phase !== 'idle' && phaseElapsed > 1.22 && phaseElapsed - delta <= 1.22) { phase = 'suspense'; playCue('suspense'); status('ชะลอจังหวะ… กำลังปะทะแกนดาว!'); }
  if (!isCosmicMachine && !isKingdomMachine && phase !== 'idle' && phaseElapsed > 2.0 && phaseElapsed - delta <= 2.0) { phase = 'roll'; playCue('roll'); }
  if (!isCosmicMachine && !isKingdomMachine && phase !== 'idle' && phaseElapsed > 2.42 && phaseElapsed - delta <= 2.42) { phase = 'suspense'; playCue('suspense'); status('อีกนิดเดียว…'); }
  updateAnimation(delta);
  if (burstActive) {
    burstElapsed += delta;
    const progress = THREE.MathUtils.clamp(burstElapsed / 2.5, 0, 1);
    const particleArray = particleGeometry.attributes.position.array as Float32Array;
    for (let i = 0; i < particleCount; i++) {
      const velocity = particleVelocity[i]!;
      particleArray[i * 3] += velocity.x * delta;
      particleArray[i * 3 + 1] += velocity.y * delta;
      particleArray[i * 3 + 2] += velocity.z * delta;
      velocity.multiplyScalar(1 - delta * 0.28);
      velocity.y -= delta * 1.05;
    }
    particleGeometry.attributes.position.needsUpdate = true;
    particles.material.opacity = 0.98 * (1 - smooth(progress));
    floorGlow.material.opacity = 0.8 * (1 - smooth(progress));
    if (progress >= 1) burstActive = false;
  }
  activeRewardViewers.forEach(viewer => viewer.render());
  renderer.render(scene, camera);
}

const clock = new THREE.Clock();
resize();
animate();
