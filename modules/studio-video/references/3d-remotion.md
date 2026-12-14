# La 3D dans Remotion (au lieu de Blender image par image)

Pourquoi : Blender en rendu réaliste prend plusieurs secondes par image (plus d'une heure pour 25 s), donc on n'ose pas bouger la caméra. Dans Remotion, la scène et la caméra s'écrivent en code et se rendent en minutes : la 3D devient aussi rapide que le motion design.

## Installer (une fois, dans le projet Remotion)
```
npm i @remotion/three three @react-three/fiber
```

## Les personnages
1. Modélise et rigge le personnage dans Blender (squelette + une animation d'attente).
2. Exporte-le UNE fois en GLB (fichier → Export → glTF 2.0, format .glb, avec « Animation » coché), ou en ligne de commande :
   `blender -b perso.blend --python exporter_glb.py -- perso public/<dossier>/perso.glb`
   (`exporter_glb.py` : un petit script qui sélectionne l'objet et appelle `bpy.ops.export_scene.gltf(filepath=..., export_format="GLB", export_animations=True)`).
3. Range le .glb dans `public/` du projet Remotion.

## Le squelette d'une scène
```tsx
import {ThreeCanvas} from "@remotion/three";
import {useCurrentFrame, useVideoConfig, staticFile, interpolate} from "remotion";
import {useLoader} from "@react-three/fiber";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import * as THREE from "three";
import {useMemo} from "react";

const Perso = () => {
  const frame = useCurrentFrame(), {fps} = useVideoConfig();
  const gltf = useLoader(GLTFLoader, staticFile("scene/perso.glb"));   // PAS useEffect + setState
  const mixer = useMemo(() => {
    const m = new THREE.AnimationMixer(gltf.scene);
    gltf.animations.forEach(a => m.clipAction(a).play());
    gltf.scene.traverse(o => {                                           // couleurs franches, style toon
      if ((o as THREE.Mesh).isMesh) {
        const mesh = o as THREE.Mesh;
        mesh.material = new THREE.MeshToonMaterial({color: "#e8742c"});
        mesh.castShadow = true;
      }
    });
    return m;
  }, [gltf]);
  mixer.setTime(frame / fps);                                            // l'animation suit l'image, pas l'horloge
  return <primitive object={gltf.scene} />;
};

export const Scene3D = () => {
  const frame = useCurrentFrame(), {width, height} = useVideoConfig();
  const z = interpolate(frame, [0, 90], [2.2, 6], {extrapolateRight: "clamp"});  // gros plan → dézoom
  return (
    <ThreeCanvas width={width} height={height} camera={{position: [0, 1.4, z], fov: 35}} shadows>
      <ambientLight intensity={0.5} />
      <directionalLight position={[3, 5, 4]} intensity={1.6} castShadow />
      <Perso />
    </ThreeCanvas>
  );
};
```

## Les 5 couches du réalisme (à ajouter dans chaque scène)
```tsx
import {EffectComposer, Bloom, Noise, Vignette} from "@react-three/postprocessing";   // npm i @react-three/postprocessing
// 1. Matières : <meshStandardMaterial color="#8a6a4a" roughness={0.6} metalness={0.1} />, une rugosité par matière
// 2. Une lumière visible : la lampe ou l'écran EST dans l'image ; chaude (#ffb36b) + contre-lumière froide (#4a7dff)
<pointLight position={[1, 2, 0]} color="#ffb36b" intensity={8} distance={6} castShadow />
<directionalLight position={[-3, 2, -4]} color="#4a7dff" intensity={0.8} />
// 3. Brouillard : <fog attach="fog" args={["#0b0d14", 4, 14]} />
// 4. Sol qui reflète : <meshStandardMaterial roughness={0.25} metalness={0.4} /> sur le plan du sol
// 5. Post-traitement, en dernier dans le ThreeCanvas :
<EffectComposer><Bloom intensity={0.9} luminanceThreshold={0.6} /><Noise opacity={0.05} /><Vignette darkness={0.6} /></EffectComposer>
```
Fil de fer blanc sur noir (le plus rapide) : `new THREE.LineSegments(new THREE.EdgesGeometry(mesh.geometry, 20), new THREE.LineBasicMaterial({color: "white"}))` + Bloom.

## Animer comme un pro (easing, décalage, anticipation)
```tsx
import {Easing, interpolate} from "remotion";
const y = interpolate(frame, [d, d + 6, d + 20], [0, -0.1, 1.2], {easing: Easing.inOut(Easing.cubic), extrapolateLeft: "clamp", extrapolateRight: "clamp"}); // petit recul, puis le saut
objets.map((o, i) => <Objet key={i} depart={d + i * 3} />);   // décalage de 3 images, jamais tous ensemble
```

## Les pièges (appris en vrai)
- **Charger avec `useLoader`**, jamais `useEffect` + `setState` : sinon Remotion capture l'image avant que le modèle soit chargé (image vide).
- **`mixer.setTime(frame / fps)`** à chaque image : l'animation doit dépendre de l'image, pas du temps réel, sinon chaque rendu est différent.
- Les matériaux exportés de Blender rendent souvent mal : remplace-les par des couleurs franches (`MeshToonMaterial`). Un matériau qui porte ses couleurs dans les sommets (les yeux, par exemple) : `vertexColors: true`.
- Rendu : `npx remotion render <Composition> --gl=angle` (sous Windows, sans ça la 3D peut sortir noire).
- Plus « cheap » que Blender au début : soigne la lumière (une principale + une douce), les ombres douces et les matières avant de dire que c'est fini.
- La caméra bouge tout le temps (voir « le mouvement d'abord » dans SKILL.md) : `interpolate` sur la position et la cible, plusieurs plans par idée.
