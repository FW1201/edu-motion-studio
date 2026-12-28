// Keep WebGL depth for lines, cut planes, fading bonds and annotations.
import {spawn} from 'node:child_process';
import {createInterface} from 'node:readline';
import {fileURLToPath} from 'node:url';

function capture() {
  const meshes = [];
  scene.traverseVisible(obj => {
    const mat = obj.material;
    if (!obj.isMesh || !mat.isMeshStandardMaterial) return;
    const shell = lesson.topic === 'lungs' && mat.transparent &&
      (obj.userData.lungShell === true || obj.geometry.type === 'SphereGeometry');
    if (!shell && mat.transparent) return;
    const geo = obj.geometry, attr = geo.attributes;
    const matrices = [];
    if (obj.isInstancedMesh) {
      const local = new THREE.Matrix4();
      for (let i = 0; i < obj.count; i++) {
        obj.getMatrixAt(i, local);
        matrices.push(...local.premultiply(obj.matrixWorld).elements);
      }
    } else matrices.push(...obj.matrixWorld.elements);
    meshes.push({
      positions: Array.from(attr.position.array),
      indices: geo.index && Array.from(geo.index.array),
      matrices, color: mat.color.toArray(), roughness: mat.roughness, flat: mat.flatShading,
      colors: mat.vertexColors && Array.from(attr.color.array),
      shell, atom: lesson.topic === 'reaction' && geo.type === 'SphereGeometry'
    });
    mat.colorWrite = false;
    obj.renderOrder = -100;
  });
  if (!meshes.length) throw new Error('找不到可用的實體模型');
  renderer.render(scene, camera);
  const canvas = renderer.domElement;
  const dot = document.querySelector('svg circle');
  const anchor = !pin.hidden && scene.userData.anchor ? {
    world: scene.userData.anchor,
    pixel: [Number(dot.getAttribute('cx')), Number(dot.getAttribute('cy'))]
  } : null;
  return JSON.stringify({meshes, anchor, camera: camera.matrixWorld.elements,
    width: (camera.right - camera.left) / camera.zoom, size: [canvas.width, canvas.height]});
}

async function composite(png) {
  const canvas = renderer.domElement;
  let layer = document.getElementById('cycles');
  if (!layer) {
    layer = new Image();
    layer.id = 'cycles';
    layer.alt = '';
    layer.dataset.overlapOk = '';
    layer.style.cssText = 'position:absolute;inset:0;width:100%;height:100%';
    canvas.before(layer);
  }
  layer.src = 'data:image/png;base64,' + png;
  await layer.decode();
  if (layer.naturalWidth !== canvas.width || layer.naturalHeight !== canvas.height)
    throw new Error('Blender 與 WebGL 畫布尺寸不符');
}

export async function blenderPass(page, samples) {
  if (!Number.isInteger(samples) || samples < 1 || samples > 1024) throw new Error('--samples 須為 1–1024 的整數');
  const topic = await page.evaluate(() => typeof lesson !== 'undefined' &&
    typeof camera !== 'undefined' && camera.isOrthographicCamera && lesson.topic);
  if (!['contours', 'reaction', 'lungs'].includes(topic))
    throw new Error('--blender 僅支援 science_3d.py 的 contours、reaction、lungs 單科頁面。其餘請用 --gl。');
  const script = fileURLToPath(new URL('blender_pass.py', import.meta.url));
  const worker = spawn(process.env.BLENDER_PATH || 'blender', [
    '-b', '--factory-startup', '--disable-autoexec', '--python-exit-code', '1',
    '--python', script, '--', String(samples), topic
  ]);
  const lines = createInterface({input: worker.stdout});
  let pending, failure, log = '';
  function fail(error) {
    failure = error;
    pending?.reject(error);
  }
  worker.on('error', e => fail(new Error('無法啟動 Blender，請檢查 BLENDER_PATH。' + e.message)));
  worker.stdin.on('error', fail);
  worker.stderr.on('data', chunk => { log = (log + chunk).slice(-2000); });
  worker.on('close', code => {
    if (!failure && (code || pending)) fail(new Error('Blender 結束 (' + code + ') ' + log));
  });
  lines.on('line', line => {
    if (line==='EDU_CACHE_HIT') console.log('Cycles 快取命中');
    if (line.startsWith('EDU_PNG:')) pending?.resolve(line.slice('EDU_PNG:'.length));
    else if (line.startsWith('Error:')) log += line;
  });
  return {
    async draw() {
      const data = await page.evaluate(capture);
      if (failure) throw failure;
      const png = await new Promise((resolve, reject) => {
        pending = {resolve, reject};
        worker.stdin.write(data + '\n');
      });
      pending = null;
      await page.evaluate(composite, png);
    },
    close() {
      worker.stdin.end();
      if (pending) worker.kill();
    }
  };
}
