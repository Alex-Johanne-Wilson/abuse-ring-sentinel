import { useEffect, useRef } from 'react';
import { Renderer, Program, Mesh, Triangle } from 'ogl';

const VERTEX_SHADER = `
attribute vec2 uv;
attribute vec2 position;

varying vec2 vUv;

void main() {
  vUv = uv;
  gl_Position = vec4(position, 0.0, 1.0);
}
`;

const FRAGMENT_SHADER = `
precision highp float;

uniform float iTime;
uniform vec2 iResolution;
uniform float hue;
uniform float hover;
uniform float rot;
uniform float hoverIntensity;
uniform float zoom;

varying vec2 vUv;

vec3 rgb2yiq(vec3 c) {
  return vec3(
    dot(c, vec3(0.299, 0.587, 0.114)),
    dot(c, vec3(0.596, -0.274, -0.322)),
    dot(c, vec3(0.211, -0.523, 0.312))
  );
}

vec3 yiq2rgb(vec3 c) {
  return vec3(
    c.x + 0.9563*c.y + 0.6210*c.z,
    c.x - 0.2721*c.y - 0.6474*c.z,
    c.x - 1.1070*c.y + 1.7046*c.z
  );
}

vec3 adjustHue(vec3 color, float hueAdjust) {
  vec3 yiq = rgb2yiq(color);
  float angle = atan(yiq.z, yiq.y) + hueAdjust;
  float chroma = length(yiq.yz);

  yiq.y = chroma * cos(angle);
  yiq.z = chroma * sin(angle);

  return yiq2rgb(yiq);
}

void main() {
  vec2 uv = vUv - 0.5;

  float aspect = iResolution.x / iResolution.y;
  uv.x *= aspect;

  uv *= zoom;

  float t = iTime * 0.45;

  float angle = rot + hover * hoverIntensity * 0.6;

  float c = cos(angle);
  float s = sin(angle);

  uv = mat2(c, -s, s, c) * uv;

  float r = length(uv);

  float wave =
      sin(uv.x * 7.0 + t) *
      sin(uv.y * 6.0 - t * 0.8) *
      0.08;

  float orb = 0.34 + wave;

  float edge = smoothstep(orb, orb - 0.08, r);

  float glow =
      0.04 / max(abs(r - orb), 0.01);

  vec3 base = vec3(0.15, 0.35, 0.95);

  base = adjustHue(base, hue);

  float highlight =
      pow(max(0.0, 1.0 - r / orb), 2.0);

  vec3 color =
      base * (edge + glow * 0.25)
      + base * highlight * 0.35;

  float alpha = clamp(edge + glow * 0.15, 0.0, 1.0);

  gl_FragColor = vec4(color, alpha);
}
`;

export default function Orb({
    hue = 0,
    hoverIntensity = 0.25,
    rotateOnHover = true,
    forceHoverState = false,
    backgroundColor = '#060a13',
}) {
    const containerRef = useRef(null);
    const rendererRef = useRef(null);
    const frameRef = useRef(null);

    useEffect(() => {
        const container = containerRef.current;

        if (!container) return;

        const renderer = new Renderer({
            alpha: true,
            antialias: true,
            dpr: Math.min(window.devicePixelRatio, 2),
        });

        rendererRef.current = renderer;

        const gl = renderer.gl;

        gl.clearColor(0, 0, 0, 0);

        container.appendChild(gl.canvas);

        const geometry = new Triangle(gl);

        const program = new Program(gl, {
            vertex: VERTEX_SHADER,
            fragment: FRAGMENT_SHADER,
            uniforms: {
                iTime: { value: 0 },
                iResolution: { value: [1, 1] },
                hue: { value: hue },
                hover: { value: 0 },
                hoverIntensity: { value: hoverIntensity },
                rot: { value: 0 },
                zoom: { value: 1.0 },
            },
            transparent: true,
        });

        const mesh = new Mesh(gl, {
            geometry,
            program,
        });

        let mouseX = 0;
        let mouseY = 0;
        let currentHover = 0;
        let currentRotation = 0;

        const resize = () => {
            const width = container.clientWidth;
            const height = container.clientHeight;

            renderer.setSize(width, height);

            program.uniforms.iResolution.value = [
                width * Math.min(window.devicePixelRatio, 2),
                height * Math.min(window.devicePixelRatio, 2),
            ];
        };

        const mouseMove = (event) => {
            const rect = container.getBoundingClientRect();

            mouseX =
                (event.clientX - rect.left) /
                rect.width -
                0.5;

            mouseY =
                (event.clientY - rect.top) /
                rect.height -
                0.5;
        };

        const animate = (time) => {
            const hovering =
                forceHoverState ||
                Math.abs(mouseX) > 0.02 ||
                Math.abs(mouseY) > 0.02;

            const targetHover = hovering ? 1 : 0;

            currentHover +=
                (targetHover - currentHover) * 0.06;

            if (rotateOnHover) {
                currentRotation +=
                    mouseX * 0.002;
            }

            program.uniforms.iTime.value =
                time * 0.001;

            program.uniforms.hover.value =
                currentHover;

            program.uniforms.rot.value =
                currentRotation;

            renderer.render({
                scene: mesh,
            });

            frameRef.current =
                requestAnimationFrame(animate);
        };

        resize();

        window.addEventListener(
            'resize',
            resize
        );

        container.addEventListener(
            'mousemove',
            mouseMove
        );

        frameRef.current =
            requestAnimationFrame(animate);

        return () => {
            window.removeEventListener(
                'resize',
                resize
            );

            container.removeEventListener(
                'mousemove',
                mouseMove
            );

            if (frameRef.current) {
                cancelAnimationFrame(
                    frameRef.current
                );
            }

            if (gl.canvas.parentNode) {
                gl.canvas.parentNode.removeChild(
                    gl.canvas
                );
            }


        };
    }, [
        hue,
        hoverIntensity,
        rotateOnHover,
        forceHoverState,
    ]);

    return (
        <div
            ref={containerRef}
            style={{
                width: '100%',
                height: '100%',
                position: 'absolute',
                inset: 0,
                overflow: 'hidden',
                pointerEvents: 'auto',
                background: backgroundColor,
            }}
        />
    );
}