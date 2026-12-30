# /// script
# requires-python = ">=3.11"
# dependencies = ["moderngl==5.13.0", "glcontext==3.3.0", "pillow==13.0.0"]
# ///
"""Rebuild the static Panorama projection with uv run panorama.py output.png.

Needs ffmpeg, EGL and OpenGL 4.4. Uses Sayan Pal's public Ryoku demo frames as
textures. This is an offscreen shader render, not a live Hyprland recording.
"""

import hashlib
import io
import math
import struct
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

import moderngl as gl
from PIL import Image

SWITCHER = "Panaroma-Workspace-Switcher/677da7cb8f99d7af8dec54897172a9d9a817bf18/src"
DESKTOP = "SP_Ryoku_Config/46ed67cba1fcafdf1695198c7fdf988f31d5fbff/demos"
WIDTH, HEIGHT = 1920, 1080


def source(path, digest):
    url = f"https://raw.githubusercontent.com/hawike22405/{path}"
    with urllib.request.urlopen(url, timeout=30) as response:
        data = response.read(24 * 1024**2)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Source differs from reviewed file at {url}")
    return data


def screenshots():
    yield source(
        f"{DESKTOP}/desktop.png",
        "09f491bcca50d50f0e9e68de71ca75f3920716e99156c086bc648500bcf568ae",
    )
    with tempfile.TemporaryDirectory() as tmp:
        video = Path(tmp) / "walkthrough.mp4"
        video.write_bytes(
            source(
                f"{DESKTOP}/walkthrough.mp4",
                "70400399dfd1a0a5553ab4ce74367d4c6220b3c7d8f8a3535fcdd60bda23243a",
            )
        )
        for second in ("5", "21"):
            yield subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-ss",
                    second,
                    "-i",
                    str(video),
                    "-frames:v",
                    "1",
                    "-c:v",
                    "png",
                    "-f",
                    "image2pipe",
                    "-",
                ]
            )


def parameters():
    # Overlay.qml: full expansion at position 1, Config.zoomOut set to 0.60.
    pitch = WIDTH * 1.04
    count = 3
    curve = min(2 * math.pi / (count * pitch), 0.9 / pitch)
    values = [
        *[int(i % 5 == 0) for i in range(16)],  # Identity transform.
        1,
        0,
        WIDTH,
        HEIGHT,  # Opacity, std140 padding, resolution.
        0,
        0,
        0,
        1,
        22 / 255,
        22 / 255,
        27 / 255,
        1,  # Background and placeholder.
        pitch,
        curve,
        1 / curve,
        0.40,
        WIDTH * 0.90,
        HEIGHT * 0.90,
        pitch,
        count,
        24,
        0.60,
    ]
    return struct.pack(f"={len(values)}f", *values)


def render():
    shader = source(
        f"{SWITCHER}/panorama.frag",
        "c51b0b902e13b30552bf1e26edec11811629ce0b8577c694519f5c77ae6ff3d2",
    )
    ctx = gl.create_standalone_context(backend="egl", require=440)
    program = ctx.program(
        vertex_shader="""#version 440
        layout(location=0) out vec2 uv;
        void main(){
            uv = vec2(gl_VertexID == 1 ? 2 : 0, gl_VertexID == 2 ? 2 : 0);
            gl_Position = vec4(2.*uv - 1., 0., 1.);
        }""",
        fragment_shader=shader.decode(),
    )
    framebuffer = ctx.simple_framebuffer((WIDTH, HEIGHT))
    framebuffer.use()
    uniforms = ctx.buffer(reserve=program["buf"].size)
    uniforms.write(parameters())
    uniforms.bind_to_uniform_block(0)
    textures = []
    for slot, data in enumerate(screenshots(), start=1):
        image = Image.open(io.BytesIO(data)).convert("RGB")
        tex = ctx.texture(image.size, 3, image.tobytes())
        tex.repeat_x = tex.repeat_y = False
        tex.build_mipmaps()
        tex.use(slot)
        textures.append(tex)
    ctx.vertex_array(program, []).render(vertices=3)
    return Image.frombytes("RGB", framebuffer.size, framebuffer.read())


if __name__ == "__main__":
    render().save(sys.argv[1])
