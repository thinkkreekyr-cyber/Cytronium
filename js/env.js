// image-based light: a small painted sky, baked once
import * as THREE from 'three';
export const SUN = new THREE.Vector3(-.55, .62, .56).normalize();
export function skyMaterial() {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { sun: { value: SUN }, ground: { value: 0 }, hz: { value: new THREE.Color().setRGB(.80, .72, .60) } },
    vertexShader: `varying vec3 d; void main(){ d = normalize(position); vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position,1.); gl_Position = p.xyww; }`,
    fragmentShader: `varying vec3 d; uniform vec3 sun; uniform float ground; uniform vec3 hz;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
float n(vec2 x){ vec2 i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*n(p); p=p*2.03+17.; a*=.5; } return s; }
void main(){ vec3 v = normalize(d); float y = max(v.y, 0.); float s = max(dot(v, sun), 0.);
 vec3 c = mix(hz * 1.08, vec3(.38,.57,.78), smoothstep(0., .22, y)); c = mix(c, vec3(.13,.29,.55), smoothstep(.15, .85, y));
 c += vec3(1.,.72,.42) * (pow(s, 8.) * .22 + pow(s, 64.) * .35);
 if (v.y > .015) { vec2 q = v.xz / (v.y + .12); float k = smoothstep(.50, .86, fbm(q * .9 + 3.)) * smoothstep(.015, .2, v.y); float l = fbm(q * .9 + 3. + sun.xz * .25);
  c = mix(c, mix(vec3(1.02,.96,.88), vec3(.60,.64,.72), smoothstep(.35,.8,l)), k * .85); }
 c += vec3(9.,7.4,5.) * smoothstep(.9992, .9997, s) * (1. - ground);
 c += vec3(14.,11.,7.6) * smoothstep(.992, .999, s) * ground;
 if (v.y < 0.) c = mix(c, vec3(.33,.25,.17), ground * smoothstep(0., -.06, v.y));
 gl_FragColor = vec4(c, 1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}` });
}
export function bakeEnv(renderer) {
  const s = new THREE.Scene(), m = skyMaterial(); m.uniforms.ground.value = 1; m.toneMapped = false;
  s.add(new THREE.Mesh(new THREE.SphereGeometry(5, 48, 24), m));
  const p = new THREE.PMREMGenerator(renderer), t = p.fromScene(s, .01).texture; p.dispose(); return t;
}
