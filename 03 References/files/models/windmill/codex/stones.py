import bpy
import bmesh
import math
import random

random.seed(7)

RF = 4.158
HALF_FACE = RF * math.tan(math.radians(22.5))
Z_TOP = 1.25
JOINT_MIN = 0.08
JOINT_MAX = 0.12
BACK_RADIUS = RF - 0.05
DOOR_EDGE = 1.45


def linear_channel(value):
    value = value / 255.0
    if value <= 0.04045:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4


def get_material(name, color, roughness):
    material = bpy.data.materials.get(name)
    if material is None:
        material = bpy.data.materials.new(name)
    material.use_nodes = True
    rgba = tuple(linear_channel(channel) for channel in color) + (1.0,)
    material.diffuse_color = rgba
    principled = material.node_tree.nodes.get("Principled BSDF")
    if principled is not None:
        principled.inputs["Base Color"].default_value = rgba
        principled.inputs["Roughness"].default_value = roughness
    return material


def partition(start, end, count):
    weights = [random.uniform(0.9, 1.1) for _ in range(count)]
    total = sum(weights)
    cuts = [start]
    for weight in weights[:-1]:
        cuts.append(cuts[-1] + (end - start) * weight / total)
    cuts.append(end)
    return cuts


def stagger_cuts(cuts, start, end):
    average = (end - start) / (len(cuts) - 1)
    shift = random.choice((-1.0, 1.0)) * random.uniform(0.36, 0.52) * average
    result = [start]
    for index, value in enumerate(cuts[1:-1], 1):
        candidate = value + shift + random.uniform(-0.05, 0.05)
        lower = result[-1] + 0.48
        upper = end - (len(cuts) - index - 1) * 0.48
        result.append(max(lower, min(upper, candidate)))
    result.append(end)
    return result


def boundary_function(cuts, values):
    def sample(u):
        if u <= cuts[0]:
            return values[0]
        if u >= cuts[-1]:
            return values[-1]
        for index in range(len(cuts) - 1):
            if cuts[index] <= u <= cuts[index + 1]:
                fraction = (u - cuts[index]) / (cuts[index + 1] - cuts[index])
                return values[index] + (values[index + 1] - values[index]) * fraction
        return values[-1]
    return sample


def move_toward(first, second, distance):
    length = math.hypot(second[0] - first[0], second[1] - first[1])
    if length <= distance:
        return second
    factor = distance / length
    return (first[0] + (second[0] - first[0]) * factor, first[1] + (second[1] - first[1]) * factor)


def chamfer_outline(points, indices):
    result = []
    selected = set(indices)
    for index, point in enumerate(points):
        if index not in selected:
            result.append(point)
            continue
        previous = points[(index - 1) % len(points)]
        following = points[(index + 1) % len(points)]
        cut = random.uniform(0.03, 0.05)
        incoming = move_toward(point, previous, min(cut, math.hypot(point[0] - previous[0], point[1] - previous[1]) * 0.28))
        outgoing = move_toward(point, following, min(cut, math.hypot(point[0] - following[0], point[1] - following[1]) * 0.28))
        result.extend((incoming, outgoing))
    return result


def make_outline(row, cuts, gaps, boundary, index):
    left_cut = cuts[index]
    right_cut = cuts[index + 1]
    left_base = left_cut + gaps[index] * 0.5
    right_base = right_cut - gaps[index + 1] * 0.5
    slant = min(0.15, max(0.025, (right_base - left_base) * 0.18))
    left_bottom = left_base + random.uniform(-slant, slant)
    right_bottom = right_base + random.uniform(-slant, slant)
    left_top = left_base + random.uniform(-slant, slant)
    right_top = right_base + random.uniform(-slant, slant)
    if left_bottom >= right_bottom - 0.2:
        left_bottom = left_base - slant * 0.5
        right_bottom = right_base + slant * 0.5
    if left_top >= right_top - 0.2:
        left_top = left_base - slant * 0.5
        right_top = right_base + slant * 0.5
    if row == 0:
        midpoint = (left_top + right_top) * 0.5
        points = [(left_bottom, 0.0), (right_bottom, 0.0), (right_top, boundary(right_top)), (midpoint, boundary(midpoint) + random.uniform(0.01, 0.025)), (left_top, boundary(left_top))]
    else:
        midpoint = (left_bottom + right_bottom) * 0.5
        points = [(left_bottom, boundary(left_bottom)), (midpoint, boundary(midpoint) - random.uniform(0.01, 0.025)), (right_bottom, boundary(right_bottom)), (right_top, Z_TOP), (left_top, Z_TOP)]
    return chamfer_outline(points, (0, 2))


def to_world(face_index, radius, u, z):
    angle = math.radians(45.0 * face_index)
    normal = (math.cos(angle), math.sin(angle), 0.0)
    tangent = (-math.sin(angle), math.cos(angle), 0.0)
    return (normal[0] * radius + tangent[0] * u, normal[1] * radius + tangent[1] * u, z)


def corner_world(corner_index, radius, z):
    angle = math.radians(45.0 * corner_index + 22.5)
    distance = radius / math.cos(math.radians(22.5))
    return (distance * math.cos(angle), distance * math.sin(angle), z)


def finish_mesh(mesh, name, material):
    mesh.materials.append(material)
    mesh.update(calc_edges=True)
    mesh.calc_loop_triangles()
    for polygon in mesh.polygons:
        polygon.use_smooth = False
        polygon.material_index = 0
    object_value = bpy.data.objects.new(name, mesh)
    windmill.objects.link(object_value)
    return len(mesh.loop_triangles)


def bevel_front_edges(bm, edges):
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=0.05, segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)


def create_stone(name, face_index, outline, depth, material):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    back = [bm.verts.new(to_world(face_index, BACK_RADIUS, u, z)) for u, z in outline]
    front = [bm.verts.new(to_world(face_index, RF + depth, u, z)) for u, z in outline]
    bm.faces.new(tuple(reversed(back)))
    front_face = bm.faces.new(tuple(front))
    for index in range(len(outline)):
        bm.faces.new((back[index], back[(index + 1) % len(outline)], front[(index + 1) % len(outline)], front[index]))
    bevel_front_edges(bm, list(front_face.edges))
    bm.to_mesh(mesh)
    bm.free()
    return finish_mesh(mesh, name, material)


def create_corner_stone(name, corner_index, row, width_first, width_second, left_boundary, right_boundary, corner_level, depth, material):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    face_index = corner_index
    start_u = HALF_FACE - width_first
    end_u = -HALF_FACE + width_second
    start_level = left_boundary(start_u)
    end_level = right_boundary(end_u)
    if row == 0:
        left_points = [(start_u + random.uniform(-0.035, 0.035), 0.0), (HALF_FACE, 0.0), (HALF_FACE, corner_level), (start_u - random.uniform(-0.035, 0.035), start_level)]
        right_points = [(-HALF_FACE, 0.0), (end_u + random.uniform(-0.035, 0.035), 0.0), (end_u - random.uniform(-0.035, 0.035), end_level), (-HALF_FACE, corner_level)]
        corner_bottom = 0.0
        corner_top = corner_level
    else:
        left_points = [(start_u + random.uniform(-0.035, 0.035), start_level), (HALF_FACE, corner_level), (HALF_FACE, Z_TOP), (start_u - random.uniform(-0.035, 0.035), Z_TOP)]
        right_points = [(-HALF_FACE, corner_level), (end_u + random.uniform(-0.035, 0.035), end_level), (end_u - random.uniform(-0.035, 0.035), Z_TOP), (-HALF_FACE, Z_TOP)]
        corner_bottom = corner_level
        corner_top = Z_TOP
    front_left = []
    front_right = []
    back_left = []
    back_right = []
    for u, z in left_points:
        front_left.append(bm.verts.new(to_world(face_index, RF + depth, u, z)))
        back_left.append(bm.verts.new(to_world(face_index, BACK_RADIUS, u, z)))
    for u, z in right_points:
        front_right.append(bm.verts.new(to_world((face_index + 1) % 8, RF + depth, u, z)))
        back_right.append(bm.verts.new(to_world((face_index + 1) % 8, BACK_RADIUS, u, z)))
    corner_front_bottom = bm.verts.new(corner_world(corner_index, RF + depth, corner_bottom))
    corner_front_top = bm.verts.new(corner_world(corner_index, RF + depth, corner_top))
    corner_back_bottom = bm.verts.new(corner_world(corner_index, BACK_RADIUS, corner_bottom))
    corner_back_top = bm.verts.new(corner_world(corner_index, BACK_RADIUS, corner_top))
    front_left[1] = corner_front_bottom
    front_left[2] = corner_front_top
    front_right[0] = corner_front_bottom
    front_right[3] = corner_front_top
    back_left[1] = corner_back_bottom
    back_left[2] = corner_back_top
    back_right[0] = corner_back_bottom
    back_right[3] = corner_back_top
    left_face = bm.faces.new(tuple(front_left))
    right_face = bm.faces.new(tuple(front_right))
    bm.faces.new(tuple(reversed(back_left)))
    bm.faces.new(tuple(reversed(back_right)))
    bevel_edges = [edge for edge in list(left_face.edges) + list(right_face.edges) if len(edge.link_faces) == 1]
    for first, second in ((0, 1), (2, 3), (3, 0)):
        bm.faces.new((back_left[first], back_left[second], front_left[second], front_left[first]))
    for first, second in ((0, 1), (1, 2), (2, 3)):
        bm.faces.new((back_right[first], back_right[second], front_right[second], front_right[first]))
    bevel_front_edges(bm, bevel_edges)
    bm.to_mesh(mesh)
    bm.free()
    return finish_mesh(mesh, name, material)


for object_value in list(bpy.data.objects):
    if object_value.name.startswith("Stone_"):
        bpy.data.objects.remove(object_value, do_unlink=True)

windmill = bpy.data.collections.get("Windmill")
if windmill is None:
    windmill = bpy.data.collections.new("Windmill")
    bpy.context.scene.collection.children.link(windmill)

stone_a = get_material("StoneA", (109, 102, 92), 0.88)
stone_b = get_material("StoneB", (143, 134, 123), 0.86)
stone_c = get_material("StoneC", (164, 155, 142), 0.84)
mortar = get_material("Mortar", (176, 167, 152), 0.94)
stone_materials = (stone_a, stone_b, stone_c)
stone_weights = (0.36, 0.40, 0.24)

foundation = bpy.data.objects.get("Foundation")
if foundation is not None:
    foundation.scale.x = 0.9
    foundation.scale.y = 0.9
    foundation.scale.z = 1.0
    if hasattr(foundation.data, "materials"):
        foundation.data.materials.clear()
        foundation.data.materials.append(mortar)
        for polygon in foundation.data.polygons:
            polygon.material_index = 0

corner_levels = [[0.625 + random.uniform(-0.08, 0.08) for _ in range(2)] for _ in range(8)]
corner_widths = []
door_width = HALF_FACE - DOOR_EDGE
for corner_index in range(8):
    row_widths = []
    for row in range(2):
        first_max = 0.45
        second_max = 0.45
        if corner_index == 6:
            first_max = min(first_max, door_width - 0.01)
        if (corner_index + 1) % 8 == 6:
            second_max = min(second_max, door_width - 0.01)
        row_widths.append((random.uniform(0.25, first_max), random.uniform(0.25, second_max)))
    corner_widths.append(row_widths)

face_boundaries = []
for face_index in range(8):
    cuts = [-HALF_FACE, -HALF_FACE * 0.52, HALF_FACE * 0.04, HALF_FACE * 0.55, HALF_FACE]
    values = [corner_levels[(face_index - 1) % 8][0], random.uniform(0.55, 0.70), random.uniform(0.55, 0.70), random.uniform(0.55, 0.70), corner_levels[face_index][0]]
    face_boundaries.append(boundary_function(cuts, values))

count = 0
tris = 0

for face_index in range(8):
    boundary = face_boundaries[face_index]
    for row in range(2):
        left_width = corner_widths[(face_index - 1) % 8][row][1]
        right_width = corner_widths[face_index][row][0]
        left_corner_end = -HALF_FACE + left_width
        right_corner_start = HALF_FACE - right_width
        left_joint = random.uniform(JOINT_MIN, JOINT_MAX)
        right_joint = random.uniform(JOINT_MIN, JOINT_MAX)
        if face_index == 6:
            segments = ((left_corner_end, -DOOR_EDGE), (DOOR_EDGE, right_corner_start))
            for segment_index, (start, end) in enumerate(segments):
                if end - start < 0.42:
                    continue
                cuts = [start, end]
                gaps = [random.uniform(JOINT_MIN, JOINT_MAX), random.uniform(JOINT_MIN, JOINT_MAX)]
                outline = make_outline(row, cuts, gaps, boundary, 0)
                name = f"Stone_{face_index}_{row}_{segment_index}"
                material = random.choices(stone_materials, weights=stone_weights, k=1)[0]
                tris += create_stone(name, face_index, outline, random.uniform(0.24, 0.30), material)
                count += 1
            continue
        regular_start = left_corner_end
        regular_end = right_corner_start
        bottom_cuts = partition(regular_start, regular_end, 3)
        cuts = bottom_cuts if row == 0 else stagger_cuts(bottom_cuts, regular_start, regular_end)
        gaps = [left_joint, random.uniform(JOINT_MIN, JOINT_MAX), random.uniform(JOINT_MIN, JOINT_MAX), right_joint]
        for cell_index in range(3):
            outline = make_outline(row, cuts, gaps, boundary, cell_index)
            name = f"Stone_{face_index}_{row}_{cell_index}"
            material = random.choices(stone_materials, weights=stone_weights, k=1)[0]
            tris += create_stone(name, face_index, outline, random.uniform(0.24, 0.30), material)
            count += 1

for corner_index in range(8):
    left_boundary = face_boundaries[corner_index]
    right_boundary = face_boundaries[(corner_index + 1) % 8]
    for row in range(2):
        width_first, width_second = corner_widths[corner_index][row]
        name = f"Stone_{corner_index}_{row}_3"
        material = random.choices(stone_materials, weights=stone_weights, k=1)[0]
        tris += create_corner_stone(name, corner_index, row, width_first, width_second, left_boundary, right_boundary, corner_levels[corner_index][0], random.uniform(0.24, 0.30), material)
        count += 1

result = {"stones": count, "tris": tris}
