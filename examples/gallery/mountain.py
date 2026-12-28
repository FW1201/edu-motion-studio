"""Blender 4.3, the studio Cycles rig and an original synthetic relief model."""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(
    0, str(Path(__file__).resolve().parents[2] / "skills/edu-motion-studio/scripts")
)
from blender_pass import setup

out = Path(sys.argv[-1])
scene = setup(28, "contours")
scene.render.resolution_x = 1400
scene.render.resolution_y = 1100
scene.camera.data.ortho_scale = 8.1
target = Vector((0, 0.77, 0))
eye = Vector((5.5, 5.4, 10))
scene.camera.location = target + eye
right = Vector((0, 1, 0)).cross(eye).normalized()
scene.camera.rotation_euler = (
    Matrix((right, eye.normalized().cross(right), eye.normalized()))
    .transposed()
    .to_euler()
)
scene.world.color = (0.19, 0.28, 0.4)
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
bpy.data.lights["Key"].energy = 1070
bpy.data.lights["Sky"].energy = 670

# Ridged noise with one random lattice per octave.
rng = np.random.default_rng(537)
n = 501
z, x = np.mgrid[-2.55 : 2.55 : n * 1j, -2.95 : 2.95 : n * 1j]


def noise(f):
    grid = rng.uniform(-1, 1, (f * 8 + 2, f * 8 + 2))
    u, v = (x + 4) * f, (z + 4) * f
    i, j = u.astype(int), v.astype(int)
    u, v = u - i, v - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return ((1 - u) * grid[i, j] + u * grid[i + 1, j]) * (1 - v) + (
        (1 - u) * grid[i, j + 1] + u * grid[i + 1, j + 1]
    ) * v


def peak(a, b, w, d):
    return np.exp(-(((x - a) / w) ** 2 + ((z - b) / d) ** 2))


mount = (
    2.7 * peak(-0.45, -0.45, 1.08, 1.25)
    + 1.55 * peak(1.1, -0.83, 0.85, 0.94)
    + 0.92 * peak(-1.6, 0.35, 0.85, 0.75)
    + 0.85 * peak(0.95, 0.65, 1, 0.94)
)
ridges = sum((0.36 - abs(noise(f))) / f**1.03 for f in (1, 2, 4, 8, 16, 32, 64))
h = np.maximum(0, mount * (1 + 0.36 * ridges) + 0.2 * ridges - 0.09)
h *= 2.98 / h.max()
h = np.maximum(0.008, h)
verts = np.stack([x, h, z], axis=2).reshape(-1, 3).tolist()
ix = np.arange(n * n).reshape(n, n)
a = ix[:-1, :-1].flatten()
faces = np.stack([a, a + n, a + n + 1, a + 1], axis=1).tolist()
rim = np.concatenate([ix[0, :-1], ix[:-1, -1], ix[-1, :0:-1], ix[:0:-1, 0]])
for i in rim:
    verts.append([float(x.flat[i]), -0.4, float(z.flat[i])])
for j, i in enumerate(rim):
    k = (j + 1) % len(rim)
    faces.append([int(i), int(rim[k]), n * n + k, n * n + j])
mesh = bpy.data.meshes.new("Relief")
mesh.from_pydata(verts, [], faces)
obj = bpy.data.objects.new("Relief", mesh)
scene.collection.objects.link(obj)


def material(name, stops, contours=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mesh.materials.append(mat)
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new

    def wire(node, slot, value):
        if isinstance(value, bpy.types.NodeSocket):
            link(value, node.inputs[slot])
        else:
            node.inputs[slot].default_value = value

    def calc(op, a, b):
        node = nodes.new("ShaderNodeMath")
        node.operation = op
        wire(node, 0, a)
        wire(node, 1, b)
        return node.outputs[0]

    sep = nodes.new("ShaderNodeSeparateXYZ")
    wire(sep, 0, nodes.new("ShaderNodeNewGeometry").outputs["Position"])
    y = sep.outputs[1]
    ramp = nodes.new("ShaderNodeValToRGB")
    wire(
        ramp,
        0,
        calc(
            "ADD", calc("MULTIPLY", y, 1 / 3 if contours else 2.5), 0 if contours else 1
        ),
    )
    colors = ramp.color_ramp.elements
    colors.remove(colors[1])
    for i, (at, r, g, b) in enumerate(stops):
        item = colors.new(at) if i else colors[0]
        item.color = (r, g, b, 1)
    color = ramp.outputs[0]
    bsdf = nodes.get("Principled BSDF")
    if contours:
        # Each 0.25 scene units represents a 100 m elevation interval.
        line = calc("LESS_THAN", calc("PINGPONG", y, 0.125), 0.005)
        mix = nodes.new("ShaderNodeMixRGB")
        wire(mix, 0, line)
        wire(mix, 1, color)
        wire(mix, 2, (1, 0.63, 0.1, 1))
        color = mix.outputs[0]
        wire(bsdf, "Emission Color", (1, 0.58, 0.1, 1))
        wire(bsdf, "Emission Strength", calc("MULTIPLY", line, 1.15))
    wire(bsdf, "Base Color", color)
    wire(bsdf, "Roughness", 0.68)


material(
    "Height",
    [
        (0, 0.006, 0.115, 0.15),
        (0.035, 0.018, 0.42, 0.44),
        (0.17, 0.045, 0.27, 0.22),
        (0.38, 0.13, 0.32, 0.22),
        (0.5, 0.52, 0.39, 0.19),
        (0.68, 0.38, 0.24, 0.16),
        (0.78, 0.49, 0.48, 0.41),
        (0.87, 0.91, 0.95, 1),
    ],
    True,
)
material(
    "Base",
    [
        (0, 0.004, 0.02, 0.03),
        (0.12, 0.02, 0.08, 0.1),
        (0.13, 0.98, 0.54, 0.15),
        (0.17, 0.03, 0.12, 0.15),
        (0.6, 0.03, 0.16, 0.17),
        (0.63, 0.08, 0.27, 0.25),
        (1, 0.018, 0.12, 0.14),
    ],
)
for p in list(mesh.polygons)[len(a) :]:
    p.material_index = 1
scene.render.filepath = str(out / "relief.png")
bpy.ops.render.render(write_still=True)
