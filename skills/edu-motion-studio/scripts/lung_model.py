"""Convert the pinned HuBMAP lung into a small offline mesh payload for Three.js."""
import base64
import json

from model_gate import LUNGS, SOURCE_ERRORS, acquire, glb_chunks


def extract(data):
    # This layout belongs only to VH_M_Lung v1.2. Never guess a new model's axes or rig.
    doc, binary = glb_chunks(data)
    if any(set(node) & {'matrix', 'translation', 'rotation', 'scale', 'skin'} for node in doc['nodes']):
        raise ValueError('肺部模型含非預期的局部變換')

    def packed(index, fmt, component, width):
        a = doc['accessors'][index]
        v = doc['bufferViews'][a['bufferView']]
        start = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        end = start + width * a['count']
        if (a['type'] != fmt or a['componentType'] != component or 'sparse' in a
                or v.get('byteStride', width) != width or not 0 <= start < end <= len(binary)):
            raise ValueError('肺部頂點或索引格式不符')
        return base64.b64encode(binary[start:end]).decode('ascii')

    pieces = {}
    for m in doc['meshes']:
        name = m['name'].removeprefix('VH_M_')
        if name.endswith('bronchopulmonary_segment'):
            role = 'shell'
        elif name in ('trachea', 'tracheal_cartilage'):
            role = 'trachea'
        elif name.endswith('bronchus') or name == 'carina':
            role = 'airway'
        else:
            continue
        p, = m['primitives']
        pieces[name] = dict(role=role, xyz=packed(p['attributes']['POSITION'], 'VEC3', 5126, 12),
                            idx=packed(p['indices'], 'SCALAR', 5123, 2))
    required = {'trachea', 'right_main_bronchus', 'left_main_bronchus',
                'left_anterior_bronchopulmonary_segment'}
    if not required <= pieces.keys() or sum(p['role'] == 'shell' for p in pieces.values()) != 20:
        raise ValueError('肺段或動畫錨點對應的網格不完整')
    return pieces


def resolve_lungs(mode, cache=None):
    if mode == 'procedural':
        return dict(kind='procedural', reason='指定自行建模'), None
    try:
        record = json.loads(LUNGS.read_text(encoding='utf-8'))
        source, data, _, origin = acquire(record, cache, offline=mode == 'cached')
        pieces = extract(data)
        source['changes'] = '選取肺段、氣管及支氣管，重設材質與比例，加入呼吸形變、示意橫膈及氣流。'
        return dict(kind='open', source=source, origin=origin, meshes=len(pieces)), pieces
    except SOURCE_ERRORS + (KeyError, IndexError, TypeError) as err:
        # The fallback reason is published inside the offline lesson. Do not expose
        # local file names or private proxy details from operating system errors.
        reason = str(err) if isinstance(err, ValueError) else type(err).__name__
        if mode == 'open':
            raise ValueError(f'無法採用指定的開放模型 · {err}') from err
        return dict(kind='procedural', reason=f'開放模型不可用 · {reason}'), None
