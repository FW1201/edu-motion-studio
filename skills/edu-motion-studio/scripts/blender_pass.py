"""Blender background worker for render_seek.mjs. Only accepts mesh data on stdin."""
import base64
import hashlib
import os
import json
from pathlib import Path
import sys
import tempfile

import bpy
import _cycles
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector
import numpy as np


def setup(samples, topic):
    if bpy.app.version < (4, 0, 0):
        raise RuntimeError('Blender 4.0+ with Cycles required')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = getattr(_cycles, 'with_openimagedenoise', False)
    if scene.cycles.use_denoising:
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    elif bpy.app.version < (5, 0, 0):
        # On builds without OIDN use normals to avoid blurring model outlines.
        scene.view_layers[0].use_pass_normal = True
        scene.use_nodes = True
        graph = scene.node_tree
        blur = graph.nodes.new('CompositorNodeBilateralblur')
        blur.sigma_space = 2.5
        blur.sigma_color = .32
        passes = graph.nodes.get('Render Layers').outputs
        graph.links.new(passes['Image'], blur.inputs['Image'])
        graph.links.new(passes['Normal'], blur.inputs['Determinator'])
        graph.links.new(blur.outputs[0], graph.nodes.get('Composite').inputs[0])
    scene.cycles.use_animated_seed = False
    scene.cycles.seed = 42
    scene.cycles.max_bounces = 3
    scene.cycles.sample_clamp_indirect = 2
    scene.render.film_transparent = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.compression = 15
    scene.view_settings.view_transform = 'Standard'
    scene.world = bpy.data.worlds.new('Studio')
    scene.world.color = (.12, .15, .22)
    camera = bpy.data.cameras.new('Orthographic')
    camera.type = 'ORTHO'
    camera.sensor_fit = 'HORIZONTAL'
    scene.camera = bpy.data.objects.new('Camera', camera)
    scene.collection.objects.link(scene.camera)

    # Keep Three.js coordinates (Y up). Both cameras look down local -Z.
    def softbox(name, xyz, color, power, width, height):
        light = bpy.data.lights.new(name, 'AREA')
        light.color, light.energy = color, power
        light.shape, light.size, light.size_y = 'RECTANGLE', width, height
        obj = bpy.data.objects.new(name, light)
        obj.location = xyz
        obj.rotation_euler = (-Vector(xyz)).to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(obj)

    if topic == 'contours':
        softbox('Key', (-6, 7, 2), (1, .93, .82), 710, 3, 3)
        softbox('Sky', (4, 6, -4), (.48, .72, 1), 210, 6, 6)
    elif topic == 'lungs':
        softbox('Key', (-4, 5, 6), (1, .94, .86), 465, 4, 4)
        softbox('Rim', (5, 3, -5), (.32, .67, 1), 350, 2, 6)
        softbox('Fill', (3, 0, 6), (.92, .92, 1), 170, 5, 5)
    else:
        softbox('Key', (-4, 7, 4), (1, .94, .86), 470, 5, 2)
        softbox('Rim', (4, 3, -4), (.32, .67, 1), 530, 2, 5)
        softbox('Fill', (4, -.2, 4), (.7, .83, 1), 65, 1.2, 5)
    return scene


def surface(item):
    mat = bpy.data.materials.new('Surface')
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*item['color'], 1)
    bsdf.inputs['Roughness'].default_value = item['roughness']
    if item.get('colors'):
        attr = nodes.new('ShaderNodeVertexColor')
        attr.layer_name = 'Height'
        mat.node_tree.links.new(attr.outputs['Color'], bsdf.inputs['Base Color'])
    elif item['shell']:
        weight = nodes.new('ShaderNodeLayerWeight')
        falloff = nodes.new('ShaderNodeMapRange')
        falloff.inputs['To Min'].default_value = .12
        falloff.inputs['To Max'].default_value = .92
        mat.node_tree.links.new(weight.outputs['Facing'], falloff.inputs['Value'])
        mat.node_tree.links.new(falloff.outputs[0], bsdf.inputs['Alpha'])
        bsdf.inputs['Roughness'].default_value = .25
    elif item['atom']:
        bsdf.inputs['Metallic'].default_value = .2
        bsdf.inputs['Coat Weight'].default_value = .38
        bsdf.inputs['Coat Roughness'].default_value = .16
    return mat


def add_mesh(scene, item):
    # Decomposing nested, non-uniform lung transforms into TRS loses shear.
    xyz = np.array(item['positions']).reshape(-1, 3)
    matrices = np.array(item['matrices']).reshape(-1, 4, 4)
    verts = xyz @ matrices[:, :3, :3] + matrices[:, 3:4, :3]
    idx = np.array(item['indices'] if item['indices'] else range(len(xyz)))
    faces = idx + np.arange(len(matrices))[:, None] * len(xyz)
    mesh = bpy.data.meshes.new('Model')
    mesh.from_pydata(verts.reshape(-1, 3).tolist(), [], faces.reshape(-1, 3).tolist())
    if not item.get('flat'):
        mesh.polygons.foreach_set('use_smooth', np.ones(len(mesh.polygons), dtype=bool))
    if item.get('colors'):
        attr = mesh.color_attributes.new(name='Height', type='FLOAT_COLOR', domain='POINT')
        rgb = np.array(item['colors']).reshape(-1, 3)
        rgba = np.column_stack((rgb, np.ones(len(rgb)))).astype('f')
        attr.data.foreach_set('color', rgba.ravel())
    mesh.materials.append(surface(item))
    obj = bpy.data.objects.new('Model', mesh)
    if item['shell']:
        obj.visible_shadow = False
    scene.collection.objects.link(obj)
    return obj


def render(scene, frame, output):
    scene.render.resolution_x, scene.render.resolution_y = frame['size']
    scene.camera.matrix_world = Matrix(np.reshape(frame['camera'], (4, 4)).T)
    scene.camera.data.ortho_scale = frame['width']
    if frame.get('anchor'):
        bpy.context.view_layer.update()
        anchor = frame['anchor']
        v = world_to_camera_view(scene, scene.camera, Vector(anchor['world']))
        xy = np.array([v.x, 1-v.y]) * frame['size']
        error = np.linalg.norm(xy - anchor['pixel'])
        if not np.isfinite(error) or error > .5:
            raise ValueError(f'Blender anchor drift: {error:.3f}px')
    models = [add_mesh(scene, item) for item in frame['meshes']]
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)
    bpy.data.batch_remove([*models, *bpy.data.meshes, *bpy.data.materials])


def main():
    scene = setup(int(sys.argv[-2]), sys.argv[-1])
    cache = os.environ.get('EDU_CYCLES_CACHE')
    if cache:
        cache = Path(cache)
        cache.mkdir(parents=True, exist_ok=True)
        fingerprint = hashlib.sha256(Path(__file__).read_bytes())
        fingerprint.update(repr((sys.argv[-2:], bpy.app.version, bpy.app.build_hash,
                                 scene.cycles.use_denoising)).encode())
    with tempfile.TemporaryDirectory(prefix='edu-cycles-') as tmp:
        output = Path(tmp) / 'pass.png'
        for line in sys.stdin:
            png = None
            if cache:
                digest = fingerprint.copy()
                digest.update(line.encode())
                entry = cache / (digest.hexdigest()+'.bin')
                if entry.is_file():
                    record = entry.read_bytes()
                    if len(record)>32 and hashlib.sha256(record[32:]).digest()==record[:32]:
                        png = record[32:]
                        print('EDU_CACHE_HIT', flush=True)
            if not png:
                render(scene, json.loads(line), output)
                png = output.read_bytes()
                if cache:
                    with tempfile.NamedTemporaryFile(dir=cache, delete=False) as f:
                        f.write(hashlib.sha256(png).digest()+png)
                    Path(f.name).replace(entry)
            print('\nEDU_PNG:' + base64.b64encode(png).decode('ascii'), flush=True)


if __name__ == '__main__':
    main()
